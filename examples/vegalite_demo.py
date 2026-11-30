"""Render interactive charts with and without an offline preview."""

import pandas as pd

from transcript import vegalite

measurements = {
    "sample": ["A", "B", "C", "D"],
    "score": [0.8, 0.3, 0.9, 0.6],
    "count": [10, 25, 40, 15],
}
pandas_frame = pd.DataFrame(measurements)

if "transcript.md":
    """
    # Vega-Lite charts

    The bar chart includes an offline preview. The scatter plot is drawn by
    the browser when Vega loads. Hover a point to see its recorded values.

    ## Bar chart with offline preview
    """
    vegalite("vegalite.yaml", pandas_frame, offline=True)

config_dict = {
    "width": 500,
    "height": 300,
    "mark": "point",
    "encoding": {
        "x": {"field": "sample", "type": "nominal"},
        "y": {"field": "score", "type": "quantitative"},
        "tooltip": [
            {"field": "sample", "type": "nominal"},
            {"field": "score", "type": "quantitative"},
            {"field": "count", "type": "quantitative"},
        ],
    },
}

if "transcript.md":
    """
    ## Browser-rendered scatter plot
    """
    vegalite(config_dict, pandas_frame, offline=False)
