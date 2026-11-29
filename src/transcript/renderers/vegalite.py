"""Vega-Lite renderer: snapshot DataFrames as SVG or upgraded charts."""

from __future__ import annotations

import json
from collections.abc import Mapping
from typing import TYPE_CHECKING, TypeIs

from ..output import Renderer
from . import ConfigType, jsonify, load_spec, register
from ._image_dump import ImageDumpMixin

if TYPE_CHECKING:
    import altair as alt

    ConfigOrFig = ConfigType | alt.TopLevelMixin

_CDN = [
    "https://cdn.jsdelivr.net/npm/vega@6",
    "https://cdn.jsdelivr.net/npm/vega-lite@6.4",
    "https://cdn.jsdelivr.net/npm/vega-embed@6",
]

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

# The report starts from the static preview and upgrades it to an interactive
# chart once the Vega runtime is available. Offline (or with JavaScript
# disabled) the preview stays, so the report keeps working without a network.
_LOADER_SCRIPT = """
(function () {
  const charts = [];
  document.querySelectorAll('script.transcript-vegalite-spec').forEach(node => {
    charts.push({ node: node, container: node.parentElement });
  });
  if (!charts.length) return;
  const sources = __SOURCES__;
  const dark = window.matchMedia('(prefers-color-scheme: dark)');
  const darkConfig = {
    background: 'transparent',
    axis: {
      domainColor: '#888', gridColor: '#3a3a3a', tickColor: '#888',
      labelColor: '#d5d5d5', titleColor: '#d5d5d5',
    },
    legend: {labelColor: '#d5d5d5', titleColor: '#d5d5d5'},
    title: {color: '#d5d5d5'},
    view: {stroke: '#888'},
  };
  function setState(container, state) {
    const status = container.querySelector('.transcript-status');
    if (status) {
      status.dataset.state = state;
      status.textContent = state;
    }
  }
  function failed(chart) {
    const preview = chart.container.querySelector('.transcript-preview');
    setState(chart.container, preview ? 'offline' : 'unavailable');
  }
  charts.forEach(chart => setState(chart.container, 'rendering'));
  function load(src) {
    return new Promise((resolve, reject) => {
      const script = document.createElement('script');
      script.src = src;
      script.onload = resolve;
      script.onerror = reject;
      document.head.appendChild(script);
    });
  }
  function upgrade() {
    charts.forEach(chart => {
      const node = chart.node;
      const preview = chart.container.querySelector('.transcript-preview');
      const target = document.createElement('div');
      const spec = JSON.parse(node.textContent);
      const config = dark.matches ? darkConfig : {background: 'transparent'};
      vegaEmbed(target, spec, {renderer: 'svg', config}).then(
        () => {
          if (preview) preview.replaceWith(target);
          else node.before(target);
          node.remove();
          setState(chart.container, 'interactive');
        },
        () => {
          failed(chart);
        },
      );
    });
  }
  sources
    .reduce((chain, src) => chain.then(() => load(src)), Promise.resolve())
    .then(upgrade)
    .catch(() => charts.forEach(failed));
})();
""".replace("__SOURCES__", json.dumps(_CDN))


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
        return self._svg(self.spec)

    @classmethod
    def _svg(cls, parsed: dict):
        try:
            import vl_convert
        except ImportError as error:
            raise RuntimeError(
                'Vega-Lite SVG export requires: pip install "transcript.md[vegalite]"'
            ) from error
        # Keep Vega-Lite's default white background: a transparent preview
        # would render dark text invisible on the report's dark color scheme.
        return vl_convert.vegalite_to_svg(parsed, allowed_base_urls=[])

    @classmethod
    def to_html(cls, slot):
        snapshot = json.loads(slot.value)
        chart = cls(snapshot["spec"], offline=snapshot["offline"])
        body = json.dumps(chart.spec, sort_keys=True, separators=(",", ":"))
        body = body.replace("<", "\\u003c")
        if chart.offline:
            preview = f'<div class="transcript-preview">{cls._svg(chart.spec)}</div>'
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
            f"{body}</script></div>"
        )

    runtime = _LOADER_SCRIPT
    """Return the loader that upgrades previews when the CDN is reachable."""

    sources = ["https://cdn.jsdelivr.net"]
    """Allow the Vega runtime scripts from the jsDelivr CDN."""
