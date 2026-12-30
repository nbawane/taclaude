"""Real-data example charts for the Education page (interactive Plotly): a GFS signal with its monthly, weekly and
daily RSI, and RSI divergences. The cup chart lives in niftyta.patterns.cup.figure."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import talib
from plotly.subplots import make_subplots

from ..backtest.gfs_video import VARIANTS, variant_signals
from ..strategies.base import config
from .mtf_chart import divergences

UP, DOWN = "#26a69a", "#ef5350"


def rsi_guides(fig: go.Figure, row: int) -> None:
    """The project's RSI levels: 40 and 60 lines with a faint band between, very dotted 20 and 80."""
    fig.add_hrect(y0=40, y1=60, fillcolor="rgba(41,98,255,0.06)", line_width=0, row=row, col=1)
    for y in (40, 60):
        fig.add_hline(y=y, line_color="#9598a1", line_width=1, row=row, col=1)
    for y in (20, 80):
        fig.add_hline(y=y, line_color="#9598a1", line_width=1, line_dash="dot", row=row, col=1)
    fig.update_yaxes(range=[10, 90], row=row, col=1)


def _candles(fig: go.Figure, d: pd.DataFrame, name: str) -> None:
    fig.add_trace(go.Candlestick(x=d.index, open=d.open, high=d.high, low=d.low, close=d.close, name=name,
                                 increasing_line_color=UP, decreasing_line_color=DOWN), row=1, col=1)


def gfs_signals(d: pd.DataFrame, variant: str) -> tuple[pd.DatetimeIndex, object]:
    """The signal days of one GFS variant (confirmation candles), and the Setup with the live RSI readings."""
    var, s = variant_signals(d[["open", "high", "low", "close"]], dict(config()["gfs_video"]), (variant,))
    return d.index[var[variant][0]], s


def gfs_figure(sym: str, d: pd.DataFrame, variant: str, day: pd.Timestamp, before: int = 120, after: int = 60):
    """Price around one GFS signal (buy above the confirmation candle, stop at its low) and the three RSIs below."""
    days, s = gfs_signals(d, variant)
    t = d.index.get_loc(day)
    lo, hi = max(0, t - before), min(len(d), t + after + 1)
    w = d.iloc[lo:hi]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.65, 0.35], vertical_spacing=0.03)
    _candles(fig, w, sym)
    h, l = d.high.iat[t], d.low.iat[t]
    fig.add_hline(y=h, line_dash="dot", line_color="#089981", annotation_text=f"buy above {h:.2f}", row=1, col=1)
    fig.add_hline(y=l, line_dash="dot", line_color=DOWN, annotation_text=f"stop {l:.2f} (candle low)", row=1, col=1)
    fig.add_annotation(x=day, y=h, text="Confirmation<br>candle", showarrow=True, arrowhead=2, ay=-45, row=1, col=1)
    for k, (vals, color, label) in enumerate(((s.rsi_month, "#ff9800", "Monthly RSI (live)"),
                                              (s.rsi_week, "#8e24aa", "Weekly RSI (live)"),
                                              (s.rsi_day, "#2962ff", "Daily RSI"))):
        fig.add_trace(go.Scatter(x=w.index, y=vals[lo:hi], name=label, line=dict(color=color, width=1.6 if k == 2 else 1.2)),
                      row=2, col=1)
    rsi_guides(fig, 2)
    up = np.flatnonzero(s.rsi_day[:t] >= 60)
    low = float(np.nanmin(s.rsi_day[up[-1] + 1:t + 1])) if len(up) and up[-1] + 1 <= t else np.nan
    fig.update_layout(title=f"{sym}: {VARIANTS[variant].split(':')[0]} signal on {day:%d %b %Y}", height=720,
                      xaxis_rangeslider_visible=False, template="plotly_white", hovermode="x unified",
                      legend=dict(orientation="h", y=1.04))
    info = {"monthly": s.rsi_month[t], "weekly": s.rsi_week[t], "daily": s.rsi_day[t], "pullback_low": low,
            "buy": h, "stop": l, "risk_pct": (1 - l / h) * 100,
            "after_60d_high_pct": (d.high.iloc[t + 1:t + 61].max() / h - 1) * 100 if t + 1 < len(d) else np.nan}
    return fig, info


def divergence_figure(sym: str, d: pd.DataFrame, days: int = 500):
    """The last `days` candles with every regular RSI divergence (the chart's Divergence button rules)."""
    w = d.iloc[-days:]
    rsi = pd.Series(talib.RSI(d.close.to_numpy(float), 14), index=d.index).iloc[-days:]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.65, 0.35], vertical_spacing=0.03)
    _candles(fig, w, sym)
    fig.add_trace(go.Scatter(x=w.index, y=rsi, name="Daily RSI", line=dict(color="#2962ff", width=1.4)), row=2, col=1)
    rsi_guides(fig, 2)
    found = [x for x in divergences(d[["open", "high", "low", "close"]], "1D")
             if pd.Timestamp(x["t1"], unit="s") >= w.index[0]]
    for x in found:
        t1, t2 = pd.Timestamp(x["t1"], unit="s"), pd.Timestamp(x["t2"], unit="s")
        color = DOWN if x["kind"] == "bear" else "#089981"
        fig.add_trace(go.Scatter(x=[t1, t2], y=[x["p1"], x["p2"]], mode="lines+markers", showlegend=False,
                                 line=dict(color=color, width=2, dash="dash")), row=1, col=1)
        fig.add_trace(go.Scatter(x=[t1, t2], y=[x["r1"], x["r2"]], mode="lines+markers", showlegend=False,
                                 line=dict(color=color, width=2)), row=2, col=1)
        fig.add_annotation(x=t2, y=x["p2"], text="Bear div" if x["kind"] == "bear" else "Bull div", showarrow=True,
                           arrowhead=2, ay=-35 if x["kind"] == "bear" else 35, font=dict(color=color), row=1, col=1)
    fig.update_layout(title=f"{sym}: RSI divergences, last {days} trading days", height=700,
                      xaxis_rangeslider_visible=False, template="plotly_white", hovermode="x unified",
                      legend=dict(orientation="h", y=1.04))
    return fig, found
