"""Vega-Lite renderer: snapshot DataFrames as SVG or upgraded charts."""

from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import TYPE_CHECKING, TypeIs

from ..html.browser import chromium, javascript
from ..output import BrowserScript, Renderer
from . import ConfigType, jsonify, load_spec, register
from ._image_dump import ImageDumpMixin

if TYPE_CHECKING:
    import altair as alt

    ConfigOrFig = ConfigType | alt.TopLevelMixin

_SCRIPTS: dict[str, BrowserScript] = {
    "vega": {
        "url": "https://cdn.jsdelivr.net/npm/vega@6.4.0/build/vega.min.js",
        "integrity": (
            "sha384-VKdcJr3ZaBIJMbVcopTAI/JEuUkSY6qnwVu9iLuw0DnQ9gQ1JjsfZJhXFQAgNi43"
        ),
    },
    "vega-lite": {
        "url": "https://cdn.jsdelivr.net/npm/vega-lite@6.4.3/build/vega-lite.min.js",
        "integrity": (
            "sha384-9/70gNCfOu6G7xXvkdreMfuqAEsoaGJVXV2BN/JLRXkSmcGvnMqtsRx8HZtUWAvI"
        ),
        "window_alias": "vegaLite",
    },
    "vega-embed": {
        "url": "https://cdn.jsdelivr.net/npm/vega-embed@6.29.0/build/vega-embed.min.js",
        "integrity": (
            "sha384-M+Ax7e/WFJpxSOF09HzI+Sj4wg9ottVd/uxmV2ItGGh02fLH28t2FAOJx3TJBap5"
        ),
        "window_alias": "vegaEmbed",
    },
}

_DEFAULT_WIDTH = 800
_DEFAULT_HEIGHT = 450

_STYLE = """
/* static and interactive Vega-Lite charts */
.transcript-chart { margin: .5rem 0; text-align: center; }
.transcript-chart svg { display: block; margin: 0 auto; max-width: 100%; height: auto; }
/* The action menu reserves 38px on the right; nudge back to true center. */
.transcript-chart .vega-embed.has-actions { transform: translateX(19px); }
.transcript-status { display: block; width: max-content; margin: .15rem 0 0 auto;
                    padding: .1rem .5rem;
                    font: .72rem/1.5 ui-monospace, monospace; color: #888;
                    border: 1px solid #8884; border-radius: 999px; }
.transcript-status[data-state="rendering"] {
  color: #b8860b; border-color: #b8860b66;
}
.transcript-status[data-state="interactive"] {
  color: #3984c6; border-color: #3984c666;
}
"""

# A status hint next to every chart: ``offline`` (static preview), ``rendering``
# (loading the runtime), ``interactive`` (the dynamic chart is live).
_STATUS = (
    '<span class="transcript-status" data-state="offline" role="status">offline</span>'
)


def _records(rows):
    """Export pandas or polars rows through their public methods, without imports."""
    if callable(getattr(rows, "to_dicts", None)):
        rows = rows.to_dicts()
    elif callable(getattr(rows, "to_dict", None)) and hasattr(rows, "columns"):
        rows = rows.to_dict(orient="records")
    if not isinstance(rows, list):
        raise TypeError("DataFrame record export must return a list")
    return jsonify(rows, context="Vega-Lite output")


def is_altair_chart(value) -> TypeIs[alt.TopLevelMixin]:
    """Return whether *value* is an Altair top-level chart object."""
    try:
        import altair as alt
    except ImportError:
        return False
    return isinstance(value, alt.TopLevelMixin)


def vegalite(spec: ConfigOrFig, data=None, *, offline: bool = True):
    """Record a Vega-Lite spec, optionally replacing its data.

    ``spec`` is a TopLevelMixin, Vega-Lite specification mapping or configfile.
    When ``data`` is provided, transcript snapshots its DataFrame rows into
    the top-level ``data`` and replaces any ``data`` or ``datasets`` already
    in the spec. With no ``data`` argument, the complete spec is preserved.
    Relative filenames are resolved against the current working directory,
    like any Python file read.

    Both modes render an interactive chart when the browser can load Vega.
    By default, HTML export embeds an SVG preview for offline viewing.
    Set offline=False to skip generating the preview, or call dump() to
    record a static SVG snapshot.
    """

    if is_altair_chart(spec):
        spec = spec.to_dict()
    else:
        spec = load_spec(spec)
        if not isinstance(spec, Mapping):
            raise TypeError("Vega-Lite spec must be a mapping or a JSON/YAML filename")
    snapshot = jsonify(spec, context="Vega-Lite output")
    if data is not None:
        snapshot.pop("datasets", None)
        snapshot["data"] = {"values": _records(data)}
    snapshot.setdefault("width", _DEFAULT_WIDTH)
    snapshot.setdefault("height", _DEFAULT_HEIGHT)
    return Vegalite(snapshot, offline=offline)


@register
class Vegalite(ImageDumpMixin, Renderer):
    """An interactive Vega-Lite chart with an optional offline preview."""

    name = "vegalite"
    version = (2,)
    runtime = (
        Path(__file__).with_name("vegalite_runtime.js").read_text(encoding="utf-8")
    )
    STYLE = _STYLE

    def __init__(self, spec: dict, *, offline: bool = True):
        if not isinstance(spec, dict):
            raise ValueError("Vega-Lite spec must be a mapping")
        if not isinstance(offline, bool):
            raise ValueError("Vega-Lite offline must be a boolean")
        self.spec = spec
        self.offline = offline

    def serialize(self):
        """Return the spec and data records serialized as JSON."""
        return json.dumps(
            {"spec": self.spec, "offline": self.offline},
            sort_keys=True,
            indent=2,
            allow_nan=False,
        )

    def _dump(self, format: str | None = None):
        if format and format != "svg":
            raise NotImplementedError(f"Unsupported export format: {format!r}")
        return _svg(self.spec)

    @classmethod
    def to_html(cls, slot):
        snapshot = json.loads(slot.value)
        chart = cls(snapshot["spec"], offline=snapshot["offline"])
        body = json.dumps(chart.spec, sort_keys=True, separators=(",", ":"))
        body = body.replace("<", "\\u003c")
        if chart.offline:
            preview = f'<div class="transcript-preview">{_svg(chart.spec)}</div>'
            status = _STATUS
        else:
            preview = ""
            status = (
                '<span class="transcript-status" data-state="unavailable" '
                'role="status">'
                "Interactive renderer required</span>"
            )
        return cls._htmlout(
            f'<div class="transcript-chart">{preview}{status}'
            '<script type="application/json" class="transcript-vegalite-spec">'
            f"{body}</script></div>",
            scripts=_SCRIPTS,
        )

    sources = ["'unsafe-eval'"]  # Vega compiles expressions in the browser.


def _svg(spec: dict):
    libraries = [
        javascript(script["url"], script["integrity"]) for script in _SCRIPTS.values()
    ]
    with chromium() as browser:
        from playwright.sync_api import Error

        page = browser.new_page(offline=True)
        for library in libraries:
            page.add_script_tag(path=library)
        try:
            return page.evaluate(
                """async spec => {
                        const loader = vega.loader();
                        let blockedUrl;
                        loader.load = async url => {
                            blockedUrl = url;
                            throw new Error('External data load blocked');
                        };
                        const {view} = await vegaEmbed(document.body, spec, {
                            mode: 'vega-lite', renderer: 'svg', actions: false, loader,
                        });
                        // Vega may log a failed load and return an empty view.
                        if (blockedUrl !== undefined) {
                            throw Error('External data url not allowed: ' + blockedUrl);
                        }
                        return view.toSVG();
                    }""",
                spec,
            )
        except Error as error:
            raise ValueError(f"Vega-Lite to SVG conversion failed: {error}") from error
