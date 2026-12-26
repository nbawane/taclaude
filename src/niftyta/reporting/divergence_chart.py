"""Candles with RSI below, and each RSI divergence drawn as a line between its two swings on both panes."""
from __future__ import annotations

import pandas as pd

from ..indicators import divergence
from .lw_chart import _Chart, add_rsi_guides, chart_frame

BULL, BEAR, RSI_COLOR = "#008300", "#c62828", "#7e57c2"


def colour(kind: str) -> str:
    return BULL if "bullish" in kind else BEAR


def style(kind: str) -> str:
    return "solid" if kind.startswith("Regular") else "dashed"


def markers(found: pd.DataFrame) -> list[dict]:
    """A marker on the confirmation bar of each divergence, in time order."""
    marks = []
    for d in found.to_dict("records"):
        bull = d["bias"] == "Bullish"
        marks.append({"time": d["confirmed"], "position": "below" if bull else "above",
                      "shape": "arrow_up" if bull else "arrow_down", "color": colour(d["type"]),
                      "text": ("R" if d["type"].startswith("Regular") else "H") + ("+" if bull else "-")})
    return sorted(marks, key=lambda m: m["time"])


def chart(bars: pd.DataFrame, found: pd.DataFrame, title: str = "", rsi_period: int = 14,
          height: int = 700, visible_months: int = 12, start=None, end=None) -> _Chart:
    """Call .load() to show it in Streamlit. start/end set the visible dates (default: the last
    `visible_months` months)."""
    c = _Chart(height=height, inner_height=0.68)
    c.layout(background_color="#ffffff", text_color="#222222", font_size=12)
    c.grid(color="rgba(0,0,0,0.06)")
    c.candle_style(up_color="#26a69a", down_color="#ef5350", border_up_color="#26a69a",
                   border_down_color="#ef5350", wick_up_color="#26a69a", wick_down_color="#ef5350")
    c.crosshair(mode="normal")
    c.legend(visible=True, ohlc=True, percent=True, lines=True, color="#222222", font_size=13, text=title)
    c.set(chart_frame(bars[["open", "high", "low", "close"]].round(2)))   # no volume column: no volume series

    lower = c.create_subchart(position="bottom", width=1, height=0.32, sync=True)
    lower.layout(background_color="#ffffff", text_color="#222222", font_size=12)
    lower.grid(color="rgba(0,0,0,0.06)")
    lower.legend(visible=True, ohlc=False, percent=False, lines=True, color="#222222", font_size=12)
    add_rsi_guides(lower, bars.index)
    r = divergence.rsi(bars["close"], rsi_period).dropna().round(2)
    lower.create_line(name=f"RSI {rsi_period}", color=RSI_COLOR, width=2, price_line=False,
                      price_label=False).set(chart_frame(r.to_frame(f"RSI {rsi_period}")))

    for d in found.to_dict("records"):
        c.trend_line(d["pivot1"], d["price1"], d["pivot2"], d["price2"],
                     line_color=colour(d["type"]), width=2, style=style(d["type"]))
        # Drawings attach to a pane's candles and the RSI pane has none, so draw a two-point line there.
        seg = pd.DataFrame({d["type"]: [round(d["rsi1"], 2), round(d["rsi2"], 2)]},
                           index=pd.DatetimeIndex([d["pivot1"], d["pivot2"]]))
        lower.create_line(name=d["type"], color=colour(d["type"]), style=style(d["type"]), width=2,
                          price_line=False, price_label=False).set(chart_frame(seg))
    marks = markers(found)
    if marks:
        c.marker_list(marks)

    if end is None:
        end = bars.index.max() + pd.Timedelta(days=5)
    if start is None:
        start = max(bars.index.min(), bars.index.max() - pd.DateOffset(months=visible_months))
    for pane in (c, lower):           # both panes, so the RSI lines are on screen before any scrolling
        pane.set_visible_range(start, end)
    return c
