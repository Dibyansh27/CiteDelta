import argparse
import json
import os
from pathlib import Path
import sys

from . import __version__
from .audit import Auditor, read_claims
from .models import Models
from .output import detail, dumps, encode_path, markdown, summary, write


def parser():
    cli = argparse.ArgumentParser(prog="citedelta", description="Find published answers affected by a source change.")
    cli.add_argument("--version", action="version", version=f"citedelta {__version__}",
                     help="show the installed version and exit")
    commands = cli.add_subparsers(dest="command", required=True)
    demo = commands.add_parser("demo", help="try the offline example with two upload limits")
    sample = Path(__file__).with_name("demo")
    demo.set_defaults(before=sample / "before", after=sample / "after",
                      claims=sample / "claims.jsonl", engine="rules")
    audit = commands.add_parser("audit", help="check answers against two folders of documentation")
    for name in ("before", "after", "claims"):
        audit.add_argument("--" + name, type=Path, required=True)
    history = commands.add_parser("git-audit", help="audit two commits without checking them out")
    history.add_argument("--repo", type=Path, default=Path("."))
    history.add_argument("--base", required=True)
    history.add_argument("--head", default="HEAD")
    history.add_argument("--docs", required=True, help="documentation folder relative to the repository root")
    history.add_argument("--claims", required=True, help="path to the claims file in the base commit")
    history.add_argument("--web-url", help="HTTPS GitHub repository URL for commit-pinned report links")
    for command in (audit, history):
        command.add_argument("--engine", choices=("rules", "hybrid"), default="rules")
    for command in (demo, audit, history):
        command.add_argument("--json", type=Path, help="write a machine-readable audit")
        command.add_argument("--markdown", type=Path, help="write an evidence report")
        command.add_argument("--fail-on-impact", action="store_true", help="exit 2 for flagged claims or moved citations")
    draft = commands.add_parser("draft", help="request and verify a review draft for one flagged claim")
    draft.add_argument("--report", type=Path, required=True)
    for key in ("id", "endpoint", "model"):
        draft.add_argument("--" + key, required=True)
    return cli


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.command == "draft":
            from .draft import generate
            report = json.loads(args.report.read_text(encoding="utf-8"))
            row = next((r for r in report["claims"] if r["id"] == args.id), None)
            if row is None:
                raise ValueError("Unknown claim ID.")
            print(dumps(generate(row, args.endpoint, args.model, Models())))
            return 0
        revisions = None
        if args.command == "git-audit":
            from .gitio import inputs
            before, after, rows, revisions = inputs(args.repo, args.base, args.head, args.docs, args.claims)
            protected = []
            manifest = args.repo / args.claims
        else:
            before, after, rows = args.before, args.after, read_claims(args.claims)
            protected = [before, after]
            manifest = args.claims
        auditor = Auditor(before, after, Models() if args.engine == "hybrid" else None)
        report = auditor.run(rows)
        if revisions:
            report["revisions"] = revisions
        if args.json and args.markdown and args.json.resolve() == args.markdown.resolve():
            raise ValueError("Choose separate paths for JSON and Markdown.")
        for dest in (args.json, args.markdown):
            if dest and (dest.resolve() == manifest.resolve() or any(dest.resolve().is_relative_to(p.resolve()) for p in protected)):
                raise ValueError("Write reports outside the input snapshots and claims file.")
        if args.markdown:
            roots = None
            if revisions and args.web_url:
                from urllib.parse import urlsplit
                parsed = urlsplit(args.web_url)
                if parsed.scheme != "https" or not parsed.hostname or parsed.query or parsed.fragment or parsed.username or parsed.password:
                    raise ValueError("Use an HTTPS repository URL for source links.")
                suffix = "" if args.docs == "." else "/" + encode_path(args.docs)
                roots = [args.web_url.rstrip("/") + "/blob/" + revisions[k] + suffix for k in ("before", "after")]
            elif not revisions:
                try:
                    roots = [encode_path(os.path.relpath(p.resolve(), args.markdown.resolve().parent)) for p in (before, after)]
                except ValueError:
                    pass  # Different Windows drives have no relative link.
            write(args.markdown, markdown(report, roots))
        if args.json:
            write(args.json, dumps(report))
        for r in report["claims"]:
            print(f"{r['status']:10} {r['id']}  {detail(r)}")
        print(summary(report))
        return 2 if args.fail_on_impact and (report["affected_answers"] or report["citation_repairs"]) else 0
    except (ValueError, OSError, RuntimeError, KeyError, IndexError, ImportError) as exc:
        print(f"citedelta: {exc}", file=sys.stderr)
        return 1
