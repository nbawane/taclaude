"""Advanced GFS (daily RSI takes support at 60) and an exit comparison for GFS entries, with no reward-to-risk filter.

Advanced entry (as defined with the user, 2026-12-13; sources in docs/research/gfs_related_videos.md):
- monthly and weekly RSI (last completed candles) above 60
- daily RSI was at or above 63, then dips: the pullback's lowest daily RSI is between 57 and 63 and it never closes
  below 57
- signal: the first green candle with daily RSI higher than the day before, during that pullback
Value entry (basic GFS, the lesson video): daily pullback to about 40 that holds, then the same kind of candle
(gfs_video.setups(...).signal, without the 1:3 filter).

Both: buy stop above the signal candle's high, live for 2 days, cancelled if the signal candle's low breaks first;
first stop below the signal candle's low. Each signal is traded on its own, so the exits can be compared on exactly
the same entries.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .costs import buy_cost_rate, load_costs, sell_cost_rate
from .gfs_video import setups

ADV = {"top": 63.0, "low": 57.0, "htf": 60.0}
EXITS = {
    "trail_3": "stop under the lowest low of the last 3 candles (video)",
    "trail_5": "stop under the lowest low of the last 5 candles (video)",
    "rsi_55": "daily RSI closes below 55",
    "rsi_40": "daily RSI closes below 40",
    "weekly_60": "weekly RSI (last completed) below 60",
    "target_2R": "fixed target at 2x the risk",
}


def advanced_signals(rsi: np.ndarray, o: np.ndarray, c: np.ndarray, htf_ok: np.ndarray,
                     top: float = ADV["top"], low: float = ADV["low"]) -> np.ndarray:
    """True on the first green candle with RSI turning up in a pullback from `top` whose lowest RSI is in
    [low, top) and that never closed below `low`. One signal per pullback."""
    n = len(rsi)
    sig = np.zeros(n, bool)
    start, lowest, used = None, np.inf, False
    for t in range(1, n):
        r = rsi[t]
        if np.isnan(r):
            continue
        # the turn: a green candle with RSI up after the pullback held [low, top); it may itself close above top
        if start is not None and not used and low <= lowest < top and htf_ok[t] and c[t] > o[t] and r > rsi[t - 1]:
            sig[t], used = True, True
        if r >= top:
            start, lowest, used = t, np.inf, False
            continue
        if start is None:
            continue
        lowest = min(lowest, r)
        if lowest < low:
            start = None                       # broke below 57: not a hold of 60
    return sig


def _fill(i: int, o, h, l, valid: int = 2):
    """(fill day, price) for a buy stop above candle i's high, or (None, reason)."""
    trigger, floor = h[i], l[i]
    for k in range(i + 1, min(i + 1 + valid, len(o))):
        if o[k] >= trigger:
            return k, o[k]
        if l[k] <= floor:
            return None, "cancelled: low broke first"
        if h[k] >= trigger:
            return k, trigger
    return None, "not filled"


def _exit(kind: str, e: int, px: float, sl: float, o, h, l, c, rsi, week):
    """(exit day, price, reason) or None if still open at the end of the data."""
    risk = px - sl
    stop, sell_next = sl, None
    n = len(o)
    for k in range(e + 1, n):
        if sell_next:
            return k, o[k], sell_next
        if kind.startswith("trail_"):
            m = int(kind.split("_")[1])
            stop = max(stop, l[max(e, k - m):k].min())       # lows of the last m completed candles
        if o[k] <= stop:
            return k, o[k], "stop (gap)" if stop == sl else "trailing stop (gap)"
        if l[k] <= stop:
            return k, stop, "stop" if stop == sl else "trailing stop"
        if kind == "target_2R" and h[k] >= px + 2 * risk:
            return k, max(o[k], px + 2 * risk), "target 2R"
        if kind == "rsi_55" and rsi[k] < 55:
            sell_next = "daily RSI below 55"
        elif kind == "rsi_40" and rsi[k] < 40:
            sell_next = "daily RSI below 40"
        elif kind == "weekly_60" and not np.isnan(week[k]) and week[k] < 60:
            sell_next = "weekly RSI below 60"
    return None


def trades(daily: pd.DataFrame, symbol: str = "", costs: dict | None = None) -> pd.DataFrame:
    """Every value (40) and advanced (60) signal, traded with every exit. One row per signal and exit."""
    d = daily.dropna(subset=["open", "high", "low", "close"])
    s = setups(d)
    o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    htf_ok = (s.rsi_month > ADV["htf"]) & (s.rsi_week > ADV["htf"])
    entries = {"value_40": s.signal, "advanced_60": advanced_signals(s.rsi_day, o, c, htf_ok)}
    cst = costs or load_costs()
    buy_r, sell_r, slip = buy_cost_rate(cst), sell_cost_rate(cst), cst["slippage_per_side"]
    dates, rows = d.index, []
    for name, sig in entries.items():
        for i in np.flatnonzero(sig):
            e, px = _fill(i, o, h, l)
            base = {"symbol": symbol, "entry_type": name, "signal_date": dates[i], "rsi_day": round(s.rsi_day[i], 1),
                    "rsi_week": round(s.rsi_week[i], 1), "rsi_month": round(s.rsi_month[i], 1)}
            if e is None:
                rows.append({**base, "exit_kind": "", "status": px})
                continue
            sl = l[i]
            if px - sl <= 0:
                continue
            for kind in EXITS:
                out = _exit(kind, e, px, sl, o, h, l, c, s.rsi_day, s.rsi_week)
                if out is None:
                    rows.append({**base, "exit_kind": kind, "status": "open at the end of the data"})
                    continue
                x, xp, why = out
                paid, got = px * (1 + slip) * (1 + buy_r), xp * (1 - slip) * (1 - sell_r)
                rows.append({**base, "exit_kind": kind, "status": "closed", "entry_date": dates[e],
                             "entry": round(px, 2), "stop": round(sl, 2), "exit_date": dates[x],
                             "exit": round(xp, 2), "reason": why, "R": (xp - px) / (px - sl),
                             "return": got / paid - 1, "days": int(x - e)})
    return pd.DataFrame(rows)


def summary(t: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    x = t[t["status"] == "closed"]
    g = x.groupby(by, observed=True)

    def pf(r):
        win, loss = r[r > 0].sum(), -r[r < 0].sum()
        return win / loss if loss else np.nan
    out = pd.DataFrame({"trades": g.size(), "win_rate": g["return"].apply(lambda r: (r > 0).mean()),
                        "avg_R": g["R"].mean(), "median_R": g["R"].median(), "avg_return": g["return"].mean(),
                        "median_return": g["return"].median(), "profit_factor": g["return"].apply(pf),
                        "avg_days": g["days"].mean(), "best_R": g["R"].max()})
    return out
