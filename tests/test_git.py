import json
import subprocess

from citedelta.cli import main


def test_git_uses_base_registry_and_preserves_dirty_tree(tmp_path):
    repo = tmp_path/"project"
    repo.mkdir()
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), "-c", "user.name=Test",
            "-c", "user.email=test@example.invalid", *args]).decode().strip()
    git("init", "-q")
    docs = repo/"docs with spaces"
    docs.mkdir()
    spec = docs/"api.json"
    spec.write_text('{"pageSize": 10}')
    track = repo/"claims.jsonl"
    track.write_text(json.dumps(dict(id="page",answer_id="pagination",kind="json",path="api.json",
        claim="The page size is 10",pointer="/pageSize",expected=10)))
    git("add", ".")
    git("commit", "-qm", "old")
    old = git("rev-parse", "HEAD")
    spec.write_text('{"pageSize": 20}')
    track.write_text("")
    git("add", ".")
    git("commit", "-qm", "new")
    spec.write_text("dirty working copy")
    dest = tmp_path/"report.json"
    assert main(["git-audit","--repo",str(repo),"--base",old,"--docs","docs with spaces",
                 "--claims","claims.jsonl","--json",str(dest),"--fail-on-impact"]) == 2
    report = json.loads(dest.read_text())
    assert report["claims"][0]["delta"] == {"before": 10, "after": 20}
    assert report["revisions"]["after"] == git("rev-parse","HEAD")
    assert spec.read_text() == "dirty working copy"
