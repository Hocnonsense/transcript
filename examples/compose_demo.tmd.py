"""Arrange several Vega-Lite charts into one panel grid."""

import pandas as pd

from transcript import compose, label, vegalite

frame = pd.DataFrame(
    {
        "sample": ["A", "B", "C", "D"],
        "score": [0.8, 0.3, 0.9, 0.6],
        "count": [10, 25, 40, 15],
    }
)

score_by_sample = {
    "width": 360,
    "height": 240,
    "mark": "bar",
    "encoding": {
        "x": {"field": "sample", "type": "nominal"},
        "y": {"field": "score", "type": "quantitative"},
    },
}

score_by_count = {
    "width": 360,
    "height": 240,
    "mark": "point",
    "encoding": {
        "x": {"field": "count", "type": "quantitative"},
        "y": {"field": "score", "type": "quantitative"},
    },
}

fig1 = label(vegalite(score_by_sample, frame), "fig1", "Score")

if "transcript.md":
    """
    # Composed panel grid

    The first chart is labelled and rendered as a interactive SVG
    """
    fig1
    """
    ````transcript-output label=1
    fig1 'Score'
    ```transcript-output vegalite=2
    {
      "offline": true,
      "spec": {
        "data": {
          "values": [
            {
              "count": 10,
              "sample": "A",
              "score": 0.8
            },
            {
              "count": 25,
              "sample": "B",
              "score": 0.3
            },
            {
              "count": 40,
              "sample": "C",
              "score": 0.9
            },
            {
              "count": 15,
              "sample": "D",
              "score": 0.6
            }
          ]
        },
        "encoding": {
          "x": {
            "field": "sample",
            "type": "nominal"
          },
          "y": {
            "field": "score",
            "type": "quantitative"
          }
        },
        "height": 240,
        "mark": "bar",
        "width": 360
      }
    }
    ```
    ````
    """

if "transcript.md":
    """
    # Composed panel grid

    Four charts share a two-column grid. Each panel keeps its own renderer:
    the last is a static SVG, while the others upgrade to
    interactive charts when the page is online.
    """
    compose(
        fig1,
        vegalite({**score_by_sample, "mark": "tick"}, frame),
        vegalite({**score_by_count, "mark": "area"}, frame),
        vegalite(score_by_count, frame).dump(),
        ncol=2,
    )
    """
    `````transcript-output compose=1
    {"ncol":2}
    ````transcript-output label=1
    fig1 'Score'
    ```transcript-output vegalite=2
    {
      "offline": true,
      "spec": {
        "data": {
          "values": [
            {
              "count": 10,
              "sample": "A",
              "score": 0.8
            },
            {
              "count": 25,
              "sample": "B",
              "score": 0.3
            },
            {
              "count": 40,
              "sample": "C",
              "score": 0.9
            },
            {
              "count": 15,
              "sample": "D",
              "score": 0.6
            }
          ]
        },
        "encoding": {
          "x": {
            "field": "sample",
            "type": "nominal"
          },
          "y": {
            "field": "score",
            "type": "quantitative"
          }
        },
        "height": 240,
        "mark": "bar",
        "width": 360
      }
    }
    ```
    ````
    ```transcript-output vegalite=2
    {
      "offline": true,
      "spec": {
        "data": {
          "values": [
            {
              "count": 10,
              "sample": "A",
              "score": 0.8
            },
            {
              "count": 25,
              "sample": "B",
              "score": 0.3
            },
            {
              "count": 40,
              "sample": "C",
              "score": 0.9
            },
            {
              "count": 15,
              "sample": "D",
              "score": 0.6
            }
          ]
        },
        "encoding": {
          "x": {
            "field": "sample",
            "type": "nominal"
          },
          "y": {
            "field": "score",
            "type": "quantitative"
          }
        },
        "height": 240,
        "mark": "tick",
        "width": 360
      }
    }
    ```
    ```transcript-output vegalite=2
    {
      "offline": true,
      "spec": {
        "data": {
          "values": [
            {
              "count": 10,
              "sample": "A",
              "score": 0.8
            },
            {
              "count": 25,
              "sample": "B",
              "score": 0.3
            },
            {
              "count": 40,
              "sample": "C",
              "score": 0.9
            },
            {
              "count": 15,
              "sample": "D",
              "score": 0.6
            }
          ]
        },
        "encoding": {
          "x": {
            "field": "count",
            "type": "quantitative"
          },
          "y": {
            "field": "score",
            "type": "quantitative"
          }
        },
        "height": 240,
        "mark": "area",
        "width": 360
      }
    }
    ```
    ```transcript-output svg=1
    <svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" version="1.1" class="marks" width="411" height="287" viewBox="0 0 411 287"><rect width="411" height="287" fill="white"/><g fill="none" stroke-miterlimit="10" transform="translate(41,10)"><g class="mark-group role-frame root" role="graphics-object" aria-roledescription="group mark container"><g transform="translate(0,0)"><path class="background" aria-hidden="true" d="M0.5,0.5h360v240h-360Z" stroke="#ddd"/><g><g class="mark-group role-axis" aria-hidden="true"><g transform="translate(0.5,240.5)"><path class="background" aria-hidden="true" d="M0,0h0v0h0Z" pointer-events="none"/><g><g class="mark-rule role-axis-grid" pointer-events="none"><line transform="translate(0,-240)" x2="0" y2="240" stroke="#ddd" stroke-width="1" opacity="1"/><line transform="translate(45,-240)" x2="0" y2="240" stroke="#ddd" stroke-width="1" opacity="1"/><line transform="translate(90,-240)" x2="0" y2="240" stroke="#ddd" stroke-width="1" opacity="1"/><line transform="translate(135,-240)" x2="0" y2="240" stroke="#ddd" stroke-width="1" opacity="1"/><line transform="translate(180,-240)" x2="0" y2="240" stroke="#ddd" stroke-width="1" opacity="1"/><line transform="translate(225,-240)" x2="0" y2="240" stroke="#ddd" stroke-width="1" opacity="1"/><line transform="translate(270,-240)" x2="0" y2="240" stroke="#ddd" stroke-width="1" opacity="1"/><line transform="translate(315,-240)" x2="0" y2="240" stroke="#ddd" stroke-width="1" opacity="1"/><line transform="translate(360,-240)" x2="0" y2="240" stroke="#ddd" stroke-width="1" opacity="1"/></g></g><path class="foreground" aria-hidden="true" d="" pointer-events="none" display="none"/></g></g><g class="mark-group role-axis" aria-hidden="true"><g transform="translate(0.5,0.5)"><path class="background" aria-hidden="true" d="M0,0h0v0h0Z" pointer-events="none"/><g><g class="mark-rule role-axis-grid" pointer-events="none"><line transform="translate(0,240)" x2="360" y2="0" stroke="#ddd" stroke-width="1" opacity="1"/><line transform="translate(0,187)" x2="360" y2="0" stroke="#ddd" stroke-width="1" opacity="1"/><line transform="translate(0,133)" x2="360" y2="0" stroke="#ddd" stroke-width="1" opacity="1"/><line transform="translate(0,80)" x2="360" y2="0" stroke="#ddd" stroke-width="1" opacity="1"/><line transform="translate(0,27)" x2="360" y2="0" stroke="#ddd" stroke-width="1" opacity="1"/></g></g><path class="foreground" aria-hidden="true" d="" pointer-events="none" display="none"/></g></g><g class="mark-group role-axis" role="graphics-symbol" aria-roledescription="axis" aria-label="X-axis titled 'count' for a linear scale with values from 0 to 40"><g transform="translate(0.5,240.5)"><path class="background" aria-hidden="true" d="M0,0h0v0h0Z" pointer-events="none"/><g><g class="mark-rule role-axis-tick" pointer-events="none"><line transform="translate(0,0)" x2="0" y2="5" stroke="#888" stroke-width="1" opacity="1"/><line transform="translate(45,0)" x2="0" y2="5" stroke="#888" stroke-width="1" opacity="1"/><line transform="translate(90,0)" x2="0" y2="5" stroke="#888" stroke-width="1" opacity="1"/><line transform="translate(135,0)" x2="0" y2="5" stroke="#888" stroke-width="1" opacity="1"/><line transform="translate(180,0)" x2="0" y2="5" stroke="#888" stroke-width="1" opacity="1"/><line transform="translate(225,0)" x2="0" y2="5" stroke="#888" stroke-width="1" opacity="1"/><line transform="translate(270,0)" x2="0" y2="5" stroke="#888" stroke-width="1" opacity="1"/><line transform="translate(315,0)" x2="0" y2="5" stroke="#888" stroke-width="1" opacity="1"/><line transform="translate(360,0)" x2="0" y2="5" stroke="#888" stroke-width="1" opacity="1"/></g><g class="mark-text role-axis-label" pointer-events="none"><text text-anchor="start" transform="translate(0,15)" font-family="sans-serif" font-size="10px" fill="#000" opacity="1">0</text><text text-anchor="middle" transform="translate(45,15)" font-family="sans-serif" font-size="10px" fill="#000" opacity="1">5</text><text text-anchor="middle" transform="translate(90,15)" font-family="sans-serif" font-size="10px" fill="#000" opacity="1">10</text><text text-anchor="middle" transform="translate(135,15)" font-family="sans-serif" font-size="10px" fill="#000" opacity="1">15</text><text text-anchor="middle" transform="translate(180,15)" font-family="sans-serif" font-size="10px" fill="#000" opacity="1">20</text><text text-anchor="middle" transform="translate(225,15)" font-family="sans-serif" font-size="10px" fill="#000" opacity="1">25</text><text text-anchor="middle" transform="translate(270,15)" font-family="sans-serif" font-size="10px" fill="#000" opacity="1">30</text><text text-anchor="middle" transform="translate(315,15)" font-family="sans-serif" font-size="10px" fill="#000" opacity="1">35</text><text text-anchor="end" transform="translate(360,15)" font-family="sans-serif" font-size="10px" fill="#000" opacity="1">40</text></g><g class="mark-rule role-axis-domain" pointer-events="none"><line transform="translate(0,0)" x2="360" y2="0" stroke="#888" stroke-width="1" opacity="1"/></g><g class="mark-text role-axis-title" pointer-events="none"><text text-anchor="middle" transform="translate(180,30)" font-family="sans-serif" font-size="11px" font-weight="bold" fill="#000" opacity="1">count</text></g></g><path class="foreground" aria-hidden="true" d="" pointer-events="none" display="none"/></g></g><g class="mark-group role-axis" role="graphics-symbol" aria-roledescription="axis" aria-label="Y-axis titled 'score' for a linear scale with values from 0.0 to 0.9"><g transform="translate(0.5,0.5)"><path class="background" aria-hidden="true" d="M0,0h0v0h0Z" pointer-events="none"/><g><g class="mark-rule role-axis-tick" pointer-events="none"><line transform="translate(0,240)" x2="-5" y2="0" stroke="#888" stroke-width="1" opacity="1"/><line transform="translate(0,187)" x2="-5" y2="0" stroke="#888" stroke-width="1" opacity="1"/><line transform="translate(0,133)" x2="-5" y2="0" stroke="#888" stroke-width="1" opacity="1"/><line transform="translate(0,80)" x2="-5" y2="0" stroke="#888" stroke-width="1" opacity="1"/><line transform="translate(0,27)" x2="-5" y2="0" stroke="#888" stroke-width="1" opacity="1"/></g><g class="mark-text role-axis-label" pointer-events="none"><text text-anchor="end" transform="translate(-7,243)" font-family="sans-serif" font-size="10px" fill="#000" opacity="1">0.0</text><text text-anchor="end" transform="translate(-7,189.66666666666666)" font-family="sans-serif" font-size="10px" fill="#000" opacity="1">0.2</text><text text-anchor="end" transform="translate(-7,136.33333333333334)" font-family="sans-serif" font-size="10px" fill="#000" opacity="1">0.4</text><text text-anchor="end" transform="translate(-7,83.00000000000001)" font-family="sans-serif" font-size="10px" fill="#000" opacity="1">0.6</text><text text-anchor="end" transform="translate(-7,29.66666666666665)" font-family="sans-serif" font-size="10px" fill="#000" opacity="1">0.8</text></g><g class="mark-rule role-axis-domain" pointer-events="none"><line transform="translate(0,240)" x2="0" y2="-240" stroke="#888" stroke-width="1" opacity="1"/></g><g class="mark-text role-axis-title" pointer-events="none"><text text-anchor="middle" transform="translate(-24.9013671875,120) rotate(-90) translate(0,-2)" font-family="sans-serif" font-size="11px" font-weight="bold" fill="#000" opacity="1">score</text></g></g><path class="foreground" aria-hidden="true" d="" pointer-events="none" display="none"/></g></g><g class="mark-symbol role-mark marks" role="graphics-object" aria-roledescription="symbol mark container"><path aria-label="count: 10; score: 0.8" role="graphics-symbol" aria-roledescription="point" transform="translate(90,26.66666666666665)" d="M2.739,0A2.739,2.739,0,1,1,-2.739,0A2.739,2.739,0,1,1,2.739,0" stroke="#4c78a8" stroke-width="2" opacity="0.7"/><path aria-label="count: 25; score: 0.3" role="graphics-symbol" aria-roledescription="point" transform="translate(225,160.00000000000003)" d="M2.739,0A2.739,2.739,0,1,1,-2.739,0A2.739,2.739,0,1,1,2.739,0" stroke="#4c78a8" stroke-width="2" opacity="0.7"/><path aria-label="count: 40; score: 0.9" role="graphics-symbol" aria-roledescription="point" transform="translate(360,0)" d="M2.739,0A2.739,2.739,0,1,1,-2.739,0A2.739,2.739,0,1,1,2.739,0" stroke="#4c78a8" stroke-width="2" opacity="0.7"/><path aria-label="count: 15; score: 0.6" role="graphics-symbol" aria-roledescription="point" transform="translate(135,80.00000000000001)" d="M2.739,0A2.739,2.739,0,1,1,-2.739,0A2.739,2.739,0,1,1,2.739,0" stroke="#4c78a8" stroke-width="2" opacity="0.7"/></g></g><path class="foreground" aria-hidden="true" d="" display="none"/></g></g></g></svg>
    ```
    `````
    """
