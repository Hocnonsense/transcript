"""Executable Python documents with recorded outputs."""

from .execute import md
from .renderers.bitmap import bitmap, image
from .renderers.compose import compose
from .renderers.datavzrd import datavzrd
from .renderers.graphviz import graphviz
from .renderers.label import code, label
from .renderers.markdown import markdown
from .renderers.mermaid import mermaid
from .renderers.svg import svg as svg
from .renderers.table import table
from .renderers.vegalite import vegalite

__all__ = [
    "bitmap",
    "code",
    "compose",
    "datavzrd",
    "graphviz",
    "image",
    "label",
    "markdown",
    "md",
    "mermaid",
    "rule",
    "svg",
    "table",
    "vegalite",
]


def rule(name=None):
    """Declare this document's Snakemake rule.

    Requires the optional ``snakemake`` extra, imported on first call so that
    ``import transcript`` stays dependency-free.
    """
    from ._rule.core import rule as declare

    return declare(name)
