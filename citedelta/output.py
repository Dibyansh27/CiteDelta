import json
import os
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.parse import quote


def write(path, text):
    """Replace each completed output atomically, including on Windows."""
    dest = Path(path)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=dest.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            f.write(text)
        except BaseException:
            f.close()
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, dest)
    finally:
        tmp.unlink(missing_ok=True)


def location(ref):
    if "pointer" in ref:
        return ref["path"] + "#" + ref["pointer"]
    return f"{ref['path']}:{ref['line']}"


def summary(report):
    def count(items, singular, plural):
        return f"{len(items)} {singular if len(items) == 1 else plural}"

    return ", ".join([
        count(report["affected_answers"], "answer to review", "answers to review"),
        count(report["citation_repairs"], "link to fix", "links to fix"),
        count(report["claims"], "claim checked", "claims checked"),
    ])


def detail(row):
    if delta := row.get("delta"):
        if row["kind"] == "json":
            def display(value):
                return json.dumps(value, ensure_ascii=False, sort_keys=True)
            return f"{display(delta['before'])} -> {display(delta['after'])}"
        return f"{delta['before']} -> {delta['after']}"
    return row["reason"]


def inline_code(value):
    ticks = "`" * (1 + max((len(s) for s in re.findall(r"`+", value)), default=0))
    return f"{ticks} {value} {ticks}" if "`" in value else f"{ticks}{value}{ticks}"


def markdown(report, roots=None):
    out = ["# CiteDelta report", "", summary(report) + ".", ""]
    flagged = [r for r in report["claims"] if r["status"] in {"changed", "missing", "review", "moved"}]
    if flagged:
        out.extend(["## What to check", "", "| Answer | Claim | Status | Details |", "| --- | --- | --- | --- |"])
        for row in flagged:
            cells = [inline_code(" ".join(v.splitlines())).replace("|", "\\|")
                     for v in (row["answer_id"], row["id"], row["status"], detail(row))]
            out.append("| " + " | ".join(cells) + " |")
        out.append("")
    for r in report["claims"]:
        out.extend([f"## {r['id']} · {r['status']}", "", r["claim"], "", r["reason"], ""])
        for name, refs in [("Before", [r["before"]]), ("After", r["evidence"]), ("Candidate", r["suggestions"])]:
            for ref in refs:
                quote = ref["quote"].strip()
                label = inline_code(location(ref))
                if roots:
                    base = roots[0 if name == "Before" else 1]
                    target = base.rstrip("/") + "/" + encode_path(ref["path"])
                    if "line" in ref:
                        target += f"#L{ref['line']}"
                    label = f"[{label}]({target})"
                fence = "`" * max(3, 1 + max((len(s) for s in re.findall(r"`+", quote)), default=0))
                out.extend([f"**{name}** {label}", "", fence+"text", quote, fence, ""])
    return "\n".join(out)


def encode_path(path):
    return quote(str(path).replace("\\", "/"), safe="/.")


def dumps(value):
    return json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
