"""Mermaid output shares the Markdown archive and supports local SVG export."""

import importlib.util
from xml.etree import ElementTree

import pytest

from transcript import markdown, mermaid

CODE = "flowchart LR\n    Reads --> Assembly"


def test_mermaid_is_a_markdown_fence():
    assert mermaid(CODE).to_tmd() == markdown(f"```mermaid\n{CODE}\n```").to_tmd()


@pytest.mark.slow
@pytest.mark.skipif(importlib.util.find_spec("playwright") is None, reason="Playwright")
def test_mermaid_dump(tmp_path):
    path = tmp_path / "chart.svg"
    chart = mermaid(CODE)
    assert chart.dump(path) is None
    root = ElementTree.parse(path).getroot()
    assert root.tag == "{http://www.w3.org/2000/svg}svg"
    assert "Assembly" in "".join(root.itertext())
    assert "Assembly" in chart.dump().serialize()
