"""Static SVG snapshots."""

import base64
from xml.etree import ElementTree

from ..output import Renderer
from . import register


@register
class svg(Renderer):
    """A standalone SVG document stored as XML in the archive."""

    name = "svg"
    version = (1,)
    STYLE = (
        ".transcript-svg {"
        "  display: block; max-width: 100%; height: auto; margin: auto;"
        "}"
    )

    def __init__(self, source: str):
        if ElementTree.fromstring(source).tag != "{http://www.w3.org/2000/svg}svg":
            raise ValueError("Expected an SVG document")
        self.source = source

    def serialize(self):
        return self.source

    @classmethod
    def to_html(cls, slot):
        return cls(slot.value).render_image()

    def render_image(self):
        encoded = base64.b64encode(self.source.encode("utf-8")).decode("ascii")
        return self._htmlout(
            f'<img class="transcript-svg" src="data:image/svg+xml;base64,{encoded}"'
            ' alt="SVG diagram">',
            boxed=False,
        )
