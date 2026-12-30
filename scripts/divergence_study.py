"""How often did an RSI divergence actually reverse the market by 5% or 10%?

Uses the chart's own divergence rules (niftyta.reporting.mtf_chart.divergences: RSI 14, swings with k=5 candles each
side on daily / 3 on weekly, the two swings at most 10 candles apart, bearish needs the first RSI high >= 60, bullish
the first RSI low <= 40). Each divergence is checked from its reveal candle (the first day you could see it):
  from_reveal: the move from the reveal close, in the reversal direction, before price breaks the divergence's own
               extreme (bearish: the second high; bullish: the second low) and within --horizon candles
  from_swing:  the move from the extreme itself (the top or bottom) within the same window - the most it reversed
A divergence "worked" at X% when the move from the reveal close reached X% before the extreme broke.

Usage: .venv/bin/python scripts/divergence_study.py ["Nifty 50" "Nifty Bank"] [--symbols RELIANCE,TCS]
       [--tf 1D,1W] [--horizon 60] [--list]
Data: index_daily for index names, yfinance_prices_daily for --symbols. Nothing is downloaded.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from niftyta.data.store import DEFAULT_DB  # noqa: E402
from niftyta.reporting.mtf_chart import divergences  # noqa: E402

TARGETS = (0.05, 0.10)


def load(names: list[str], symbols: list[str]) -> dict[str, pd.DataFrame]:
    out = {}
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as c:
        for n in names:
            d = c.execute("SELECT date, open, high, low, close FROM index_daily WHERE index_name = ? ORDER BY date",
                          [n]).df()
            out[n] = d
        for s in symbols:
            d = c.execute("SELECT date, open, high, low, close, adj_close FROM yfinance_prices_daily WHERE symbol = ? "
                          "ORDER BY date", [s]).df()
            f = d.adj_close / d.close
            out[s] = d.assign(open=d.open * f, high=d.high * f, low=d.low * f, close=d.adj_close)
    return {k: v.assign(date=pd.to_datetime(v.date)).set_index("date")[["open", "high", "low", "close"]]
            for k, v in out.items() if len(v)}


def weekly(d: pd.DataFrame) -> pd.DataFrame:
    w = d.resample("W-FRI").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    last = d.groupby(pd.Grouper(freq="W-FRI")).apply(lambda g: g.index.max()).dropna()
    w.index = pd.DatetimeIndex(last.reindex(w.index).values)      # label each week by its last trading day
    return w


def study(name: str, bars: pd.DataFrame, rule: str, horizon: int) -> list[dict]:
    rows = []
    idx = {t: i for i, t in enumerate(bars.index)}
    h, lo, c = (bars[k].to_numpy(float) for k in ("high", "low", "close"))
    for dv in divergences(bars, rule):
        r = idx[pd.Timestamp(dv["reveal"], unit="s")]
        s2 = idx[pd.Timestamp(dv["t2"], unit="s")]
        end = min(len(c), r + 1 + horizon)
        entry, bear = c[r], dv["kind"] == "bear"
        best, broke_on = 0.0, None
        for j in range(r + 1, end):
            if (h[j] > dv["p2"]) if bear else (lo[j] < dv["p2"]):
                broke_on = j
                break
            best = max(best, (entry - lo[j]) / entry if bear else (h[j] - entry) / entry)
        window = slice(s2 + 1, end)
        swing = ((dv["p2"] - lo[window].min()) / dv["p2"] if bear else (h[window].max() - dv["p2"]) / dv["p2"]) \
            if end > s2 + 1 else np.nan
        row = {"market": name, "tf": rule, "kind": dv["kind"], "swing_date": bars.index[s2].date(),
               "reveal_date": bars.index[r].date(), "rsi1": dv["r1"], "rsi2": dv["r2"],
               "from_reveal_%": round(best * 100, 1), "from_swing_%": round(swing * 100, 1),
               "extreme_broke": broke_on is not None, "complete": end - r - 1 >= horizon or broke_on is not None}
        for x in TARGETS:
            row[f"hit_{int(x * 100)}"] = best >= x
        rows.append(row)
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", default=["Nifty 50", "Nifty Bank"])
    ap.add_argument("--symbols", default="")
    ap.add_argument("--tf", default="1D,1W")
    ap.add_argument("--horizon", type=int, default=60, help="candles to wait for the move (weekly: /5, min 8)")
    ap.add_argument("--list", action="store_true", help="print every divergence")
    a = ap.parse_args()
    data = load(a.names, [s for s in a.symbols.split(",") if s])
    rows = []
    for name, d in data.items():
        for rule in a.tf.split(","):
            bars, hz = (d, a.horizon) if rule == "1D" else (weekly(d), max(8, a.horizon // 5))
            rows += study(name, bars, rule, hz)
    t = pd.DataFrame(rows)
    if t.empty:
        print("no divergences")
        return
    span = {n: f"{d.index.min().date()} to {d.index.max().date()}" for n, d in data.items()}
    print("Data: " + "; ".join(f"{k} {v}" for k, v in span.items()))
    if a.list:
        print(t.to_string(index=False))
    g = t.groupby(["market", "tf", "kind"])
    summary = g.agg(signals=("kind", "size"), hit_5=("hit_5", "sum"), hit_10=("hit_10", "sum"),
                    extreme_broke=("extreme_broke", "sum"), median_from_reveal=("from_reveal_%", "median"),
                    median_from_swing=("from_swing_%", "median"))
    summary["hit_5_%"] = (summary.hit_5 / summary.signals * 100).round()
    summary["hit_10_%"] = (summary.hit_10 / summary.signals * 100).round()
    print(summary.to_string())


if __name__ == "__main__":
    main()
