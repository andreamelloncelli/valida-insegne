from __future__ import annotations

import tomllib
from pathlib import Path

from silverc import __version__


def test_version_matches_pyproject():
    root = Path(__file__).resolve().parent.parent
    with open(root / "pyproject.toml", "rb") as handle:
        assert tomllib.load(handle)["project"]["version"] == __version__
