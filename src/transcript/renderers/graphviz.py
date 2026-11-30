"""Render archived Graphviz DOT in the reader's browser."""

from html import escape
from pathlib import Path

from ..html.browser import chromium, javascript
from ..output import BrowserScript, Renderer
from . import register
from ._image_dump import ImageDumpMixin
from .svg import svg

_VIZ: BrowserScript = {
    "url": "https://cdn.jsdelivr.net/npm/@viz-js/viz@3.31.0/dist/viz-global.js",
    "integrity": (
        "sha384-iX6VK6ib27dxYB4T470zbHOsDDoLewuYvrIgv2B3XXe8kgfKsGMf8QIleFy6VPi4"
    ),
    "window_alias": "Viz",
}


@register
class graphviz(ImageDumpMixin, Renderer):
    """Wrap DOT text or snapshot a UTF-8 DOT file supplied as a Path."""

    name = "graphviz"
    version = (1,)
    runtime = (
        Path(__file__).with_name("graphviz_runtime.js").read_text(encoding="utf-8")
    )
    sources = ["'wasm-unsafe-eval'"]
    STYLE = svg.STYLE

    def __init__(self, source: str | Path):
        if isinstance(source, Path):
            source = source.read_text(encoding="utf-8")
        if not isinstance(source, str):
            raise TypeError("graphviz source must be DOT text or a Path")
        self.source = source

    def serialize(self):
        return self.source

    def _dump(self, format: str | None = None):
        if format and format != "svg":
            raise ValueError(f"Unsupported Graphviz export format: {format!r}")
        library = javascript(_VIZ["url"], _VIZ["integrity"])
        with chromium() as browser:
            page = browser.new_page(offline=True)
            # Viz resolves its embedded WASM relative to a non-opaque document URL.
            page.set_content('<base href="https://viz.invalid/">')
            page.add_script_tag(path=library)
            result = page.evaluate(
                """async dot => (await Viz.instance()).render(dot, {format: 'svg'})""",
                self.source,
            )
        if result["status"] == "failure":
            messages = "; ".join(error["message"] for error in result["errors"])
            raise ValueError(f"Invalid Graphviz DOT: {messages}")
        return result["output"]

    @classmethod
    def to_html(cls, slot):
        return cls._htmlout(
            f'<pre class="transcript-dot">{escape(slot.value)}</pre>',
            scripts={"viz-js": _VIZ},
            boxed=False,
        )
