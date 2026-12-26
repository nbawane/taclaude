"""RSI divergence: regular (reversal) and hidden (continuation), bullish and bearish.

Rules follow TradingView's built-in RSI divergence (the "RSI Divergence Indicator" script and the
"Calculate Divergence" option of the RSI indicator):
- Swings are pivots on the RSI line: a value strictly above (below) every other value in the
  `left` bars before and `right` bars after it.
- A pivot is compared with the previous pivot of the same kind. Price is the bar's low for pivot lows
  and its high for pivot highs (`price="close"` uses the close for both).
- Pine checks the range with ta.barssince(plFound[1]), which counts one bar fewer than the gap between
  the pivots. So the pair counts when `range_lower <= gap - 1 <= range_upper` (5 and 60 by default).

Lookahead: a pivot at bar p is only known at bar p + right. The signal is dated there ("confirmed").
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import talib

REGULAR_BULLISH = "Regular bullish"
HIDDEN_BULLISH = "Hidden bullish"
REGULAR_BEARISH = "Regular bearish"
HIDDEN_BEARISH = "Hidden bearish"
TYPES = (REGULAR_BULLISH, HIDDEN_BULLISH, REGULAR_BEARISH, HIDDEN_BEARISH)

MEANING = {
    REGULAR_BULLISH: "Price makes a lower low, RSI a higher low: selling is losing force, a turn up is possible.",
    HIDDEN_BULLISH: "Price makes a higher low, RSI a lower low: a pullback in an uptrend, the uptrend may resume.",
    REGULAR_BEARISH: "Price makes a higher high, RSI a lower high: buying is losing force, a turn down is possible.",
    HIDDEN_BEARISH: "Price makes a lower high, RSI a higher high: a bounce in a downtrend, the downtrend may resume.",
}

DEFAULTS = {"rsi_period": 14, "left": 5, "right": 5, "range_lower": 5, "range_upper": 60, "price": "hl"}

COLUMNS = ["type", "bias", "pivot1", "pivot2", "confirmed", "price1", "price2", "rsi1", "rsi2", "bars_ago"]


def pivots(values, left: int = 5, right: int = 5) -> tuple[np.ndarray, np.ndarray]:
    """Positions of pivot highs and pivot lows. Ties are not pivots; NaN windows are skipped."""
    x = np.asarray(values, dtype=float)
    highs, lows = [], []
    for i in range(left, len(x) - right):
        w = x[i - left:i + right + 1]
        if np.isnan(w).any():
            continue
        others = np.delete(w, left)
        if x[i] > others.max():
            highs.append(i)
        elif x[i] < others.min():
            lows.append(i)
    return np.array(highs, int), np.array(lows, int)


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    return pd.Series(talib.RSI(close.to_numpy(float), timeperiod=period), index=close.index)


def detect(bars: pd.DataFrame, rsi_period: int = 14, left: int = 5, right: int = 5,
           range_lower: int = 5, range_upper: int = 60, price: str = "hl",
           rsi_values: pd.Series | None = None) -> pd.DataFrame:
    """Every divergence in `bars` (date index; columns close, and high and low when price="hl").

    Returns one row per divergence, oldest first, with the columns in COLUMNS. `bars_ago` counts
    bars from the confirmation bar to the last bar."""
    if bars is None or len(bars) < rsi_period + left + right + 2:
        return pd.DataFrame(columns=COLUMNS)
    bars = bars.sort_index()
    r = (rsi_values.reindex(bars.index) if rsi_values is not None else rsi(bars["close"], rsi_period)).to_numpy(float)
    close = bars["close"].to_numpy(float)
    low = bars["low"].to_numpy(float) if price == "hl" else close
    high = bars["high"].to_numpy(float) if price == "hl" else close
    dates = bars.index
    last = len(bars) - 1
    highs, lows = pivots(r, left, right)

    rows = []

    def add(kind, p1, p2, px):
        rows.append({"type": kind, "bias": "Bullish" if "bullish" in kind else "Bearish",
                     "pivot1": dates[p1], "pivot2": dates[p2], "confirmed": dates[p2 + right],
                     "price1": px[p1], "price2": px[p2], "rsi1": r[p1], "rsi2": r[p2],
                     "bars_ago": last - (p2 + right)})

    def in_range(p1, p2):
        return range_lower <= (p2 - p1 - 1) <= range_upper

    for p1, p2 in zip(lows, lows[1:]):
        if not in_range(p1, p2):
            continue
        if low[p2] < low[p1] and r[p2] > r[p1]:
            add(REGULAR_BULLISH, p1, p2, low)
        elif low[p2] > low[p1] and r[p2] < r[p1]:
            add(HIDDEN_BULLISH, p1, p2, low)

    for p1, p2 in zip(highs, highs[1:]):
        if not in_range(p1, p2):
            continue
        if high[p2] > high[p1] and r[p2] < r[p1]:
            add(REGULAR_BEARISH, p1, p2, high)
        elif high[p2] < high[p1] and r[p2] > r[p1]:
            add(HIDDEN_BEARISH, p1, p2, high)

    if not rows:
        return pd.DataFrame(columns=COLUMNS)
    return pd.DataFrame(rows, columns=COLUMNS).sort_values(["confirmed", "type"]).reset_index(drop=True)


def scan(instruments: dict[str, pd.DataFrame], recent: int = 10, **params) -> pd.DataFrame:
    """Divergences confirmed within the last `recent` bars of each instrument, newest first.
    Adds `name`, `rsi_now` (latest RSI) and `last_bar` (date of the instrument's last bar)."""
    p = {**DEFAULTS, **params}
    frames = []
    for name, bars in instruments.items():
        if bars is None or bars.empty:
            continue
        bars = bars.sort_index()
        r = rsi(bars["close"], p["rsi_period"])
        found = detect(bars, rsi_values=r, **p)
        found = found[found["bars_ago"] <= recent]
        if found.empty:
            continue
        found = found.assign(name=name, rsi_now=r.iloc[-1], last_bar=bars.index[-1])
        frames.append(found)
    cols = ["name", *COLUMNS, "rsi_now", "last_bar"]
    if not frames:
        return pd.DataFrame(columns=cols)
    return pd.concat(frames, ignore_index=True)[cols].sort_values(["bars_ago", "name"]).reset_index(drop=True)
