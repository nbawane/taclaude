"""Candlestick patterns, bullish and bearish: a curated set from TA-Lib plus Vishal Malkan's pro gap and bull sash
(docs/research/malkan_pro_gaps.md).

Patterns look only at candle shapes, not at trend or support, so they are hints, not signals. Each pattern is known
at the close of its last candle; the row's `time` is that candle.

    patterns(bars)  -> every pattern found, one row per (candle, pattern)
    strongest(bars) -> one row per candle: the highest-ranked pattern on it
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import talib

# TA-Lib function, direction it is read as (+1 bullish, -1 bearish, 0 neutral, None = use the sign TA-Lib returns),
# rank (higher = stronger, used to keep one label per candle), and names for each direction.
# name: (function, fixed direction or None, rank, bullish name, bearish name, short bullish label, short bearish label)
TALIB = {
    "kicker": ("CDLKICKING", None, 5, "Bullish kicker", "Bearish kicker", "Kicker", "Kicker"),
    "engulfing": ("CDLENGULFING", None, 4, "Bullish engulfing", "Bearish engulfing", "Engulf", "Engulf"),
    "morning_star": ("CDLMORNINGSTAR", 1, 4, "Morning star", None, "M.star", None),
    "evening_star": ("CDLEVENINGSTAR", -1, 4, None, "Evening star", None, "E.star"),
    "three_soldiers": ("CDL3WHITESOLDIERS", 1, 4, "Three white soldiers", None, "3 soldiers", None),
    "three_crows": ("CDL3BLACKCROWS", -1, 4, None, "Three black crows", None, "3 crows"),
    "piercing": ("CDLPIERCING", 1, 3, "Piercing line", None, "Piercing", None),
    "dark_cloud": ("CDLDARKCLOUDCOVER", -1, 3, None, "Dark cloud cover", None, "Dark cloud"),
    "hammer": ("CDLHAMMER", 1, 2, "Hammer", None, "Hammer", None),
    "inverted_hammer": ("CDLINVERTEDHAMMER", 1, 2, "Inverted hammer", None, "Inv hammer", None),
    "shooting_star": ("CDLSHOOTINGSTAR", -1, 2, None, "Shooting star", None, "Shoot star"),
    "hanging_man": ("CDLHANGINGMAN", -1, 2, None, "Hanging man", None, "Hang man"),
    "separating": ("CDLSEPARATINGLINES", None, 2, "Bullish separating line", "Bearish separating line", "Sep line",
                   "Sep line"),
    "marubozu": ("CDLMARUBOZU", None, 2, "Bullish marubozu", "Bearish marubozu", "Marubozu", "Marubozu"),
    "harami": ("CDLHARAMI", None, 1, "Bullish harami", "Bearish harami", "Harami", "Harami"),
    "dragonfly": ("CDLDRAGONFLYDOJI", 1, 1, "Dragonfly doji", None, "Dragonfly", None),
    "gravestone": ("CDLGRAVESTONEDOJI", -1, 1, None, "Gravestone doji", None, "Gravestone"),
    "doji": ("CDLDOJI", 0, 0, "Doji", "Doji", "Doji", "Doji"),
}
PRO_GAP_RANK, SASH_RANK = 3, 3.5
# Stocks open a little away from the last close on most days; these keep only real gaps (tuned on ICICIBANK, SBIN,
# TITAN and Nifty Bank: a pro gap each way on about 6% of days, a bull sash on about 5%).
MIN_BODY = 0.4            # the previous candle is a real red (green) candle: body at least 40% of its range
GAP_PCT = 0.002           # pro gap: open beyond the previous close by at least 0.2% of the price ...
GAP_RANGE = 0.25          # ... and at least a quarter of the previous candle's range
SASH_GAP = 0.0002         # bull sash: any open above the close (0.02%: below that it is rounding)
SASH_NEAR_LOW = 0.25      # bull sash: the red candle closed in the lowest quarter of its range
COLUMNS = ["time", "pattern", "name", "label", "direction", "rank"]


def _custom(o: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray) -> list[tuple]:
    """Malkan's gaps against the previous candle (body to body). Pro gap up: the previous candle is a real red candle
    and today opens clearly above its close (GAP_PCT and GAP_RANGE). Bull sash: the red candle closed near its low,
    today opens a little above its close (no higher than its open) and closes green. Pro gap down: the mirror of the
    pro gap up after a green candle. One per candle; a pro gap wins over a sash."""
    out = []
    for i in range(1, len(o)):
        po, pc, ph, pl = o[i - 1], c[i - 1], h[i - 1], l[i - 1]
        rng = ph - pl
        if rng <= 0 or abs(pc - po) < MIN_BODY * rng:
            continue
        need = max(pc * GAP_PCT, GAP_RANGE * rng)
        if pc < po and o[i] - pc >= need:
            out.append((i, "pro_gap_up", "Pro gap up", "Pro gap", 1, PRO_GAP_RANK))
        elif pc < po and o[i] > pc * (1 + SASH_GAP) and o[i] <= po and c[i] > o[i] and pc - pl <= SASH_NEAR_LOW * rng:
            out.append((i, "bull_sash", "Bull sash", "Bull sash", 1, SASH_RANK))
        elif pc > po and pc - o[i] >= need:
            out.append((i, "pro_gap_down", "Pro gap down", "Pro gap", -1, PRO_GAP_RANK))
    return out


def patterns(bars: pd.DataFrame) -> pd.DataFrame:
    """bars: open/high/low/close, indexed by date (daily, or completed weekly/monthly candles only). One row per
    candle and pattern: time, pattern key, name, short label, direction (1 bull, -1 bear, 0 neutral), rank."""
    b = bars.dropna(subset=["open", "high", "low", "close"])
    if len(b) < 3:
        return pd.DataFrame(columns=COLUMNS)
    o, h, l, c = (b[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    rows = []
    for key, (fn, fixed, rank, bull, bear, sbull, sbear) in TALIB.items():
        out = getattr(talib, fn)(o, h, l, c)
        for i in np.flatnonzero(out):
            d = int(np.sign(out[i])) if fixed is None else fixed
            if d == 0:
                rows.append((i, key, "Doji", "Doji", 0, rank))
            elif d > 0 and bull:
                rows.append((i, key, bull, sbull, 1, rank))
            elif d < 0 and bear:
                rows.append((i, key, bear, sbear, -1, rank))
    rows += _custom(o, h, l, c)
    if not rows:
        return pd.DataFrame(columns=COLUMNS)
    df = pd.DataFrame(rows, columns=["i", "pattern", "name", "label", "direction", "rank"])
    df.insert(0, "time", b.index[df.pop("i").to_numpy()])
    return df.sort_values(["time", "rank"], ascending=[True, False], kind="stable").reset_index(drop=True)


def strongest(bars: pd.DataFrame) -> pd.DataFrame:
    """One row per candle with a pattern: the highest-ranked one (ties: the first in TALIB order, then custom). The
    `also` column lists the other names found on that candle."""
    p = patterns(bars)
    if p.empty:
        return p.assign(also=pd.Series(dtype=object))
    also = p.groupby("time")["name"].apply(lambda s: ", ".join(dict.fromkeys(s.iloc[1:])))
    top = p.drop_duplicates("time", keep="first").set_index("time")
    return top.assign(also=also.reindex(top.index).fillna("")).reset_index()
