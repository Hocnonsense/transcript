"""Static SVGs survive archiving, including inside a labelled panel."""

import base64

from transcript import compose, label, svg
from transcript.document import parse


def test_svg_label_in_compose():
    xml = '<svg xmlns="http://www.w3.org/2000/svg"><text>Map</text></svg>'
    panel = compose(label(svg(xml), "map", "Overview"))
    document = 'if "transcript.md":\n    panel\n    """\n' + panel.to_tmd() + '"""\n'
    html = parse(document, "map.tmd.py").render_html()
    expected = base64.b64encode(xml.encode()).decode()
    assert f'src="data:image/svg+xml;base64,{expected}"' in html
