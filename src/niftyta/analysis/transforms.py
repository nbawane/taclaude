"""Sector RSI heatmap calculations. Pure functions: no Streamlit, no database.

Rules:
- Missing prices are dropped, never filled (and never turned into zero).
- Too little history gives NaN; the score is blank (NaN) if any of its four inputs is NaN.
- Weekly bars end on Friday, monthly bars on the last calendar day of the month. Each bar is dated by the last
  trading day inside it, so a period that ends on a holiday uses the last session before it.
- A period counts as *completed* only when its calendar end has passed (`as_of` >= end) and the data reaches it
  (the last session is at most 3 days before the end). Otherwise it is *forming* and, in completed mode, left out.
"""
from __future__ import annotations

from collections.abc import Mapping
from datetime import date

import numpy as np
import pandas as pd

PERIOD_RULES = {"W": "W-FRI", "M": "M"}
WEIGHTS = {"monthly": 0.15, "weekly": 0.35, "daily": 0.20, "ratio": 0.30}
THRESHOLDS = {"strong": 60.0, "weak": 40.0, "ratio_mid": 50.0}
MIN_RSI_VALUES = 12  # fewer RSI values than this on a timeframe: treated as too little history (NaN)
MAX_GAP_DAYS = 3  # data this far short of the period end still counts as reaching it (weekend + a holiday)


def resample_close(close: pd.Series, freq: str, completed_only: bool = True,
                   as_of: date | pd.Timestamp | None = None) -> pd.DataFrame:
    """Last close of each week (freq 'W') or month (freq 'M'), indexed by the last trading day in the period.

    Returns columns `close` and `forming`. With completed_only the unfinished last period is removed.
    `as_of` is today's date in the app; default is the last date in the data (then a last period is forming
    unless the data reaches its calendar end)."""
    if freq not in PERIOD_RULES:
        raise ValueError(f"freq must be one of {list(PERIOD_RULES)}")
    close = close.dropna().sort_index()
    if close.empty:
        return pd.DataFrame({"close": pd.Series(dtype=float), "forming": pd.Series(dtype=bool)})
    close = close[~close.index.duplicated(keep="last")]
    out = close.groupby(close.index.to_period(PERIOD_RULES[freq])).tail(1).to_frame("close")
    out["forming"] = False
    last_session = close.index.max()
    end = last_session.to_period(PERIOD_RULES[freq]).end_time.normalize()
    today = pd.Timestamp(as_of) if as_of is not None else last_session
    done = today >= end and (end - last_session).days <= MAX_GAP_DAYS
    out.iloc[-1, out.columns.get_loc("forming")] = not done
    return out[~out["forming"]] if completed_only else out


def wilder_rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """RSI with Wilder's smoothing, seeded with the simple average of the first `period` gains and losses.

    The first value appears on close number period+1 (earlier ones are NaN). Missing closes are dropped first.
    Edge cases: all gains -> 100, all losses -> 0, no movement at all (0 gain and 0 loss) -> 50."""
    if period < 1:
        raise ValueError("period must be at least 1")
    s = close.dropna().astype(float)
    out = np.full(len(s), np.nan)
    if len(s) > period:
        delta = np.diff(s.to_numpy())
        gain, loss = np.where(delta > 0, delta, 0.0), np.where(delta < 0, -delta, 0.0)
        avg_g, avg_l = gain[:period].mean(), loss[:period].mean()
        out[period] = _rsi_value(avg_g, avg_l)
        for i in range(period, len(delta)):
            avg_g = (avg_g * (period - 1) + gain[i]) / period
            avg_l = (avg_l * (period - 1) + loss[i]) / period
            out[i + 1] = _rsi_value(avg_g, avg_l)
    return pd.Series(out, index=s.index, name="rsi")


def _rsi_value(avg_gain: float, avg_loss: float) -> float:
    if avg_loss == 0:
        return 50.0 if avg_gain == 0 else 100.0
    return 100.0 - 100.0 / (1.0 + avg_gain / avg_loss)


def ratio_series(sector: pd.Series, benchmark: pd.Series) -> pd.Series:
    """Sector close / benchmark close on the dates both have a (positive) close."""
    both = sector.rename("s").to_frame().join(benchmark.rename("b"), how="inner").dropna().sort_index()
    both = both[both["b"] > 0]
    return (both["s"] / both["b"]).rename("ratio")


def ratio_rsi(sector: pd.Series, benchmark: pd.Series, period: int = 14, completed_only: bool = True,
              as_of: date | pd.Timestamp | None = None) -> pd.DataFrame:
    """Weekly RSI of sector/benchmark. Columns `rsi` and `forming`, one row per weekly bar."""
    weekly = resample_close(ratio_series(sector, benchmark), "W", completed_only, as_of)
    return pd.DataFrame({"rsi": wilder_rsi(weekly["close"], period), "forming": weekly["forming"]})


def timeframe_rsis(sector: pd.Series, benchmark: pd.Series, period: int = 14, completed_only: bool = True,
                   as_of: date | pd.Timestamp | None = None) -> dict[str, pd.DataFrame]:
    """RSI history on each timeframe: monthly, weekly, daily and ratio. Each frame has `rsi` and `forming`.
    The daily RSI always runs to the latest close; completed_only applies to weekly, monthly and ratio."""
    out = {}
    for name, freq in (("monthly", "M"), ("weekly", "W")):
        bars = resample_close(sector, freq, completed_only, as_of)
        out[name] = pd.DataFrame({"rsi": wilder_rsi(bars["close"], period), "forming": bars["forming"]})
    daily = sector.dropna().sort_index()
    out["daily"] = pd.DataFrame({"rsi": wilder_rsi(daily, period), "forming": False})
    out["ratio"] = ratio_rsi(sector, benchmark, period, completed_only, as_of)
    return out


def weighted_score(values: Mapping[str, float], weights: Mapping[str, float] | None = None) -> float:
    """Weighted average of the RSIs; weights are normalised to total 1. NaN if any input is missing."""
    weights = dict(weights or WEIGHTS)
    total = sum(weights.values())
    if total <= 0:
        raise ValueError("weights must add up to more than zero")
    vals = [values.get(k, np.nan) for k in weights]
    if any(v is None or pd.isna(v) for v in vals):
        return float("nan")
    return float(sum(weights[k] / total * values[k] for k in weights))


def pattern_label(monthly: float, weekly: float, daily: float, ratio: float,
                  thresholds: Mapping[str, float] | None = None) -> str:
    """First match wins, in this order."""
    t = {**THRESHOLDS, **(thresholds or {})}
    hi, lo, mid = t["strong"], t["weak"], t["ratio_mid"]
    if any(pd.isna(v) for v in (monthly, weekly, daily, ratio)):
        return "Insufficient data"
    if monthly > hi and weekly > hi and ratio > mid:
        return "Leader"
    if monthly > hi and daily < lo:
        return "Pullback in uptrend"
    if monthly > hi and weekly > hi and ratio <= mid:
        return "Rising but lagging"
    if monthly < lo and daily > hi:
        return "Bounce only"
    if monthly < lo and weekly < lo:
        return "Weak"
    return "Mixed"


def _latest(frame: pd.DataFrame, min_values: int = 0) -> tuple[float, bool]:
    """Latest RSI and whether its candle is forming. NaN if the series has fewer than `min_values` RSI values
    (Wilder's smoothing is still dominated by its seed then)."""
    if frame["rsi"].dropna().empty or frame["rsi"].count() < max(min_values, 1):
        return float("nan"), False
    row = frame.dropna(subset=["rsi"]).iloc[-1]
    return float(row["rsi"]), bool(row["forming"])


def sector_table(closes: Mapping[str, pd.Series], benchmark: pd.Series, period: int = 14,
                 weights: Mapping[str, float] | None = None, thresholds: Mapping[str, float] | None = None,
                 completed_only: bool = True, as_of: date | pd.Timestamp | None = None,
                 min_rsi_values: int = MIN_RSI_VALUES) -> pd.DataFrame:
    """One row per sector, best score first (blank scores last). Columns: Sector, Monthly, Weekly, Daily,
    Ratio RSI, Score, Pattern (a timeframe with fewer than `min_rsi_values` RSI values shows NaN, so the score is
    blank and the pattern "Insufficient data"), plus monthly_forming, weekly_forming, ratio_forming, data_to, monthly_bars."""
    rows = []
    for name, close in closes.items():
        frames = timeframe_rsis(close, benchmark, period, completed_only, as_of)
        got = {k: _latest(f, min_rsi_values) for k, f in frames.items()}
        vals = {k: v[0] for k, v in got.items()}
        rows.append({
            "Sector": name, "Monthly": vals["monthly"], "Weekly": vals["weekly"], "Daily": vals["daily"],
            "Ratio RSI": vals["ratio"], "Score": weighted_score(vals, weights),
            "Pattern": pattern_label(vals["monthly"], vals["weekly"], vals["daily"], vals["ratio"], thresholds),
            "monthly_forming": got["monthly"][1], "weekly_forming": got["weekly"][1],
            "ratio_forming": got["ratio"][1],
            "data_to": close.dropna().index.max() if close.notna().any() else pd.NaT,
            "monthly_bars": int(frames["monthly"]["rsi"].count()),
        })
    cols = ["Sector", "Monthly", "Weekly", "Daily", "Ratio RSI", "Score", "Pattern", "monthly_forming",
            "weekly_forming", "ratio_forming", "data_to", "monthly_bars"]
    table = pd.DataFrame(rows, columns=cols)
    return table.sort_values("Score", ascending=False, na_position="last", kind="stable").reset_index(drop=True)
