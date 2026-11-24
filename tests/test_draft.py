import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

import pytest
from citedelta.draft import generate, validate_draft


class FixtureVerifier:
    def verify(self, text, claim):
        positive = "Disabled" not in text
        return {"entailment": float(positive), "contradiction": float(not positive), "truncated": False}


def test_quote_cannot_omit_surrounding_contradiction():
    claim = {"answer":"Exports are enabled.","evidence_id":0,"quote":"Exports are enabled."}
    with pytest.raises(ValueError, match="could not support"):
        validate_draft(claim, [{"quote":"Disabled. The old claim was: Exports are enabled."}], FixtureVerifier())


@pytest.mark.parametrize("bad", [
    {"answer":"12 days","evidence_id":0,"quote":"10 days"},
    {"answer":"10 days","evidence_id":4,"quote":"10 days"},
    {"answer":"10 days","evidence_id":0,"quote":"invented"}])
def test_bad_draft_is_rejected(bad):
    with pytest.raises(ValueError):
        validate_draft(bad, [{"quote":"10 days"}], FixtureVerifier())


def test_compatible_api_contract_local_only(monkeypatch):
    monkeypatch.delenv("CITEDELTA_API_KEY", raising=False)
    seen = []
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            seen.append(json.loads(self.rfile.read(int(self.headers["Content-Length"]))))
            draft = {"answer":"Backups last 10 days.","evidence_id":0,"quote":"Backups last 10 days."}
            body = json.dumps({"choices":[{"message":{"content":json.dumps(draft)}}]}).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        def log_message(self, *args):
            pass
    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.handle_request, daemon=True)
        thread.start()
        row = {"claim":"Backups last 2 days.","status":"changed",
               "evidence":[{"path":"guide.md","quote":"Backups last 10 days."}],"suggestions":[]}
        result = generate(row, f"http://127.0.0.1:{server.server_port}/v1/chat/completions", "fixture", FixtureVerifier())
        thread.join(2)
    assert result["status"] == "draft_for_review" and seen[0]["model"] == "fixture"
