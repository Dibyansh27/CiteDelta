"""Audit cited answers against two source snapshots."""

from importlib import metadata
from pathlib import Path
import tomllib


def _version():
    # A checkout can share a Python environment with an older installation.
    # Prefer the version of the code that's actually running.
    pyproject = Path(__file__).resolve().parent.parent / "pyproject.toml"
    try:
        with pyproject.open("rb") as handle:
            project = tomllib.load(handle)["project"]
        if isinstance(project, dict) and project.get("name") == "citedelta-audit":
            return project["version"]
    except (OSError, KeyError, ValueError):
        pass

    try:
        return metadata.version("citedelta-audit")
    except metadata.PackageNotFoundError:
        return "unknown"


__version__ = _version()
