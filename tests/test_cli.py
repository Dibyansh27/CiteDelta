import tomllib
from pathlib import Path

import pytest

from citedelta import __version__, _version
from citedelta.cli import main


def test_version_flag_prints_name_and_version(capsys):
    with pytest.raises(SystemExit) as excinfo:
        main(["--version"])
    assert excinfo.value.code == 0
    assert capsys.readouterr().out.strip() == f"citedelta {__version__}"


def test_version_matches_pyproject():
    pyproject = Path(__file__).resolve().parent.parent / "pyproject.toml"
    with pyproject.open("rb") as handle:
        declared = tomllib.load(handle)["project"]["version"]
    assert __version__ == declared


def test_checkout_version_wins_over_an_older_install(monkeypatch):
    monkeypatch.setattr("citedelta.metadata.version", lambda name: "0.0.1")
    assert _version() == __version__


def test_installed_version_ignores_unrelated_project(monkeypatch, tmp_path):
    monkeypatch.setattr("citedelta.__file__", str(tmp_path / "citedelta" / "__init__.py"))
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "other"\nversion = "9.9.9"')
    monkeypatch.setattr("citedelta.metadata.version", lambda name: "1.2.3")
    assert _version() == "1.2.3"
