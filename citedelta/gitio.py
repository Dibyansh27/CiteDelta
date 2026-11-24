"""Read committed sources as blobs without checking out either revision."""
from io import BytesIO
from pathlib import PurePosixPath
import subprocess

from .audit import parse_claims
from .corpus import Corpus, safe_path


def git(repo, *args, data=None):
    proc = subprocess.run(["git", "-C", str(repo), "--literal-pathspecs", *args], input=data, capture_output=True)
    if proc.returncode:
        raise ValueError(proc.stderr.decode(errors="replace").strip() or "Git command failed.")
    return proc.stdout


def commit(repo, ref):
    return git(repo, "rev-parse", "--verify", "--end-of-options", ref + "^{commit}").decode().strip()


def snapshot(repo, revision, folder):
    args = [] if folder == "." else [safe_path(folder)]
    listing = git(repo, "ls-tree", "-rz", "--full-tree", revision, "--", *args)
    entries = []
    for entry in listing.split(b"\0"):
        if not entry:
            continue
        meta, encoded = entry.split(b"\t", 1)
        mode, kind, oid = meta.split()
        if mode not in {b"100644", b"100755"} or kind != b"blob":
            continue
        p = PurePosixPath(encoded.decode("utf-8"))
        rel = p.relative_to(folder)
        if not any(part.startswith(".") for part in rel.parts) and rel.suffix.lower() in {".md", ".json"}:
            entries.append((rel.as_posix(), oid))
    stream = BytesIO(git(repo, "cat-file", "--batch", data=b"".join(oid+b"\n" for _, oid in entries)))
    blobs = []
    for name, oid in entries:
        header = stream.readline().split()
        if len(header) != 3 or header[:2] != [oid, b"blob"]:
            raise ValueError("Git returned an unexpected object.")
        size = int(header[2])
        body = stream.read(size)
        if len(body) != size or stream.read(1) != b"\n":
            raise ValueError("Incomplete Git blob.")
        blobs.append((name, body))
    return Corpus.from_blobs(blobs)


def inputs(repo, base, head, folder, manifest):
    before, after = commit(repo, base), commit(repo, head)
    claims = git(repo, "cat-file", "blob", f"{before}:{safe_path(manifest)}")
    return (snapshot(repo, before, folder), snapshot(repo, after, folder),
            parse_claims(claims.decode("utf-8-sig")), {"before": before, "after": after, "docs": folder, "claims": manifest})
