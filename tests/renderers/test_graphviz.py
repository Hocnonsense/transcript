"""DOT archives and SVG export."""

import importlib.util
from xml.etree import ElementTree

import pytest

from transcript import graphviz

DOT = 'digraph { "reads" -> "Assembly" }'


def test_archive_snapshots_dot_path(tmp_path, monkeypatch):
    path = tmp_path / "workflow.dot"
    path.write_text(DOT, encoding="utf-8")

    def unexpected_load(*args):
        pytest.fail("DOT archiving attempted to load Viz.js")

    monkeypatch.setattr("transcript.renderers.graphviz.javascript", unexpected_load)
    chart = graphviz(path)
    path.unlink()
    assert chart.to_tmd() == graphviz(DOT).to_tmd()
    assert chart.serialize() == DOT


@pytest.mark.slow
@pytest.mark.skipif(importlib.util.find_spec("playwright") is None, reason="Playwright")
def test_graphviz_dump(tmp_path):
    chart = graphviz(DOT)
    root = ElementTree.fromstring(chart.dump().serialize())
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    assert "reads" in "".join(root.itertext())
    path = tmp_path / "workflow.svg"
    assert chart.dump(path) is None
    assert chart.dump().serialize() == path.read_text(encoding="utf-8")
    with pytest.raises(ValueError, match="syntax error"):
        graphviz("digraph {").dump(path)
    assert "Assembly" in path.read_text(encoding="utf-8")
