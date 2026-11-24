import argparse
from collections import Counter
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import sys
import platform

from citedelta.audit import Auditor, FLAGGED, read_claims
from citedelta.models import Models
from citedelta.output import dumps, write

ROOT = Path(__file__).resolve().parents[1]


def measure(truth, predicted):
    tp = sum(truth[k] and predicted[k] for k in truth)
    fp = sum(not truth[k] and predicted[k] for k in truth)
    fn = sum(truth[k] and not predicted[k] for k in truth)
    return {"tp": tp, "fp": fp, "fn": fn, "tn": len(truth)-tp-fp-fn,
            "precision": tp / (tp+fp) if tp+fp else None, "recall": tp / (tp+fn) if tp+fn else None}


def verify_sources():
    root = ROOT / "examples/releases"
    for item in json.loads((root / "sources.json").read_text()):
        actual = hashlib.sha256((root / item["file"]).read_bytes()).hexdigest()
        if item["sha256"] != actual:
            raise ValueError(f"Source checksum mismatch: {item['file']}")


def evaluate(hybrid, report_dir=None):
    verify_sources()
    modes = ["rules", "hybrid"] if hybrid else ["rules"]
    models = Models() if hybrid else None
    queries = json.loads((ROOT / "benchmarks/search.json").read_text())
    result = {"environment": {"python": platform.python_version(), "platform": platform.system(),
                              "architecture": platform.machine()}, "triage": {}, "retrieval": {}}
    if hybrid:
        from citedelta.models import ENCODER, RERANKER, VERIFIER
        result["environment"]["packages"] = {name: version(name) for name in
            ("numpy", "onnxruntime", "tokenizers", "huggingface-hub")}
        result["models"] = {"encoder": ENCODER, "reranker": RERANKER, "verifier": VERIFIER}
    for name in ("releases", "fieldguide"):
        base = ROOT / "examples" / name
        expected = json.loads((ROOT / "benchmarks" / f"{name}.json").read_text())
        claims = read_claims(base / "claims.jsonl")
        if {c["id"] for c in claims} != set(expected):
            raise ValueError(f"Fixture and labels differ in {name}")
        truth = {key: status in FLAGGED for key, status in expected.items()}
        result["triage"][name] = {}
        for mode in modes:
            auditor = Auditor(base / "before", base / "after", models if mode == "hybrid" else None)
            report = auditor.run(claims)
            rows = report["claims"]
            if report_dir:
                write(report_dir / f"{name}-{mode}.json", dumps(report))
            section = result["triage"][name]
            section["changed_file"] = measure(truth, {r["id"]: r["file_changed"] for r in rows})
            section[mode] = {**measure(truth, {r["id"]: r["status"] in FLAGGED for r in rows}),
                             "exact_status": sum(r["status"] == expected[r["id"]] for r in rows),
                             "claims": len(rows), "status_counts": dict(Counter(r["status"] for r in rows)),
                             "errors": [{"id": r["id"], "expected": expected[r["id"]], "actual": r["status"]}
                                        for r in rows if r["status"] != expected[r["id"]]]}
            for rerank in ([False, True] if mode == "hybrid" else [False]):
                method = ("hybrid_reranked" if rerank else "hybrid_rrf") if mode == "hybrid" else "bm25"
                records = result["retrieval"].setdefault(method, [])
                for q in queries:
                    if q["pack"] != name:
                        continue
                    target = q["path"], q["section"]
                    if not auditor.after.find(*target):
                        raise ValueError(f"Unknown retrieval target {target}")
                    ranked = auditor.search.rank(q["query"], lambda s: s.path.startswith(q["scope"]+"/"), limit=10, rerank=rerank)
                    identities = list(dict.fromkeys(p.section.identity for p in ranked))[:3]
                    rank = identities.index(target)+1 if target in identities else 0
                    records.append({"query": q["query"], "rank_at_3": rank,
                                    "top": identities[0] if identities else None})
    for method, records in list(result["retrieval"].items()):
        ranks = [row["rank_at_3"] for row in records]
        result["retrieval"][method] = {"queries": len(ranks), "top1": ranks.count(1)/len(ranks),
                                      "recall_at_3": sum(bool(r) for r in ranks)/len(ranks),
                                      "mrr_at_3": sum(1/r for r in ranks if r)/len(ranks), "cases": records}
    return result


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--hybrid", action="store_true")
    cli.add_argument("--output", type=Path)
    cli.add_argument("--reports", type=Path)
    cli.add_argument("--check", action="store_true", help="fail if measured scores fall below the committed reference")
    args = cli.parse_args()
    result = evaluate(args.hybrid, args.reports)
    failures = []
    if args.check:
        reference = json.loads((ROOT / "benchmarks/results.json").read_text(encoding="utf-8"))
        for pack, methods in result["triage"].items():
            for method, metrics in methods.items():
                for key in ("precision", "recall"):
                    if (metrics[key] or 0) + 1e-9 < (reference["triage"][pack][method][key] or 0):
                        failures.append(f"{pack}/{method}/{key}")
        for method, metrics in result["retrieval"].items():
            for key in ("top1", "recall_at_3", "mrr_at_3"):
                if metrics[key] + 1e-9 < reference["retrieval"][method][key]:
                    failures.append(f"retrieval/{method}/{key}")
    if args.output:
        write(args.output, dumps(result))
    elif not args.check:
        sys.stdout.write(dumps(result))
    if failures:
        raise SystemExit("Benchmark regression: " + ", ".join(failures))
    if args.check:
        print("Benchmark scores match or exceed the committed reference.")


if __name__ == "__main__":
    main()
