"""Opt-in real CPU model checks. A primed Hugging Face cache also works offline."""
import os
import pytest

from citedelta.draft import validate_draft
from citedelta.models import Models


@pytest.mark.skipif(os.getenv("CITEDELTA_TEST_MODELS") != "1", reason="optional neural model check")
def test_real_nli_verifies_a_grounded_repair():
    ref = {"path":"manual/guide.md", "heading":"Archive retention",
           "quote":"Backup retention is now 7 days. No backups are kept beyond one week."}
    candidate = {"answer":"Backups are kept for 7 days.", "evidence_id":0, "quote":ref["quote"]}
    models = Models()
    result = validate_draft(candidate, [ref], models)
    assert result["status"] == "draft_for_review" and result["nli"]["entailment"] >= .90
    with pytest.raises(ValueError):
        validate_draft({**candidate, "answer":"Backups are kept for 30 days."}, [ref], models)
