import pytest

from citedelta.corpus import Section, lookup, safe_path, sections, table_cell


@pytest.mark.parametrize(("ptr", "expected"), [
    ("/a~1b/~0/1", (True, None)), ("/a~1b/~0/01", (False, None)),
    ("/a~1b/~0/-1", (False, None)), ("/absent", (False, None)), ("/", (True, False))])
def test_json_pointer(ptr, expected):
    assert lookup({"a/b": {"~": [0, None]}, "": False}, ptr) == expected


@pytest.mark.parametrize("path", ["../outside.md", "/absolute.md", "C:/docs.md", "dir\\guide.md", "./file.md"])
def test_corpus_paths(path):
    with pytest.raises(ValueError):
        safe_path(path)


def test_heading_and_table_inside_fence_are_data():
    text = "# Guide\n\n## Limits\n~~~md\n# Fake\n| Default |\n| --- |\n| wrong |\n~~~\n\n| Default |\n| --- |\n| `12` |"
    s, = sections("guide.md", text)
    assert s.heading == "Guide / Limits"
    value, ref = table_cell(s, "Default")
    assert value == "12"
    assert text.splitlines()[ref["line"]-1:ref["end_line"]] == ref["quote"].splitlines()


def test_multiline_or_multiple_tables_cannot_prove_one_cell():
    table = "| Default |\n| --- |\n| 12 |"
    for text in (table+"\n| 42 |", table+"\n\n"+table):
        assert table_cell(Section("a.md", "", 1, text), "Default") is None
