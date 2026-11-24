import pytest

from citedelta.audit import Auditor, literals_preserved
from citedelta.corpus import Corpus
from citedelta.retrieval import passages


@pytest.mark.parametrize(("claim", "source", "expected"), [
    ("The limit is 10.", "The limit is 100.", False),
    ("Set it to -1.", "Set it to 1.", False),
    ("Use `export`.", "Enable exporter.", False),
    ("Use `get.sync()`.", "Call get.sync() here.", True),
    ("The cap is 3.5%.", "The cap is 3.5%.", True)])
def test_literals(claim, source, expected):
    assert literals_preserved(claim, source) is expected


def test_positive_nli_cannot_replace_removed_baseline_api_symbol():
    old = Corpus.from_blobs([("guide.md", b"## Config\nUse `config.sync()` for synchronous reads.")])
    new = Corpus.from_blobs([("guide.md", b"## Config\nUse config to read settings.")])
    class Positive:
        def verify(self, evidence, claim):
            return {"entailment": .999, "contradiction": 0., "neutral": .001, "truncated": False}
    auditor = Auditor(old, new, Positive())
    auditor.search.rank = lambda *args, **kwargs: passages(new.sections)
    row = dict(id="sync", answer_id="a", claim="Synchronous reads are supported.", kind="prose",
               path="guide.md", section="Config", quote="Use `config.sync()` for synchronous reads.")
    assert auditor.one(row)["status"] == "review"
