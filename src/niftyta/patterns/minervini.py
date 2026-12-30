"""Mark Minervini (Trade Like a Stock Market Wizard; Think & Trade Like a Champion): the trend template and the
volatility contraction pattern (VCP). Rules as summarised in docs/research/cup_variations.md; numbers from secondary
sources, so treat them as our reading of his method.

Trend template (all on the same day):
  1 close above the 150- and 200-day SMA          2 150-day SMA above the 200-day SMA
  3 200-day SMA rising for at least a month (above its value 21 days ago)
  4 50-day SMA above the 150- and 200-day SMA     5 close above the 50-day SMA
  6 close at least 30% above the 52-week low      7 close within 25% of the 52-week high
  8 relative strength rank >= 70 (12-month return ranked against every stored stock that day; passed in)
VCP, Minervini's rules only (docs/strategies/vcp.md; nothing added where he gives no clear rule) - vcp_setups():
  base = from the highest high of the last `base_days` (130); contractions = pullbacks from swing highs (k=3) to the
  next swing low. Rules, on the setup day's close:
  1 trend template true                       2 at least 2 contractions, each smaller than the one before
  3 the highs flat or lower: no contraction starts above the base top, none more than 2% above the previous high
  4 first contraction at most 35%, last at most 10%
  5 volume dries up: average volume of the last contraction below the 50-day average
  6 close still at or below the pivot (= the high of the last contraction) and above the last contraction's low
  7 stop = the last contraction's low, at most 10% below the pivot
  Trade: buy-stop at the pivot the next day (fill = pivot, or the open if it gaps above); skip if the gap makes the
  risk above 10%. Minervini gives no fixed exit, so the exit is a test choice (close below the 50- or 150-day SMA).
Older reading kept for the research script only: vcp_breakouts() (close above the pivot, 0.8x shrink, no volume rule).
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def trend_template(c: np.ndarray, rs: np.ndarray | None = None) -> np.ndarray:
    s = pd.Series(c)
    m50, m150, m200 = (s.rolling(n).mean().to_numpy() for n in (50, 150, 200))
    lo52, hi52 = s.rolling(252, min_periods=200).min().to_numpy(), s.rolling(252, min_periods=200).max().to_numpy()
    with np.errstate(invalid="ignore"):
        ok = ((c > m150) & (c > m200) & (m150 > m200) & (m200 > np.r_[np.full(21, np.nan), m200[:-21]])
              & (m50 > m150) & (m50 > m200) & (c > m50) & (c >= lo52 * 1.30) & (c >= hi52 * 0.75))
        if rs is not None:
            ok &= rs >= 0.70
    return ok


def swings(x: np.ndarray, k: int, high: bool) -> np.ndarray:
    s = pd.Series(x)
    left = s.shift(1).rolling(k).max() if high else s.shift(1).rolling(k).min()
    right = (s[::-1].shift(1).rolling(k).max() if high else s[::-1].shift(1).rolling(k).min())[::-1]
    return np.flatnonzero((s > left) & (s > right)) if high else np.flatnonzero((s < left) & (s < right))


def contractions(h: np.ndarray, l: np.ndarray, t: int, base_days: int = 130, k: int = 3) -> list[tuple]:
    """[(swing-high index, swing-low index, depth)] in the base ending at day t, using swings confirmed by t."""
    start = max(0, t - base_days)
    top = start + int(np.argmax(h[start:t + 1]))
    s0 = max(0, top - k)                    # swings only need k bars on each side: slice for speed, same result
    hs = [s0 + i for i in swings(h[s0:t + 1], k, True) if top <= s0 + i <= t - k]
    ls = [s0 + i for i in swings(l[s0:t + 1], k, False) if top <= s0 + i <= t - k]
    if top not in hs:
        hs = [top] + hs
    out = []
    for a in hs:
        nxt = [j for j in ls if j > a]
        if not nxt:
            break
        b = nxt[0]
        later = [i for i in hs if i > a]
        if later and later[0] < b:          # another high before the low: keep the higher one
            continue
        out.append((a, b, 1 - l[b] / h[a]))
    # keep a descending sequence of highs (each contraction starts at or below the previous high)
    seq = []
    for a, b, dep in out:
        if not seq or h[a] <= h[seq[-1][0]] * 1.02:
            seq.append((a, b, dep))
    return seq


def vcp_breakouts(h: np.ndarray, l: np.ndarray, c: np.ndarray, tt: np.ndarray, shrink: float = 0.8,
                  first_max: float = 0.35, last_max: float = 0.10) -> list[dict]:
    """Every VCP breakout day: {t, pivot, contraction_low, depths}."""
    out, n = [], len(c)
    top10 = pd.Series(h).shift(1).rolling(10).max().to_numpy()
    for t in np.flatnonzero(c > top10):         # only days that close above the last 10 days' highs
        if t < 200 or not tt[t]:
            continue
        seq = contractions(h, l, t - 1)
        if len(seq) < 2:
            continue
        deps = [d for _, _, d in seq]
        if deps[0] > first_max or deps[-1] > last_max or any(b > a * shrink for a, b in zip(deps, deps[1:])):
            continue
        a, b, _ = seq[-1]
        pivot = h[a:t].max()
        if c[t] > pivot >= c[t - 1]:
            out.append({"t": t, "pivot": pivot, "contraction_low": l[b:t].min(), "depths": deps})
    return out


def vcp_setup(h: np.ndarray, l: np.ndarray, c: np.ndarray, v: np.ndarray, vol50: np.ndarray, t: int,
              first_max: float = 0.35, last_max: float = 0.10, max_risk: float = 0.10, dry_up: bool = True,
              base_days: int = 130) -> dict | None:
    """Minervini VCP on day t's close (rules 2-7 of the module doc; the trend template is checked by the caller):
    {pivot, stop, depths, contractions, risk, last_vol_x} or None."""
    seq = contractions(h, l, t, base_days)
    if len(seq) < 2:
        return None
    deps = [d for _, _, d in seq]
    if deps[0] > first_max or deps[-1] > last_max or any(b >= a for a, b in zip(deps, deps[1:])):
        return None
    a, b, _ = seq[-1]
    pivot, stop = h[a:t + 1].max(), l[b:t + 1].min()
    if not stop < c[t] <= pivot or (pivot - stop) / pivot > max_risk:
        return None
    vol_x = np.nanmean(v[a:t + 1]) / vol50[t] if vol50[t] > 0 else np.nan
    if dry_up and not vol_x < 1.0:
        return None
    return {"pivot": pivot, "stop": stop, "depths": deps, "contractions": seq, "risk": (pivot - stop) / pivot,
            "last_vol_x": vol_x}


def vcp_setups(h: np.ndarray, l: np.ndarray, c: np.ndarray, v: np.ndarray, tt: np.ndarray, all_days: bool = False,
               **kw) -> dict[int, dict]:
    """{setup day t: vcp_setup(...)} for every day a VCP setup is valid with the trend template true. Unless all_days,
    only days whose next high clears the last 4 highs are checked (the pivot is at least that high, so no other day
    can fill the buy-stop), plus the last day (live setups)."""
    n = len(c)
    vol50 = pd.Series(v).rolling(50).mean().to_numpy()
    if all_days:
        days = range(200, n)
    else:
        top4 = pd.Series(h).rolling(4).max().to_numpy()
        days = [t for t in np.flatnonzero(h[1:] > top4[:-1]) if t >= 200] + [n - 1]
    out = {}
    for t in days:
        if tt[t]:
            x = vcp_setup(h, l, c, v, vol50, t, **kw)
            if x:
                out[t] = x
    return out


_RET252 = None


def _all_returns() -> pd.DataFrame:
    """12-month returns of every stored stock (dates x symbols), loaded once."""
    global _RET252
    if _RET252 is None:
        import duckdb
        from ..data.store import DEFAULT_DB
        with duckdb.connect(str(DEFAULT_DB), read_only=True) as c:
            px = c.execute("SELECT symbol, date, adj_close FROM yfinance_prices_daily").df()
        px["date"] = pd.to_datetime(px["date"])
        _RET252 = px.pivot_table(index="date", columns="symbol", values="adj_close").pct_change(252, fill_method=None)
    return _RET252


def rs_percentile(close: pd.Series) -> np.ndarray:
    """Minervini's relative strength rank for any price series: the share of stored stocks whose 12-month return was
    below this series' 12-month return on each day (0-1; NaN before a year of data)."""
    mine = close.pct_change(252, fill_method=None)
    allr = _all_returns().reindex(close.index)
    below = allr.lt(mine, axis=0).sum(axis=1)
    count = allr.notna().sum(axis=1)
    out = (below / count.where(count > 0)).to_numpy(float).copy()
    out[mine.isna().to_numpy()] = np.nan
    return out


def template_checks(c: np.ndarray, t: int, rs: float | None) -> list[tuple[str, bool, str]]:
    """The 8 trend-template conditions on day t, each (name, passed, values)."""
    s = pd.Series(c)
    m50, m150, m200 = (s.rolling(n).mean().to_numpy() for n in (50, 150, 200))
    lo, hi = s.iloc[max(0, t - 251):t + 1].min(), s.iloc[max(0, t - 251):t + 1].max()
    return [("Close above the 150- and 200-day SMA", c[t] > m150[t] and c[t] > m200[t],
             f"{c[t]:.1f} vs {m150[t]:.1f} / {m200[t]:.1f}"),
            ("150-day SMA above the 200-day", m150[t] > m200[t], f"{m150[t]:.1f} vs {m200[t]:.1f}"),
            ("200-day SMA rising (vs a month ago)", m200[t] > m200[t - 21], f"{m200[t]:.1f} vs {m200[t - 21]:.1f}"),
            ("50-day SMA above the 150 and 200", m50[t] > m150[t] and m50[t] > m200[t], f"{m50[t]:.1f}"),
            ("Close above the 50-day SMA", c[t] > m50[t], f"{c[t]:.1f} vs {m50[t]:.1f}"),
            ("At least 30% above the 52-week low", c[t] >= lo * 1.3, f"{(c[t] / lo - 1) * 100:.0f}% above {lo:.1f}"),
            ("Within 25% of the 52-week high", c[t] >= hi * 0.75, f"{(1 - c[t] / hi) * 100:.0f}% below {hi:.1f}"),
            ("Relative strength rank >= 70", rs is not None and rs >= 0.7, f"{rs * 100:.0f}" if rs == rs else "-")]


def figure(sym: str, d: pd.DataFrame, day: str | None = None):
    """(plotly figure, info) for a Minervini VCP breakout (the day the price crossed the pivot) on `day`, or the latest
    one: contractions drawn high-to-low with their depth, pivot, stop, 50/150/200-day SMAs and volume."""
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    o, h, l, c, v = (d[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
    rs = rs_percentile(d["close"])
    tt = trend_template(c, rs)
    found = [(s_ + 1, x) for s_, x in vcp_setups(h, l, c, v, tt).items() if s_ + 1 < len(c) and h[s_ + 1] > x["pivot"]]
    if day is not None:
        found = [f for f in found if d.index[f[0]] == pd.Timestamp(day)]
    if not found:
        raise ValueError(f"{sym}: no VCP breakout" + (f" on {day}" if day else ""))
    t, x = found[-1]
    seq = x["contractions"]
    buy = max(o[t], x["pivot"])
    lo_i, hi_i = max(0, seq[0][0] - 60), min(len(c), t + 60)
    ix = d.index[lo_i:hi_i]
    s = pd.Series(c)
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.75, 0.25], vertical_spacing=0.03)
    fig.add_trace(go.Candlestick(x=ix, open=o[lo_i:hi_i], high=h[lo_i:hi_i], low=l[lo_i:hi_i], close=c[lo_i:hi_i],
                                 name=sym), row=1, col=1)
    for n, color in ((50, "#2962ff"), (150, "#ff9800"), (200, "#8e24aa")):
        fig.add_trace(go.Scatter(x=ix, y=s.rolling(n).mean().to_numpy()[lo_i:hi_i], name=f"{n}-day SMA",
                                 line=dict(color=color, width=1.2)), row=1, col=1)
    for k, (a, b, dep) in enumerate(seq, 1):
        fig.add_trace(go.Scatter(x=[d.index[a], d.index[b]], y=[h[a], l[b]], mode="lines+markers", showlegend=False,
                                 line=dict(color="#ef5350", width=2, dash="dash")), row=1, col=1)
        fig.add_annotation(x=d.index[b], y=l[b], text=f"C{k}: -{dep:.0%}", showarrow=True, arrowhead=2, ay=35,
                           font=dict(color="#ef5350"), row=1, col=1)
    fig.add_hline(y=x["pivot"], line_dash="dot", line_color="#2962ff", annotation_text=f"pivot {x['pivot']:.1f}",
                  row=1, col=1)
    fig.add_hline(y=x["stop"], line_dash="dot", line_color="#ef5350",
                  annotation_text=f"stop (last contraction low) {x['stop']:.1f}", annotation_position="bottom right",
                  row=1, col=1)
    fig.add_annotation(x=d.index[t], y=h[t], text=f"Breakout<br>bought {buy:.1f}", showarrow=True, arrowhead=2,
                       ay=-50, font=dict(color="#089981"), row=1, col=1)
    vol50 = pd.Series(v).rolling(50).mean().to_numpy()
    fig.add_trace(go.Bar(x=ix, y=v[lo_i:hi_i], name="Volume", opacity=0.6,
                         marker_color=["#26a69a" if c[i] >= o[i] else "#ef5350" for i in range(lo_i, hi_i)]), row=2, col=1)
    fig.add_trace(go.Scatter(x=ix, y=vol50[lo_i:hi_i], name="50-day avg volume", line=dict(color="#2962ff", width=1)),
                  row=2, col=1)
    f0, f1 = max(0, seq[0][0] - 20), min(len(c) - 1, t + 25)
    pad = (h[f0:f1 + 1].max() - l[f0:f1 + 1].min()) * 0.08
    fig.update_xaxes(range=[d.index[f0], d.index[f1]])
    fig.update_yaxes(range=[l[f0:f1 + 1].min() - pad, h[f0:f1 + 1].max() + pad], row=1, col=1)
    fig.update_yaxes(range=[0, np.nanmax(v[f0:f1 + 1]) * 1.15], row=2, col=1)
    fig.update_layout(title=f"{sym}: VCP breakout {d.index[t]:%d %b %Y} (contractions "
                            + " > ".join(f"{dd:.0%}" for _, _, dd in seq) + ")", height=800, template="plotly_white",
                      xaxis_rangeslider_visible=False, hovermode="x unified", legend=dict(orientation="h", y=1.03))
    info = {"breakout": d.index[t].date(), "close": c[t], "pivot": x["pivot"], "buy": buy, "stop": x["stop"],
            "risk_%": round((buy - x["stop"]) / buy * 100, 1),
            "contractions": [(d.index[a].date(), h[a], d.index[b].date(), l[b], dep) for a, b, dep in seq],
            "breakout_vol_x": v[t] / vol50[t - 1], "last_vol_x": x["last_vol_x"],
            "checks": template_checks(c, t, float(rs[t])), "last_close": c[-1], "last_date": d.index[-1].date()}
    return fig, info


def weekly_figure(sym: str, d: pd.DataFrame, legs: list[tuple[str, str]], start: str | None = None,
                  notes: list[tuple[str, str]] | None = None):
    """Weekly explainer chart of a VCP: legs = [(high date, low date), ...] (daily dates inside the weeks), each drawn
    as a contraction with its depth; rising lows joined; pivot = the last leg's high; this week's candle as the
    breakout with its low as the stop; 30-week SMA (~150-day); volume; weekly RSI with 40/60 lines and band, 20/80
    dotted. notes = [(date, text)] extra labels on the daily high of that date (e.g. a one-day spike)."""
    import plotly.graph_objects as go
    import talib
    from plotly.subplots import make_subplots
    highs = [d.high.loc[pd.Timestamp(hd)] for hd, _ in legs]
    if any(b_ > a_ * 1.02 for a_, b_ in zip(highs, highs[1:])):
        raise ValueError(f"{sym}: the contraction highs rise ({', '.join(f'{x:,.0f}' for x in highs)}): "
                         "not a VCP (Minervini: highs flat or lower)")
    w = d.resample("W-FRI").agg({"open": "first", "high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna()
    last = d.groupby(pd.Grouper(freq="W-FRI")).apply(lambda g: g.index.max()).dropna()
    w.index = pd.DatetimeIndex(last.reindex(w.index).values)
    rsi = pd.Series(talib.RSI(w.close.to_numpy(float), 14), index=w.index)
    sma30 = w.close.rolling(30).mean()
    v = w.iloc[w.index.searchsorted(pd.Timestamp(start)):] if start else w
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, row_heights=[0.62, 0.14, 0.24], vertical_spacing=0.02)
    fig.add_trace(go.Candlestick(x=v.index, open=v.open, high=v.high, low=v.low, close=v.close, name=f"{sym} weekly",
                                 increasing_line_color="#26a69a", decreasing_line_color="#ef5350"), row=1, col=1)
    fig.add_trace(go.Scatter(x=v.index, y=sma30.loc[v.index], name="30-week SMA (~150-day)",
                             line=dict(color="#ff9800", width=1.5)), row=1, col=1)
    pts, prev = [], None
    for k, (hd, ld) in enumerate(legs, 1):
        hd, ld = pd.Timestamp(hd), pd.Timestamp(ld)
        hp, lp = d.high.loc[hd], d.low.loc[ld]
        dep = 1 - lp / hp
        pts.append((ld, lp))
        fig.add_trace(go.Scatter(x=[hd, ld], y=[hp, lp], mode="lines+markers", showlegend=False,
                                 line=dict(color="#ef5350", width=3), marker=dict(size=9)), row=1, col=1)
        fig.add_annotation(x=hd + (ld - hd) / 2, y=(hp + lp) / 2, text=f"<b>C{k}  -{dep:.0%}</b>", showarrow=False,
                           xshift=-34 if k < len(legs) else -75, yshift=0 if k < len(legs) else -40,
                           font=dict(color="#c62828", size=14),
                           bgcolor="rgba(255,255,255,0.85)",
                           row=1, col=1)
        fig.add_annotation(x=hd, y=hp, text=f"{hp:,.0f}<br>{hd:%b %y}", showarrow=True, arrowhead=0,
                           ay=-30, ax=-55 if k == len(legs) else 0,
                           font=dict(size=11), row=1, col=1)
        fig.add_annotation(x=ld, y=lp, text=f"{lp:,.0f}<br>{ld:%b %y}", showarrow=True, arrowhead=0, ay=32,
                           font=dict(size=11, color="#089981"), row=1, col=1)
        prev = dep
    fig.add_trace(go.Scatter(x=[p[0] for p in pts], y=[p[1] for p in pts], mode="lines", name="rising lows",
                             line=dict(color="#089981", width=2, dash="dash")), row=1, col=1)
    pivot = d.high.loc[pd.Timestamp(legs[-1][0])]
    b = w.iloc[-1]
    fig.add_hline(y=pivot, line_dash="dot", line_color="#2962ff", row=1, col=1,
                  annotation_text=f"pivot {pivot:,.1f} (last contraction's high)", annotation_position="top left")
    fig.add_hline(y=b.low, line_dash="dot", line_color="#ef5350", row=1, col=1,
                  annotation_text=f"stop {b.low:,.1f} (breakout candle's low)", annotation_position="bottom left")
    fig.add_annotation(x=w.index[-1], y=b.close, text=f"<b>Breakout week</b><br>close {b.close:,.1f}<br>"
                       f"high {b.high:,.1f}, low {b.low:,.1f}", showarrow=True, arrowhead=2, ax=110, ay=-75,
                       align="left", font=dict(color="#089981", size=13), row=1, col=1)
    for nd, text in notes or []:
        nd = pd.Timestamp(nd)
        fig.add_annotation(x=nd, y=d.high.loc[nd], text=text, showarrow=True, arrowhead=2, ax=-170, ay=-25,
                           font=dict(size=11, color="#6d4c41"), row=1, col=1)
    fig.add_trace(go.Bar(x=v.index, y=v.volume, name="Weekly volume", opacity=0.6,
                         marker_color=["#26a69a" if c >= o else "#ef5350" for o, c in zip(v.open, v.close)]),
                  row=2, col=1)
    fig.add_trace(go.Scatter(x=v.index, y=rsi.loc[v.index], name="Weekly RSI", line=dict(color="#7e57c2", width=1.5)),
                  row=3, col=1)
    fig.add_hrect(y0=40, y1=60, fillcolor="rgba(41,98,255,0.06)", line_width=0, row=3, col=1)
    for y in (40, 60):
        fig.add_hline(y=y, line_color="#9598a1", line_width=1, row=3, col=1)
    for y in (20, 80):
        fig.add_hline(y=y, line_color="#9598a1", line_width=1, line_dash="dot", row=3, col=1)
    fig.update_yaxes(range=[10, 90], row=3, col=1)
    fig.update_yaxes(range=[0, v.volume.quantile(0.98) * 1.3], row=2, col=1)      # one huge week must not flatten the rest
    fig.update_xaxes(range=[v.index[0], v.index[-1] + pd.Timedelta(weeks=14)])      # room on the right for the labels
    depths = " → ".join(f"{1 - d.low.loc[pd.Timestamp(l_)] / d.high.loc[pd.Timestamp(h_)]:.0%}" for h_, l_ in legs)
    fig.update_layout(title=f"{sym}: VCP on the weekly chart: pullbacks {depths}, rising lows, breakout",
                      height=900, template="plotly_white", xaxis_rangeslider_visible=False, hovermode="x unified",
                      legend=dict(orientation="h", y=1.04))
    return fig
