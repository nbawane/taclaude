"""Cup with handle (William O'Neil, "How to Make Money in Stocks"): the pattern rules, shared by
scripts/cup_scan.py, scripts/trend_study.py and the Education page. Rules: see scripts/cup_scan.py's docstring and
docs/strategies/cup_with_handle.md."""
from __future__ import annotations

import duckdb
import numpy as np
import pandas as pd

from ..data.store import DEFAULT_DB

K, MIN_W, MAX_W, PRIOR_DAYS = 10, 35, 325, 130
STAGE_ORDER = {"breakout": 0, "handle": 1, "cup ready": 2, "cup forming": 3}


def load(symbols: list[str] | None) -> dict[str, pd.DataFrame]:
    q = "SELECT symbol, date, open, high, low, close, adj_close, volume FROM yfinance_prices_daily"
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as c:
        px = c.execute(q + (f" WHERE symbol IN ({','.join('?' * len(symbols))})" if symbols else "")
                       + " ORDER BY symbol, date", symbols or []).df()
    px["date"] = pd.to_datetime(px["date"])
    out = {}
    for s, d in px.groupby("symbol"):
        d = d.dropna(subset=["open", "high", "low", "close"]).set_index("date")
        f = (d.adj_close / d.close).fillna(1.0)
        out[s] = pd.DataFrame({"open": d.open * f, "high": d.high * f, "low": d.low * f, "close": d.adj_close,
                               "volume": d.volume})
    return out


def pivot_highs(h: np.ndarray) -> np.ndarray:
    """Swing highs: higher than the K candles on each side."""
    s = pd.Series(h)
    left = s.shift(1).rolling(K).max()
    right = s[::-1].shift(1).rolling(K).max()[::-1]
    return np.flatnonzero((s > left) & (s > right))


def stage(h, l, c, v, piv, t: int, max_depth: float, prior: float, handle_max: int = 30, handle_frac: float = 0.5,
          pull_max: float = 0.15, floor_frac: float = 0.5, drift: bool = False) -> dict | None:
    """The best cup ending at day t (using candles up to t only), or None. Research options (defaults = the rules):
    handle_max days; handle dip <= handle_frac of the cup depth and <= pull_max; handle low >= cup low + floor_frac x
    cup height (0.5 = upper half); drift = the handle's last 5 days' high must be below the right lip (drifting down)."""
    best = None
    vol50 = np.nanmean(v[max(0, t - 50):t + 1]) if t >= 1 else np.nan
    for a in piv[::-1]:
        if a + K > t or t - a > MAX_W + 30:                 # lip must be confirmed; not too old
            if t - a > MAX_W + 30:
                break
            continue
        if a < PRIOR_DAYS or h[a] / l[a - PRIOR_DAYS:a].min() - 1 < prior:
            continue
        b = a + 1 + int(np.argmin(l[a + 1:t + 1]))
        if b >= t:
            continue
        depth = 1 - l[b] / h[a]
        if not 0.12 <= depth <= max_depth:
            continue
        r = b + 1 + int(np.argmax(h[b + 1:t + 1]))
        inside = h[a + 1:r]
        if len(inside) and inside.max() > h[a] * 1.02 or h[r] > h[a] * 1.05:
            continue
        width = r - a
        third = l[b] + (h[a] - l[b]) / 3
        if h[r] >= h[a] * 0.90 and width >= MIN_W:            # right lip in
            if width > MAX_W or not 0.25 <= (b - a) / width <= 0.75 or (c[a:r + 1] <= third).mean() < 0.15:
                continue
            handle = l[r + 1:t + 1]
            days = t - r
            mid = l[b] + (h[a] - l[b]) / 2
            low_h = handle.min() if days else h[r]
            pull = 1 - low_h / h[r]
            floor = l[b] + (h[a] - l[b]) * floor_frac
            if days and (pull > pull_max or pull > depth * handle_frac or low_h < floor):
                continue                                       # handle too deep: the pattern failed
            if days > handle_max:
                continue
            if drift and days >= 5 and h[t - 4:t + 1].max() >= h[r]:
                continue                                       # the handle is not drifting down
            st = "handle" if days >= 5 else "cup ready"
            dry = bool(days >= 5 and np.nanmean(v[r + 1:t + 1]) < vol50)
            cand = {"stage": st, "left_lip": a, "cup_low": b, "right_lip": r, "pivot": h[r], "handle_low": low_h,
                    "depth": depth, "width": width, "handle_days": days, "handle_pull": pull, "dry_volume": dry}
        elif h[a] * 0.80 <= c[t] < h[a] * 0.90 and r == t and t - a >= MIN_W:
            if not 0.25 <= (b - a) / (t - a) <= 0.85 or (c[a:t + 1] <= third).mean() < 0.15:
                continue
            cand = {"stage": "cup forming", "left_lip": a, "cup_low": b, "right_lip": None, "pivot": h[a],
                    "handle_low": np.nan, "depth": depth, "width": t - a, "handle_days": 0, "handle_pull": np.nan,
                    "dry_volume": False}
        else:
            continue
        if best is None or STAGE_ORDER[cand["stage"]] < STAGE_ORDER[best["stage"]]:
            best = cand
    return best


def figure(sym: str, day: str, d: pd.DataFrame, zoom: bool = True, hilip: bool = False):
    """(plotly figure, info dict) for one cup breakout: lips, cup low, handle, pivot, entry above the breakout candle, stop at
    its low, exit at the next open after a close below the 150-day SMA, and volume below. Opens zoomed on the cup
    (left lip - 20 days to breakout + 40 days); zoom out (double-click) to see the whole trade.
    hilip=True: our cup mix (cup_hilip in scripts/trend_study.py): pivot = the higher of the two lips, handle optional,
    breakout = the first close above it (the day before closed at or below it)."""
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    o, h, l, c, v = (d[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
    t = int(d.index.searchsorted(pd.Timestamp(day)))
    s = stage(h, l, c, v, pivot_highs(h), t - 1, 0.35, 0.30)
    if hilip and s:
        s = dict(s, pivot=max(h[s["left_lip"]], s["pivot"]))
        if not c[t] > s["pivot"] >= c[t - 1]:
            raise ValueError(f"{sym} {day}: not a first close above the higher lip")
    elif not (s and s["stage"] == "handle" and c[t] > s["pivot"]):
        raise ValueError(f"{sym} {day}: not a cup breakout day")
    sma = d["close"].rolling(150).mean().to_numpy()
    k = t + 1 + int(np.argmax(h[t + 1:t + 3] > h[t])) if (h[t + 1:t + 3] > h[t]).any() else None
    entry, stop, x = max(h[t], o[k]) if k else None, l[t], None
    if k:
        for j in range(k, len(c) - 1):
            if l[j] <= stop or c[j] < sma[j]:
                x = j + 1 if c[j] < sma[j] else j
                break
    xp = (stop if l[x - 1] <= stop and c[x - 1] >= sma[x - 1] else o[x]) if x else c[-1]
    lo_i, hi_i = max(0, s["left_lip"] - 60), min(len(c), (x or len(c) - 1) + 30)
    ix = d.index[lo_i:hi_i]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.75, 0.25], vertical_spacing=0.03)
    fig.add_trace(go.Candlestick(x=ix, open=o[lo_i:hi_i], high=h[lo_i:hi_i], low=l[lo_i:hi_i], close=c[lo_i:hi_i],
                                 name=sym), row=1, col=1)
    fig.add_trace(go.Scatter(x=ix, y=sma[lo_i:hi_i], name="150-day SMA", line=dict(color="#ff9800", width=1.5)),
                  row=1, col=1)
    vol50 = d["volume"].rolling(50).mean().to_numpy()
    colors = ["#26a69a" if c[i] >= o[i] else "#ef5350" for i in range(lo_i, hi_i)]
    fig.add_trace(go.Bar(x=ix, y=v[lo_i:hi_i], name="Volume", marker_color=colors, opacity=0.6), row=2, col=1)
    fig.add_trace(go.Scatter(x=ix, y=vol50[lo_i:hi_i], name="50-day avg volume", line=dict(color="#2962ff", width=1)),
                  row=2, col=1)
    fig.add_annotation(x=d.index[t], y=v[t], text=f"{v[t] / vol50[t - 1]:.1f}x avg", showarrow=True, arrowhead=2,
                       ay=-30, row=2, col=1)
    marks = [(s["left_lip"], h, "Left lip"), (s["cup_low"], l, "Cup low"), (s["right_lip"], h, "Right lip"),
             (t, h, "Breakout")]
    marks = [m for m in marks if m[0] is not None]
    for i, arr, text in marks:
        fig.add_annotation(x=d.index[i], y=arr[i], text=f"{text}<br>{arr[i]:.0f}", showarrow=True, arrowhead=2,
                           ay=-40 if arr is h else 40, row=1, col=1)
    fig.add_hline(y=s["pivot"], line_dash="dot", line_color="#2962ff", annotation_text=f"pivot {s['pivot']:.1f}",
                  row=1, col=1)
    fig.add_hline(y=stop, line_dash="dot", line_color="#ef5350", annotation_text=f"stop (breakout candle low) {stop:.1f}",
                  row=1, col=1)
    if k:
        fig.add_annotation(x=d.index[k], y=entry, text=f"Buy {entry:.1f}", showarrow=True, arrowhead=2, ay=50,
                           font=dict(color="#089981"), row=1, col=1)
    if x:
        fig.add_annotation(x=d.index[x], y=xp, text=f"Exit {xp:.1f}<br>{(xp / entry - 1) * 100:+.0f}%",
                           showarrow=True, arrowhead=2, ay=-50, font=dict(color="#ef5350"), row=1, col=1)
    has_handle = s["right_lip"] is not None and s["handle_days"] > 0
    hv = v[s["right_lip"] + 1:t].mean() / vol50[s["right_lip"]] if has_handle else np.nan
    if has_handle:
        fig.add_annotation(x=d.index[(s["right_lip"] + t) // 2], y=vol50[t - 1], text=f"handle {hv:.1f}x avg",
                           showarrow=False, yshift=25, row=2, col=1)
    fig.update_layout(title=f"{sym}: {'cup (higher lip)' if hilip else 'cup with handle'}, breakout {d.index[t]:%d %b %Y} (depth {s['depth']:.0%}, "
                            f"{s['width'] // 5} weeks)", xaxis_rangeslider_visible=False, height=800,
                      template="plotly_white", hovermode="x unified")
    f0, f1 = max(0, s["left_lip"] - 20), min(len(c) - 1, t + 40)     # open zoomed on the cup (zoom out for the trade)
    if not zoom:
        f0, f1 = lo_i, hi_i - 1
    pad = (h[f0:f1 + 1].max() - l[f0:f1 + 1].min()) * 0.08
    fig.update_xaxes(range=[d.index[f0], d.index[f1]])
    fig.update_yaxes(range=[l[f0:f1 + 1].min() - pad, h[f0:f1 + 1].max() + pad], row=1, col=1)
    fig.update_yaxes(range=[0, np.nanmax(v[f0:f1 + 1]) * 1.15], row=2, col=1)
    info = {"symbol": sym, "left_lip": (d.index[s["left_lip"]].date(), round(h[s["left_lip"]], 2)),
            "cup_low": (d.index[s["cup_low"]].date(), round(l[s["cup_low"]], 2)), "depth": s["depth"],
            "weeks": s["width"] // 5, "pivot": round(s["pivot"], 2),
            "right_lip": (d.index[s["right_lip"]].date(), round(h[s["right_lip"]], 2)) if s["right_lip"] is not None
            else None,
            "handle_days": s["handle_days"], "handle_low": round(s["handle_low"], 2),
            "breakout": (d.index[t].date(), round(c[t], 2)), "breakout_vol_x": round(v[t] / vol50[t - 1], 2),
            "handle_vol_x": round(hv, 2), "entry": (d.index[k].date(), round(entry, 2)) if k else None,
            "stop": round(stop, 2), "risk_pct": round((1 - stop / entry) * 100, 1) if k else None,
            "exit": (d.index[x].date(), round(xp, 2)) if x else None,
            "result_pct": round((xp / entry - 1) * 100, 1) if k else None}
    return fig, info


def diagnose(sym: str, d: pd.DataFrame, left_lip: str, day: str | None = None, prior: float = 0.30):
    """Check a possible cup rule by rule, from a chosen left lip to `day` (default the last day): returns
    (plotly figure, list of (rule, passed, detail), parts dict). Used to explain why a pattern is or is not a cup."""
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    o, h, l, c, v = (d[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
    a = int(d.index.searchsorted(pd.Timestamp(left_lip)))
    a = max(0, a - 3) + int(np.argmax(h[max(0, a - 3):a + 4]))           # the high near the given date
    end = len(c) - 1 if day is None else int(d.index.searchsorted(pd.Timestamp(day)))
    b = a + 1 + int(np.argmin(l[a + 1:end + 1]))
    past = next((j for j in range(b + 1, end + 1) if c[j] > h[a]), end)   # first close above the left lip
    sw = [j for j in pivot_highs(h[:end + 1]) if b < j < past and h[j] >= h[a] * 0.85]
    r = max(sw, key=lambda j: h[j]) if sw else b + 1 + int(np.argmax(h[b + 1:past + 1]))   # right lip: highest swing high
    brk = next((j for j in range(r + 1, end + 1) if c[j] > h[r]), None)  # first close above the right lip
    hend = (brk - 1) if brk else end
    hl = r + 1 + int(np.argmin(l[r + 1:hend + 1])) if hend > r else r
    depth, mid = 1 - l[b] / h[a], l[b] + (h[a] - l[b]) / 2
    rise = h[a] / l[max(0, a - PRIOR_DAYS):a].min() - 1
    third = l[b] + (h[a] - l[b]) / 3
    pull, hdays = 1 - l[hl] / h[r], hend - r
    checks = [(f"Prior rise >= {prior:.0%}", rise >= prior, f"+{rise:.0%}"),
              ("Cup depth 12-35%", 0.12 <= depth <= 0.35, f"{depth:.0%}"),
              ("Cup width 7-65 weeks", MIN_W <= r - a <= MAX_W, f"{(r - a) / 5:.0f} weeks"),
              ("Rounded: low in the middle half", 0.25 <= (b - a) / max(r - a, 1) <= 0.75,
               f"low at {(b - a) / max(r - a, 1):.0%} of the width"),
              ("Rounded: >= 15% of days in the bottom third", (c[a:r + 1] <= third).mean() >= 0.15,
               f"{(c[a:r + 1] <= third).mean():.0%}"),
              ("Right lip within 10% of the left lip", h[r] >= h[a] * 0.9, f"{h[r] / h[a]:.0%} of the left lip"),
              ("Handle 5-30 days", 5 <= hdays <= 30, f"{hdays} days"),
              ("Handle dip <= 15% and <= half the cup depth", pull <= 0.15 and pull <= depth / 2, f"{pull:.1%}"),
              ("Handle in the upper half of the cup", l[hl] >= mid, f"low {l[hl]:.1f} vs midpoint {mid:.1f}")]
    parts = {"Left lip": (a, h[a]), "Cup low": (b, l[b]), "Right lip": (r, h[r]), "Handle low": (hl, l[hl])}
    if brk:
        parts["Breakout"] = (brk, c[brk])
    lo_i, hi_i = max(0, a - 40), min(len(c), end + 30)
    ix = d.index[lo_i:hi_i]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[0.75, 0.25], vertical_spacing=0.03)
    fig.add_trace(go.Candlestick(x=ix, open=o[lo_i:hi_i], high=h[lo_i:hi_i], low=l[lo_i:hi_i], close=c[lo_i:hi_i],
                                 name=sym), row=1, col=1)
    fig.add_trace(go.Bar(x=ix, y=v[lo_i:hi_i], name="Volume", opacity=0.6,
                         marker_color=["#26a69a" if c[i] >= o[i] else "#ef5350" for i in range(lo_i, hi_i)]), row=2, col=1)
    for name, (i, y) in parts.items():
        fig.add_annotation(x=d.index[i], y=y, text=f"{name}<br>{d.index[i]:%d %b %y} {y:.0f}", showarrow=True,
                           arrowhead=2, ay=40 if "low" in name.lower() else -40, row=1, col=1)
    fig.add_hline(y=h[r], line_dash="dot", line_color="#2962ff", annotation_text=f"right lip {h[r]:.1f}", row=1, col=1)
    fig.add_hline(y=mid, line_dash="dash", line_color="#9598a1", annotation_text=f"cup midpoint {mid:.1f}",
                  annotation_position="bottom right", row=1, col=1)
    fails = [f"✗ {n} ({x})" for n, ok, x in checks if not ok]
    fig.add_annotation(xref="paper", yref="paper", x=0.01, y=0.99, xanchor="left", yanchor="top", showarrow=False,
                       align="left", bgcolor="rgba(255,255,255,0.85)", text="<br>".join(fails) or "all rules pass")
    fig.update_layout(title=f"{sym}: cup check from the {d.index[a]:%d %b %Y} left lip", height=760,
                      template="plotly_white", xaxis_rangeslider_visible=False, hovermode="x unified")
    return fig, checks, {k: (d.index[i].date(), round(y, 2)) for k, (i, y) in parts.items()}
