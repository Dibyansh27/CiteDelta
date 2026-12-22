import tomllib
from pathlib import Path

import pytest

from citedelta import __version__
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
