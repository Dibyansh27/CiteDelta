import json
from pathlib import Path
from shutil import copytree

import pytest

from citedelta.audit import Auditor, parse_claims, read_claims
from citedelta.cli import main
from citedelta.corpus import Corpus, Section, table_cell
from citedelta.output import detail

DEMO = Path(__file__).resolve().parents[1] / "citedelta/demo"


def test_demo_from_outside_project(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert main(["demo", "--json", "out.json", "--markdown", "out.md"]) == 0
    output = capsys.readouterr().out
    assert "1 answer to review, 0 links to fix, 2 claims checked" in output
    report = json.loads(Path("out.json").read_text(encoding="utf-8"))
    assert report["affected_answers"] == ["free-faq"]
    free, pro = report["claims"]
    assert free["delta"] == {"before": "5 MB", "after": "10 MB"}
    assert free["before"]["line"] == 5
    assert free["evidence"][0]["line"] == 6
    assert free["evidence"][0]["quote"] == "| Free | 10 MB |"
    assert pro["status"] == "stable"
    md = Path("out.md").read_text(encoding="utf-8")
    assert "5 MB -> 10 MB" in md and "guide.md:6" in md
    # Windows runners can put the checkout and the report on different drives.
    # Only use relative links when possible. Never share an absolute local path.
    if DEMO.resolve().drive == tmp_path.resolve().drive:
        assert "guide.md#L6" in md
    else:
        assert "guide.md#L6" not in md and DEMO.drive not in md
    assert main(["demo", "--fail-on-impact"]) == 2


def test_report_links_to_selected_row_on_same_drive(tmp_path):
    source = copytree(DEMO, tmp_path / "upload plans")
    dest = tmp_path / "report.md"
    assert main(["audit", "--before", str(source / "before"), "--after", str(source / "after"),
                 "--claims", str(source / "claims.jsonl"), "--markdown", str(dest)]) == 0
    text = dest.read_text(encoding="utf-8")
    assert "(upload%20plans/before/guide.md#L5)" in text
    assert "(upload%20plans/after/guide.md#L6)" in text


@pytest.mark.parametrize("selector", [None, {}, [], "Free", {"Plan": 5}, {"Plan": " "},
                                      {"": "Free"}, {"Max file size": "5 MB"}])
def test_invalid_selector(selector):
    row = read_claims(DEMO / "claims.jsonl")[0]
    with pytest.raises(ValueError, match="row in line 1"):
        parse_claims(json.dumps({**row, "row": selector}))


@pytest.mark.parametrize("data", [
    "| Pro | 5 MB |",
    "| Free | 5 MB |\n| Free | 5 MB |",
    "| Free | 5 MB |\n| Pro |",
    "| Free | 5 MB |\n\n| Plan | Max file size |\n| --- | --- |\n| Free | 5 MB |",
])
def test_unclear_matches_are_never_marked_stable(data):
    text = "# Upload limits\n| Plan | Max file size |\n| --- | --- |\n" + data
    docs = Corpus.from_blobs([("guide.md", text.encode())])
    claim = read_claims(DEMO / "claims.jsonl")[0]
    assert Auditor(DEMO / "before", docs).one(claim)["status"] == "review"
    with pytest.raises(ValueError, match="baseline table"):
        Auditor(docs, DEMO / "after").one(claim)


def test_two_keys_and_escaped_pipe():
    text = ("| Size | Name | Region |\n| :--- | --- | ---: |\n"
            "| 2 MB | A\\|B | East |\n| `3 MB` | A\\|B | West |")
    section = Section("plans.md", "Plans", 11, text)
    assert table_cell(section, "Size", {"Name": "A|B"}) is None
    value, ref = table_cell(section, "Size", {"Name": "A|B", "Region": "West"})
    assert value == "3 MB" and ref["line"] == 14


def test_duplicate_header_is_ambiguous():
    text = "| Plan | Plan | Size |\n| --- | --- | --- |\n| Free | Pro | 5 MB |"
    assert table_cell(Section("guide.md", "", 1, text), "Size", {"Plan": "Free"}) is None


def test_json_type_change_is_visible_in_report():
    assert detail({"kind": "json", "delta": {"before": 1, "after": "1"}}) == '1 -> "1"'


def test_invalid_json_identifies_the_broken_line():
    with pytest.raises(ValueError, match="claims line 3"):
        parse_claims((DEMO / "claims.jsonl").read_text().rstrip() + "\n{")
