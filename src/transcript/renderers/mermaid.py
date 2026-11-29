"""Mermaid diagrams in Markdown, with optional local SVG export."""

import base64
import hashlib
import os
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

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

    dump() renders locally with Playwright. Install playwright and run
    playwright install chromium for SVG export. The first export caches
    Mermaid.js under the user's cache directory.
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
        try:
            from playwright.sync_api import sync_playwright
        except ModuleNotFoundError as error:
            raise RuntimeError(
                "Mermaid SVG export requires playwright and playwright install chromium"
            ) from error
        library = _javascript()
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch()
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
