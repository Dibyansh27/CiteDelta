"""Audit cited answers against two source snapshots."""

from importlib import metadata
from pathlib import Path


def _version():
    try:
        return metadata.version("citedelta-audit")
    except metadata.PackageNotFoundError:
        # Fresh clone that has not been installed yet: pyproject.toml is
        # the single source of the version, so read it from there.
        pyproject = Path(__file__).resolve().parent.parent / "pyproject.toml"
        try:
            import tomllib

            with pyproject.open("rb") as handle:
                return tomllib.load(handle)["project"]["version"]
        except (OSError, KeyError, ValueError):
            return "unknown"


__version__ = _version()
