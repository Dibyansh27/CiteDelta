"""Only a new version with new, matching notes can request a release."""
from pathlib import Path
import re
import subprocess
import sys
import tomllib


def version(data):
    value = tomllib.loads(data)["project"]["version"]
    if not re.fullmatch(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}", value):
        raise ValueError("Expected a version such as 0.3.0")
    return value


def git(*args):
    return subprocess.check_output(["git", *args], encoding="utf-8").strip()


def plan(base):
    current = version(Path("pyproject.toml").read_text(encoding="utf-8"))
    old = version(git("show", f"{base}:pyproject.toml"))
    print(f"version={current}")
    if old == current:
        return False
    if tuple(map(int, current.split("."))) <= tuple(map(int, old.split("."))):
        raise ValueError("Release versions must increase")
    if git("tag", "--list", f"v{current}"):
        raise ValueError("This tag already exists")
    notes = Path("releases") / f"v{current}.md"
    if (notes.is_symlink() or not notes.is_file()
            or git("ls-tree", base, "--", notes.as_posix())
            or not notes.read_text(encoding="utf-8").strip()):
        raise ValueError(f"Add new release notes in {notes} with the version change")
    Path("dist").mkdir(exist_ok=True)
    Path("dist/notes.md").write_bytes(notes.read_bytes())
    return True


if __name__ == "__main__":
    print("ready=" + str(plan(sys.argv[1])).lower())
