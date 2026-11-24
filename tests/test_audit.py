import json
from pathlib import Path
import pytest

from citedelta.audit import Auditor, parse_claims, read_claims
from citedelta.cli import main
from citedelta.corpus import Corpus

ROOT = Path(__file__).resolve().parents[1]


def pack(name):
    root = ROOT / "examples" / name
    return Auditor(root/"before", root/"after"), read_claims(root/"claims.jsonl")


def test_real_release_deltas_and_stable_siblings():
    auditor, claims = pack("releases")
    rows = {r["id"]: r for r in auditor.run(claims)["claims"]}
    assert rows["prettier-comma"]["delta"] == {"before": '"es5"', "after": '"all"'}
    assert rows["prettier-indent"]["status"] == "stable"
    assert rows["eslint-globals"]["status"] == "missing"
    assert rows["eslint-node"]["evidence"][0]["pointer"] == "/engines/node"
    assert "3.0.0" not in rows["prettier-indent"]["before"]["quote"]


def test_relocations_and_suggestions_are_distinct():
    auditor, claims = pack("fieldguide")
    report = auditor.run(claims)
    assert report["citation_repairs"] == ["transfer"]
    mail = next(r for r in report["claims"] if r["id"] == "email")
    assert mail["status"] == "missing" and not mail["evidence"]
    assert not any(s["path"].startswith("other-product/") for s in mail["suggestions"])


def test_duplicate_relocated_sections_need_review():
    auditor, claims = pack("fieldguide")
    current = auditor.after.find("manual/operations.md", "Ownership transfer")[0]
    auditor.after.add("manual/second.md", ("## Ownership transfer\n"+current.text+"\n").encode())
    row = auditor.one(next(c for c in claims if c["id"] == "transfer"))
    assert row["status"] == "review"


def test_unapproved_or_ambiguous_baseline_is_rejected():
    auditor, claims = pack("releases")
    with pytest.raises(ValueError, match="baseline table"):
        auditor.one({**claims[0], "expected": "invented"})
    with pytest.raises(ValueError, match="Duplicate"):
        parse_claims("\n".join([json.dumps(claims[0])]*2))


def test_json_true_is_not_integer_one():
    row = dict(id="typed", answer_id="a", claim="The default count is 1", kind="json", path="x.json", pointer="/x", expected=1)
    before = Corpus.from_blobs([("x.json", b'{"x":1}')])
    after = Corpus.from_blobs([("x.json", b'{"x":true}')])
    assert Auditor(before, after).one(row)["status"] == "changed"


def test_target_reflects_source_even_after_blank_lines_move():
    a = Corpus.from_blobs([("a.md", b"# Topic\nAn example.")])
    b = Corpus.from_blobs([("a.md", b"intro\n\n# Topic\nAn example.")])
    row = dict(id="x", answer_id="a", kind="prose", claim="An example.", path="a.md", section="Topic", quote="An example.")
    result = Auditor(a, b).one(row)
    assert result["before"]["line"] == 2 and result["evidence"][0]["line"] == 4


def test_cli_gate_and_failure_leave_report_intact(tmp_path):
    root = ROOT / "examples/releases"
    output = tmp_path/"r.json"
    base = ["audit","--before",str(root/"before"),"--after",str(root/"after"),"--claims",str(root/"claims.jsonl")]
    assert main(base+["--json",str(output),"--fail-on-impact"]) == 2
    original = output.read_bytes()
    assert main(base+["--json",str(output),"--markdown",str(output)]) == 1
    assert output.read_bytes() == original
