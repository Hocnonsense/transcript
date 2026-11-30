"""Mermaid diagrams in Markdown, with optional local SVG export."""

from ..html.browser import chromium, javascript
from ._image_dump import ImageDumpMixin
from .markdown import markdown


class mermaid(ImageDumpMixin, markdown):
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

    def _dump(self, format: str | None = None):
        if format and format != "svg":
            raise NotImplementedError(f"Unsupported export format: {format!r}")
        from ..html._resources import _BROWSER_RESOURCES

        resource = next(r for r in _BROWSER_RESOURCES if r["name"] == "mermaid")
        library = javascript(resource["url"], resource["integrity"])
        with chromium() as browser:
            page = browser.new_page(offline=True)
            page.add_script_tag(path=library)
            return page.evaluate(
                """async code => {
                    mermaid.initialize({startOnLoad: false});
                    return (await mermaid.render('diagram', code)).svg;
                }""",
                self.code,
            )
