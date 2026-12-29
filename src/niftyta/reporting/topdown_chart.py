"""Month, week and day charts of several instruments on one page, synced by date."""
from __future__ import annotations

import pandas as pd

from ..pipeline.topdown import TIMEFRAMES
from . import mtf_chart

VISIBLE_MONTHS = {"1M": 120, "1W": 36, "1D": 12}
ROW, GAP, TOOLBAR = 430, 10, 44
LAYOUTS = {"vertical": "A column for each (month, week, day stacked)",
           "horizontal": "A row for each (month, week, day side by side)"}


def _candles(frame: pd.DataFrame) -> list[dict]:
    out = []
    for date, o, h, low, c in frame[["open", "high", "low", "close"]].itertuples():
        bar = {"time": mtf_chart._seconds(date)}
        if pd.notna(c):
            bar.update(open=round(o, 2), high=round(h, 2), low=round(low, 2), close=round(c, 2))
        out.append(bar)
    return out


def panes(names: list[str], instruments: list[dict[str, pd.DataFrame]], data_to: list,
          steps: list[dict] | None = None) -> list[dict]:
    """instruments: aligned views (topdown.align), one per name; data_to: each one's last daily date;
    steps: each one's replay steps by timeframe (topdown.replay_steps)."""
    out = []
    for group, (name, views, last) in enumerate(zip(names, instruments, data_to)):
        for rule, title in TIMEFRAMES:
            frame = views[rule]
            line = {"label": "RSI", "color": "#2962ff", "above": 60,
                    "data": mtf_chart._points(frame["rsi"], 60, "#2962ff")}
            pane = {"group": group, "name": name, "rank": mtf_chart.RANK[rule], "title": title, "rsi": True,
                    "months": VISIBLE_MONTHS[rule], "candles": _candles(frame), "overlays": [], "panel": [line],
                    "markers": [], "levels": [], "used": []}
            if steps and rule in steps[group]:
                pane["steps"] = steps[group][rule]
            for i in frame["forming"].to_numpy().nonzero()[0]:     # fainter, and labelled in the legend
                bar = pane["candles"][i]
                up = bar["close"] >= bar["open"]
                faint = "rgba(38,166,154,0.45)" if up else "rgba(239,83,80,0.45)"
                bar.update(color=faint, wickColor=faint)
                pane["forming"] = {"time": bar["time"], "asof": mtf_chart._seconds(last)}
            pane["patterns"] = mtf_chart.pattern_marks(frame[~frame["forming"].astype(bool)])   # completed only
            pane["divs"] = mtf_chart.divergences(frame[~frame["forming"].astype(bool)], rule)
            out.append(pane)
    return out


def html(chart_panes: list[dict], layout: str = "vertical") -> str:
    return mtf_chart.html(chart_panes, "", layout, grid=True)


def height() -> int:
    return TOOLBAR + 3 * (ROW + GAP) + 10
