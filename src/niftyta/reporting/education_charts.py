"""Real-data example charts for the Education page (interactive Plotly): a GFS signal with its monthly, weekly and
daily RSI, RSI divergences, and a Weinstein Stage 2 breakout on weekly candles (weinstein_figure, weinstein_trade).
The cup chart lives in niftyta.patterns.cup.figure."""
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


def weinstein_trade(d: pd.DataFrame, sig: tuple, below: np.ndarray, valid: int = 2) -> dict:
    """One Weinstein trade on daily bars, as scripts/trend_study.py runs it (no costs): buy-stop live `valid` days
    (cancelled if the stop breaks first), stop = the first stop (not raised), exit at the next open after a weekly
    close below the 30-week SMA."""
    o, h, l = (d[k].to_numpy(float) for k in ("open", "high", "low"))
    t, entry, stop, _ = sig
    n, k, fill = len(d), t + 1, None
    while k < n and k <= t + valid:
        if o[k] >= entry:
            fill = o[k]
        elif l[k] <= stop:
            break
        elif h[k] >= entry:
            fill = entry
        if fill is not None:
            break
        k += 1
    if fill is None:
        return {"filled": False}
    j, out, why = k, None, "still open"
    while j < n:
        if j > k and o[j] <= stop:
            out, why = o[j], "stop (gap)"; break
        if l[j] <= stop:
            out, why = stop, "stop"; break
        if below[j] and j + 1 < n:
            j += 1
            out, why = o[j], "weekly close below the 30-week SMA"; break
        j += 1
    j = min(j, n - 1)
    last = out if out is not None else float(d.close.iat[-1])
    return {"filled": True, "in_day": d.index[k], "in_px": fill, "out_day": d.index[j], "out_px": last, "why": why,
            "ret_pct": (last / fill - 1) * 100, "risk_pct": (1 - stop / fill) * 100,
            "R": (last - fill) / (fill - stop), "weeks": (d.index[j] - d.index[k]).days / 7}


def weinstein_figure(sym: str, d: pd.DataFrame, sig: tuple, below: np.ndarray, before: int = 45, after: int = 12):
    """Weekly chart of one Weinstein Stage 2 breakout: candles, 30-week SMA, the 26-week base high, volume with the
    2x line, buy, first stop and the exit."""
    w = d.resample("W-FRI").agg({"open": "first", "high": "max", "low": "min", "close": "last",
                                 "volume": "sum"}).dropna()
    sma30 = w.close.rolling(30).mean()
    base_hi = w.high.shift(1).rolling(26).max()
    vol2 = 2 * w.volume.shift(1).rolling(4).mean()
    t, entry, stop, _ = sig
    day = d.index[t]
    wk = w.index[w.index >= day][0]
    tr = weinstein_trade(d, sig, below)
    end_day = tr["out_day"] if tr["filled"] else day
    i0 = max(0, w.index.get_loc(wk) - before)
    i1 = min(len(w), w.index.searchsorted(end_day) + after + 1)
    v = w.iloc[i0:i1]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.72, 0.28], vertical_spacing=0.03)
    _candles(fig, v, f"{sym} weekly")
    fig.add_trace(go.Scatter(x=v.index, y=sma30.iloc[i0:i1], name="30-week SMA", line=dict(color="#ff9800", width=2)),
                  row=1, col=1)
    b0 = w.index.get_loc(wk) - 26
    fig.add_trace(go.Scatter(x=[w.index[max(b0, 0)], wk], y=[base_hi[wk]] * 2, name="Base high (26 weeks)",
                             line=dict(color="#2962ff", dash="dash", width=1.5)), row=1, col=1)
    fig.add_hline(y=stop, line_dash="dot", line_color=DOWN, annotation_text=f"first stop {stop:,.2f}", row=1, col=1)
    fig.add_annotation(x=wk, y=w.high[wk], text=f"Breakout week<br>buy above {entry:,.2f}", showarrow=True,
                       arrowhead=2, ay=-50, row=1, col=1)
    if tr["filled"] and tr["why"] != "still open":
        ow = w.index[w.index >= tr["out_day"]][0]
        fig.add_annotation(x=ow, y=tr["out_px"], text=f"Exit {tr['out_px']:,.2f}<br>({tr['why']})", showarrow=True,
                           arrowhead=2, ay=50, row=1, col=1)
    colors = [UP if c >= o else DOWN for o, c in zip(v.open, v.close)]
    fig.add_trace(go.Bar(x=v.index, y=v.volume, name="Weekly volume", marker_color=colors, opacity=0.6), row=2, col=1)
    fig.add_trace(go.Scatter(x=v.index, y=vol2.iloc[i0:i1], name="2x the previous 4 weeks",
                             line=dict(color="#787b86", dash="dot", width=1)), row=2, col=1)
    fig.update_layout(title=f"{sym}: Weinstein Stage 2 breakout, week of {wk:%d %b %Y} (weekly candles)", height=720,
                      xaxis_rangeslider_visible=False, template="plotly_white", hovermode="x unified",
                      legend=dict(orientation="h", y=1.04))
    info = {"week": wk, "buy": entry, "stop": stop, "base_high": base_hi[wk], "sma30": sma30[wk],
            "sma30_prev": sma30.shift(1)[wk], "vol_x": w.volume[wk] / (vol2[wk] / 2), **tr}
    return fig, info
