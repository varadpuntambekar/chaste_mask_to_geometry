"""Build the Sphinx docs with warnings treated as errors."""

from pathlib import Path

import pytest

pytest.importorskip("sphinx")

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "source"


def test_sphinx_docs_build_without_warnings(tmp_path):
    from sphinx.cmd.build import build_main

    out = tmp_path / "html"
    status = build_main(["-W", "--keep-going", "-b", "html", str(SOURCE), str(out)])
    assert status == 0
    assert (out / "index.html").is_file()
    assert (out / "api.html").is_file()
