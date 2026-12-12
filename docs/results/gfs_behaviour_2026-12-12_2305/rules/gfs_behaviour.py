"""How the market has actually behaved around the GFS idea, without any trade rules (no entry, stop, target or
reward-to-risk). Question: when monthly and weekly RSI are above 60, does a daily RSI pullback from 60 take support
near 40 and go back to 60, and what does price do?

A pullback (episode) starts on the day daily RSI closes below 60 after closing at or above 60 the day before. It ends
on the first later day daily RSI closes at or above 60 again ("back to 60"), or after MAX_DAYS without that.
Context is fixed at the start: monthly and weekly RSI of the last completed candles (no lookahead).

Columns marked (hindsight) use the episode's lowest point, which is only known afterwards. The "zone" columns are
causal: they start on the first day RSI comes down to 45 or lower, the day a GFS trader would start watching."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .gfs_video import setups

MAX_DAYS = 120
ZONE = 45            # "near 40": the GFS watch zone starts here
SUPPORT = 40
HTF = 60
DEPTHS = ((50, 60, "50-60: shallow, held 50"), (45, 50, "45-50: dipped toward 40"),
          (40, 45, "40-45: took support at 40"), (30, 40, "30-40: broke 40"), (0, 30, "below 30: broke 30"))
CONTEXTS = ("monthly and weekly above 60", "only one above 60", "neither above 60")


def depth_label(low: float) -> str:
    for a, b, name in DEPTHS:
        if a <= low < b:
            return name
    return "n/a"


def context_label(month: float, week: float) -> str:
    n = int(month > HTF) + int(week > HTF)
    return CONTEXTS[2 - n]


def _ret(c: np.ndarray, a: int, k: int) -> float:
    return c[a + k] / c[a] - 1 if a + k < len(c) else np.nan


def episodes(daily: pd.DataFrame, symbol: str = "") -> pd.DataFrame:
    """One row per daily RSI pullback from 60. daily: open/high/low/close bars on a date index."""
    s = setups(daily)
    d = daily.dropna(subset=["open", "high", "low", "close"])
    h, l, c = (d[k].to_numpy(float) for k in ("high", "low", "close"))
    r, w, m = s.rsi_day, s.rsi_week, s.rsi_month
    dates, n, rows = d.index, len(d), []
    starts = np.flatnonzero((r[1:] < HTF) & (r[:-1] >= HTF)) + 1
    for st in starts:
        if np.isnan(w[st]) or np.isnan(m[st]):
            continue
        end = st + 1
        while end < n and end - st <= MAX_DAYS and not r[end] >= HTF:
            end += 1
        back = end < n and r[end] >= HTF
        if not back and end >= n:
            continue                                     # still open at the end of the data: outcome unknown
        seg = slice(st, end)
        lo_i = st + int(np.nanargmin(r[seg]))
        low = r[lo_i]
        peak = c[st - 1]                                 # last close with RSI at or above 60
        top = h[:st].max() if st else np.nan
        row = {"symbol": symbol, "start": dates[st], "context": context_label(m[st], w[st]),
               "monthly_rsi": round(m[st], 1), "weekly_rsi": round(w[st], 1),
               "rsi_low": round(low, 1), "depth": depth_label(low), "back_to_60": back,
               "days_to_60": end - st if back else np.nan,
               "closed_below_40": bool((r[seg] < SUPPORT).any()),
               # price during the pullback (hindsight: uses its lowest point)
               "price_drop_to_low": l[st:end].min() / peak - 1,
               "ret_20d_after_low": _ret(c, lo_i, 20),
               # what price did after RSI got back to 60
               "ret_20d_after_60": _ret(c, end, 20) if back else np.nan,
               "ret_60d_after_60": _ret(c, end, 60) if back else np.nan,
               "new_high_within_40d_of_60": bool(back and h[end:end + 40].max() > top) if back else False}
        # causal: from the first day RSI is at 45 or lower (the GFS watch zone)
        z = np.flatnonzero(r[seg] <= ZONE)
        row["reached_zone"] = bool(len(z))
        if len(z):
            zi = st + int(z[0])
            row.update({"zone_date": dates[zi], "zone_held_40": not bool((r[zi:end] < SUPPORT).any()),
                        "zone_ret_10d": _ret(c, zi, 10), "zone_ret_20d": _ret(c, zi, 20),
                        "zone_ret_40d": _ret(c, zi, 40),
                        "zone_max_gain_40d": h[zi + 1:zi + 41].max() / c[zi] - 1 if zi + 1 < n else np.nan,
                        "zone_max_drop_40d": l[zi + 1:zi + 41].min() / c[zi] - 1 if zi + 1 < n else np.nan})
        rows.append(row)
    return pd.DataFrame(rows)


def summary(ep: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    g = ep.groupby(by, observed=True)
    out = pd.DataFrame({
        "pullbacks": g.size(),
        "back_to_60": g["back_to_60"].mean(),
        "median_days_to_60": g["days_to_60"].median(),
        "median_price_drop_to_low": g["price_drop_to_low"].median(),
        "median_ret_20d_after_60": g["ret_20d_after_60"].median(),
        "new_high_within_40d_of_60": g["new_high_within_40d_of_60"].mean(),
    })
    out.insert(1, "share", out["pullbacks"] / out.groupby(level=0)["pullbacks"].transform("sum")
               if len(by) > 1 else out["pullbacks"] / out["pullbacks"].sum())
    return out


def zone_summary(ep: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Pullbacks that reached RSI 45 or lower: did they hold 40, get back to 60, and what did price do from there."""
    z = ep[ep["reached_zone"]]
    g = z.groupby(by, observed=True)
    return pd.DataFrame({
        "reached_45": g.size(),
        "held_40": g["zone_held_40"].mean(),
        "back_to_60": g["back_to_60"].mean(),
        "held_40_and_back_to_60": g.apply(lambda x: (x["zone_held_40"] & x["back_to_60"]).mean(),
                                          include_groups=False),
        "up_after_20d": g["zone_ret_20d"].apply(lambda x: (x.dropna() > 0).mean()),
        "median_ret_10d": g["zone_ret_10d"].median(),
        "median_ret_20d": g["zone_ret_20d"].median(),
        "median_ret_40d": g["zone_ret_40d"].median(),
        "median_max_gain_40d": g["zone_max_gain_40d"].median(),
        "median_max_drop_40d": g["zone_max_drop_40d"].median(),
    })
