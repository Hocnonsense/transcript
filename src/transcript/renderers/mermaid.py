"""Mermaid diagrams in Markdown, with optional local SVG export."""

import base64
import hashlib
import os
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

from ..html.browser import chromium
from ..tmd import write
from .markdown import markdown


def _javascript():
    from ..html._resources import _BROWSER_RENDERERS

    resource = next(
        r for r in _BROWSER_RENDERERS["resources"] if r["name"] == "mermaid"
    )
    url = resource["url"]
    cache = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    path = cache / "transcript" / urlsplit(url).path.removeprefix("/npm/")
    if path.is_file():
        return path
    with urlopen(url, timeout=60) as response:
        data = response.read()
    digest = base64.b64encode(hashlib.sha384(data).digest()).decode()
    if f"sha384-{digest}" != resource["integrity"]:
        raise RuntimeError("Mermaid.js download failed its integrity check")
    path.parent.mkdir(parents=True, exist_ok=True)
    write(path, data.decode("utf-8"))
    return path


class mermaid(markdown):
    """Wrap Mermaid source in a Markdown fence for the reader's previewer.

    dump() uses the html extra to render locally.
    It caches Mermaid.js on first use.
    """

    def __init__(self, code: str):
        if not isinstance(code, str):
            raise TypeError("mermaid code must be a string")
        self.code = code
        fence = "```"
        while fence in code:
            fence += "`"
        newline = "" if code.endswith("\n") else "\n"
        super().__init__(f"{fence}mermaid\n{code}{newline}{fence}")

    def dump(self, path: str | Path, format: str | None = None):
        """Write the diagram as SVG, inferring the format from the suffix."""
        path = Path(path)
        if format is None:
            format = path.suffix
        if format.lstrip(".").lower() != "svg":
            raise ValueError(f"Unsupported Mermaid export format: {format!r}")
        library = _javascript()
        with chromium() as browser:
            page = browser.new_page(offline=True)
            page.add_script_tag(path=library)
            svg = page.evaluate(
                """async code => {
                    mermaid.initialize({startOnLoad: false});
                    return (await mermaid.render('diagram', code)).svg;
                }""",
                self.code,
            )
        write(path, svg)
