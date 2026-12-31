"""Other authors' published strategies, each with its own rules only (docs/research/author_strategies.md).
Every signal = (signal day t, buy-stop price, first stop, target or NaN): the buy-stop is live from day t+1.

darvas(h, l)            Nicolas Darvas (How I Made $2,000,000 in the Stock Market). Box top: a 52-week high not exceeded
                        on the next 3 days; box bottom: the lowest low after the top, not broken on the next 3 days
                        (and the top not exceeded meanwhile, else the box restarts). Buy-stop just above the box top
                        (live until a break above it or below the bottom), stop just below the bottom. Exit: the stop
                        is raised to the bottom of every newer completed box (box_bottoms), never lowered.
turtle(h, l, c, days)   Curtis Faith, The Original Turtle Trading Rules. Buy-stop at the 20-day (System 1) or 55-day
                        (System 2) high; stop 2N below (N = 20-day average true range, Wilder); exit at the 10-day
                        (System 1) or 20-day (System 2) low. System 1 skips a breakout when the previous System 1
                        breakout (taken or not) would have been a winner. Pyramiding (adds every N/2) is not modelled.
weinstein(d)            Stan Weinstein (Secrets for Profiting in Bull and Bear Markets), weekly: a week closing above
                        the highest high of the previous 26 weeks (the base), above a 30-week SMA that is not falling,
                        on volume >= 2x the average of the previous 4 weeks. Buy-stop at that week's close from the
                        next day; exit on a weekly close below the 30-week SMA (w30_below). The 26-week base, the
                        4-week volume average and the first stop (the lowest low of the previous 8 weeks) are our
                        reading, not confirmed from the book.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def _boxes(h: np.ndarray, l: np.ndarray, need_52w: bool = True) -> list[tuple]:
    """Completed Darvas boxes: [(day completed, top, bottom)]."""
    n = len(h)
    hi252 = pd.Series(h).shift(1).rolling(252, min_periods=200).max().to_numpy()
    out, i = [], 0
    top_i = None
    while i < n:
        if top_i is None:
            if not need_52w or (hi252[i] == hi252[i] and h[i] > hi252[i]):
                top_i = i
            i += 1
            continue
        # top must hold 3 days
        if i <= top_i + 3:
            if h[i] > h[top_i]:
                top_i = i if (not need_52w or h[i] > hi252[i]) else None
            i += 1
            continue
        # bottom: the lowest low since the top, unbroken for 3 days, top not exceeded
        bot_i = top_i + 1 + int(np.argmin(l[top_i + 1:i + 1]))
        if h[i] > h[top_i]:
            top_i = i if (not need_52w or h[i] > hi252[i]) else None
            i += 1
            continue
        if i - bot_i >= 3:
            out.append((i, h[top_i], l[bot_i]))
            top_i = None
        i += 1
    return out


def darvas(h: np.ndarray, l: np.ndarray) -> tuple[list, np.ndarray]:
    """(signals, box_bottoms): box_bottoms[j] = the bottom of the latest completed box on day j (for the trailing
    stop)."""
    n = len(h)
    boxes = _boxes(h, l)
    trail = _boxes(h, l, need_52w=False)
    box_bottoms = np.full(n, np.nan)
    for k, (j, _, bot) in enumerate(trail):
        end = trail[k + 1][0] if k + 1 < len(trail) else n
        box_bottoms[j:end] = bot
    sig = []
    for j, top, bot in boxes:
        for t in range(j + 1, n):
            if l[t] < bot:                     # broke down first: the box is dead
                break
            if h[t] > top:                     # the buy-stop fills on day t: the order was live since day j
                sig.append((t - 1, top * 1.001, bot * 0.999, np.nan))
                break
    return sig, box_bottoms


def atr_wilder(h: np.ndarray, l: np.ndarray, c: np.ndarray, n: int = 20) -> np.ndarray:
    tr = np.maximum(h - l, np.maximum(np.abs(h - np.r_[np.nan, c[:-1]]), np.abs(l - np.r_[np.nan, c[:-1]])))
    return pd.Series(tr).ewm(alpha=1 / n, adjust=False).mean().to_numpy()


def turtle(h: np.ndarray, l: np.ndarray, c: np.ndarray, days: int) -> list:
    """System 1 (days=20, exit 10-day low, skip after a winner) or System 2 (days=55, exit 20-day low)."""
    n = len(h)
    hi = pd.Series(h).shift(1).rolling(days).max().to_numpy()
    out_days = 10 if days == 20 else 20
    lo = pd.Series(l).shift(1).rolling(out_days).min().to_numpy()
    N = atr_wilder(h, l, c)
    sig, busy_until, last_won = [], -1, False
    for t in range(days + 1, n):
        if not h[t] > hi[t] or t <= busy_until:
            continue
        entry, stop = hi[t], hi[t] - 2 * N[t - 1]
        # outcome of this breakout (taken or not), for the System 1 filter
        out_px, j = None, t
        while j + 1 < n:
            j += 1
            if l[j] <= stop:
                out_px = min(stop, h[j]); break
            if l[j] <= lo[j]:
                out_px = min(lo[j], h[j]); break
        won = out_px is not None and out_px > entry
        busy_until = j
        if days == 55 or not last_won:
            sig.append((t - 1, entry, stop, np.nan))
        last_won = won
    return sig


def weinstein(d: pd.DataFrame) -> tuple[list, np.ndarray]:
    """(signals on daily index, w30_below): w30_below[j] True on the last day of a week that closed below its
    30-week SMA."""
    w = d.resample("W-FRI").agg({"high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna()
    last_day = d.index.to_series().resample("W-FRI").max().reindex(w.index)
    sma30 = w.close.rolling(30).mean()
    base_hi = w.high.shift(1).rolling(26).max()
    vol4 = w.volume.shift(1).rolling(4).mean()
    low8 = w.low.shift(1).rolling(8).min()
    ok = (w.close > base_hi) & (w.close > sma30) & (sma30 >= sma30.shift(1)) & (w.volume >= 2 * vol4)
    first = ok & ~ok.shift(1, fill_value=False)
    pos = pd.Series(np.arange(len(d)), index=d.index)
    sig = [(int(pos[last_day[wk]]), float(w.close[wk]), float(low8[wk]), np.nan)
           for wk in w.index[first.to_numpy()] if last_day[wk] in pos.index and low8[wk] < w.close[wk]]
    below = np.zeros(len(d), bool)
    for wk in w.index[(w.close < sma30).to_numpy()]:
        below[pos[last_day[wk]]] = True
    return sig, below
