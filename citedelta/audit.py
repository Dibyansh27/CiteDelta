"""Compare approved, atomic answer claims with the evidence in a newer snapshot."""
from collections import Counter
from pathlib import PurePosixPath
import re

from .corpus import Corpus, canonical, lookup, safe_path, strict_json, table_cell
from .retrieval import Retriever, passages

FLAGGED = {"changed", "missing", "review"}
THRESHOLD = .90


def read_claims(path):
    return parse_claims(path.read_text(encoding="utf-8-sig"))


def parse_claims(text):
    rows = []
    ids = set()
    for n, line in enumerate(text.splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = strict_json(line)
        except ValueError as exc:
            raise ValueError(f"Invalid JSON in claims line {n}: {exc}") from exc
        if not isinstance(row, dict) or any(not isinstance(row.get(k), str) or not row[k].strip()
                                            for k in ("id", "answer_id", "claim", "path", "kind")):
            raise ValueError(f"Invalid required fields in claims line {n}")
        safe_path(row["path"])
        if row["id"] in ids:
            raise ValueError(f"Duplicate claim ID {row['id']}")
        ids.add(row["id"])
        kind = row["kind"]
        required = {"json": ("pointer", "expected"), "cell": ("section", "column", "expected"),
                    "prose": ("section", "quote")}
        if kind not in required or any(k not in row for k in required[kind]):
            raise ValueError(f"Invalid {kind} binding in line {n}")
        for k in required[kind]:
            if k != "expected" and not isinstance(row[k], str):
                raise ValueError(f"Expected a string for {k} in line {n}")
        if kind == "cell":
            if not row["column"].strip() or not isinstance(row["expected"], str):
                raise ValueError(f"Use a column name and a text value for expected in line {n}")
            if "row" in row:
                selector = row["row"]
                if (not isinstance(selector, dict) or not selector or row["column"] in selector
                        or any(not k.strip() or not isinstance(v, str) or not v.strip()
                               for k, v in selector.items())):
                    raise ValueError(f"Use a different column to identify the row in line {n}, "
                                     'for example "row":{"Plan":"Free"}')
        elif "row" in row:
            raise ValueError(f"Only table cells can have a row in line {n}")
        if kind == "prose" and not row["quote"].strip():
            raise ValueError(f"An approved evidence quote is required in line {n}")
        rows.append(row)
    if not rows:
        raise ValueError("The claims file is empty.")
    return rows


def json_ref(path, pointer, value):
    return {"path": path, "pointer": pointer, "quote": canonical(value)}


def literals_preserved(claim, context):
    # NLI models can confuse a limit, version or API symbol with a nearby one.
    literals = re.findall(r"`([^`]+)`", claim)
    number = r"(?<![\w.])[-+]?\d+(?:\.\d+)*%?(?!\w|\.\d)"
    nums = set(re.findall(number, claim))
    evidence_nums = set(re.findall(number, context))
    for symbol in literals:
        left = r"(?<!\w)" if symbol[0].isalnum() or symbol[0] == "_" else ""
        right = r"(?!\w)" if symbol[-1].isalnum() or symbol[-1] == "_" else ""
        if not re.search(left + re.escape(symbol) + right, context):
            return False
    return nums <= evidence_nums


class Auditor:
    def __init__(self, before, after, models=None):
        self.before = before if isinstance(before, Corpus) else Corpus(before)
        self.after = after if isinstance(after, Corpus) else Corpus(after)
        self.models = models
        self.search = Retriever(passages(self.after.sections), models)

    def one(self, c):
        path, claim = c["path"], c["claim"]
        result = {k: c[k] for k in ("id", "answer_id", "claim", "kind")}
        result.update(source=path, file_changed=self.before.hashes.get(path) != self.after.hashes.get(path),
                      before=None, evidence=[], suggestions=[])

        def finish(status, reason, evidence=()):
            result.update(status=status, reason=reason, evidence=list(evidence))
            return result

        if c["kind"] == "json":
            pointer = c["pointer"]
            exists, old = lookup(self.before.docs.get(path), pointer)
            if path not in self.before.docs or not exists or canonical(old) != canonical(c["expected"]):
                raise ValueError(f"{c['id']}: baseline JSON expectation does not match {path}#{pointer}")
            result["before"] = json_ref(path, pointer, old)
            exists, new = lookup(self.after.docs.get(path), pointer)
            if path not in self.after.docs or not exists:
                return finish("missing", "The JSON value is missing.")
            ref = json_ref(path, pointer, new)
            if canonical(old) == canonical(new):
                return finish("stable", "The JSON value still matches.", [ref])
            result["delta"] = {"before": old, "after": new}
            return finish("changed", "The JSON value changed.", [ref])

        heading = c["section"]
        baseline = self.before.find(path, heading)
        if len(baseline) != 1:
            raise ValueError(f"{c['id']}: expected one baseline section {path}#{heading}")
        old = baseline[0]
        if c["kind"] == "cell":
            cell = table_cell(old, c["column"], c.get("row"))
            if cell is None or cell[0] != c["expected"]:
                raise ValueError(f"{c['id']}: check the baseline table in {path}. "
                                 f"Expected one matching row with {c['column']} = {c['expected']!r}.")
            result["before"] = cell[1]
        else:
            quote = c["quote"]
            if old.text.count(quote) != 1:
                raise ValueError(f"{c['id']}: the approved baseline quote must occur exactly once")
            pos = old.text.index(quote)
            result["before"] = old.ref(quote, old.first + old.text[:pos].count("\n"))

        current = self.after.find(path, heading)
        if not current:
            parent = PurePosixPath(path).parent
            def in_scope(s):
                return PurePosixPath(s.path).is_relative_to(parent)
            identical = [s for s in self.after.sections if in_scope(s) and s.heading == heading and s.text == old.text]
            if len(identical) == 1:
                return finish("moved", "Identical section content and heading at a new path.", [identical[0].ref()])
            result["suggestions"] = [p.ref() for p in self.search.rank(claim, in_scope)]
            return finish("review" if identical else "missing", "Original citation absent. Inspect possible replacements.")
        if len(current) > 1:
            return finish("review", "Multiple sections now share this heading path.")
        new = current[0]
        if c["kind"] == "cell":
            cell = table_cell(new, c["column"], c.get("row"))
            if cell is None:
                return finish("review", "Could not find exactly one matching table cell.", [new.ref()])
            if cell[0] != c["expected"]:
                result["delta"] = {"before": c["expected"], "after": cell[0]}
                return finish("changed", "The table value changed.", [cell[1]])
            return finish("stable", "The table value still matches.", [cell[1]])
        if new.text == old.text:
            quote = c["quote"]
            first = new.first + new.text[:new.text.index(quote)].count("\n")
            return finish("stable", "The cited section is unchanged.", [new.ref(quote, first)])

        candidates = self.search.rank(claim, lambda s: s.identity == new.identity, limit=8)
        if self.models is None:
            return finish("review", "The wording changed. Check that the answer still holds.",
                          [p.ref() for p in candidates[:3]] or [new.ref()])
        prior = self.models.verify(old.heading + "\n" + c["quote"], claim)
        result["baseline_nli"] = prior
        if prior["truncated"] or prior["entailment"] < THRESHOLD:
            return finish("review", "The verifier could not establish support in the approved baseline.",
                          [p.ref() for p in candidates[:3]])
        assessed = []
        supports, conflicts = [], []
        for passage in candidates:
            scores = self.models.verify(passage.context, claim)
            ref = {**passage.ref(), "nli": scores}
            assessed.append(ref)
            if scores["truncated"]:
                continue
            if (scores["entailment"] >= THRESHOLD and literals_preserved(claim, passage.context)
                    and literals_preserved(c["quote"], passage.context)):
                supports.append(ref)
            if scores["contradiction"] >= THRESHOLD:
                conflicts.append(ref)
        incomplete = len(candidates) < len(passages([new])) or any(r["nli"]["truncated"] for r in assessed)
        if incomplete or (supports and conflicts):
            return finish("review", "Coverage is incomplete or passages disagree.", (supports + conflicts or assessed)[:4])
        if conflicts:
            return finish("changed", "Current evidence contradicts the approved claim (model judgment).", conflicts)
        if supports:
            return finish("supported", "Current evidence entails the claim (model judgment).", supports)
        return finish("review", "No decisive support or contradiction.", assessed[:3])

    def run(self, claims):
        rows = [self.one(claim) for claim in claims]
        affected = sorted({r["answer_id"] for r in rows if r["status"] in FLAGGED})
        return {"schema_version": 1, "engine": "hybrid" if self.models else "rules",
                "models": self._model_info(), "source_hashes": {"before": self.before.hashes, "after": self.after.hashes},
                "counts": dict(sorted(Counter(r["status"] for r in rows).items())),
                "affected_answers": affected, "citation_repairs": [r["id"] for r in rows if r["status"] == "moved"],
                "claims": rows}

    def _model_info(self):
        if not self.models:
            return {}
        from .models import ENCODER, RERANKER, VERIFIER
        return {"retriever": list(ENCODER), "reranker": list(RERANKER), "verifier": list(VERIFIER), "nli_threshold": THRESHOLD}
