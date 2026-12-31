"""Weinstein Stage 2 scan (docs/strategies/weinstein.md) on the stored prices (yfinance_prices_daily, 499 stocks).

Rules as in niftyta.patterns.authors.weinstein: a weekly close above the previous 26-week high, above a 30-week SMA
that is not falling, on volume >= 2x the previous 4 weeks; buy-stop at that close for 2 days, stop = lowest low of
the previous 8 weeks, exit at the next open after a weekly close below the 30-week SMA.

Lists:
  breakouts  completed-week breakouts in the last --weeks weeks, with what happened since (holding / not filled /
             stopped / exited) and how far the price now is above the buy price
  forming    the current, unfinished week already meets every rule so far (volume may still grow) - not a signal
             until the week closes
  near       (--near PCT) Stage 1/2 watchlist: 30-week SMA not falling, close above it, within PCT% below the
             26-week high

Usage:
  .venv/bin/python scripts/weinstein_scan.py                    # last 4 weeks + forming week
  .venv/bin/python scripts/weinstein_scan.py --weeks 8 --near 3
  .venv/bin/python scripts/weinstein_scan.py --symbols TRENT,BEL
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from niftyta.patterns import cup  # noqa: E402
from niftyta.patterns.authors import weinstein  # noqa: E402
from niftyta.reporting.education_charts import weinstein_trade  # noqa: E402


def weekly(d: pd.DataFrame) -> pd.DataFrame:
    w = d.resample("W-FRI").agg({"high": "max", "low": "min", "close": "last", "volume": "sum"}).dropna()
    w["sma30"] = w.close.rolling(30).mean()
    w["base_hi"] = w.high.shift(1).rolling(26).max()
    w["vol4"] = w.volume.shift(1).rolling(4).mean()
    w["low8"] = w.low.shift(1).rolling(8).min()
    return w


def scan(data: dict, weeks: int, near: float | None):
    last_day = max(d.index[-1] for d in data.values())
    rows, forming, watch = [], [], []
    for sym, d in data.items():
        if len(d) < 300:
            continue
        sigs, below = weinstein(d)
        w = weekly(d)
        done = w[w.index <= last_day]                       # completed weeks only
        cutoff = done.index[-weeks] if len(done) >= weeks else done.index[0]
        for s in sigs:
            day = d.index[s[0]]
            wk = w.index[w.index >= day][0]
            if wk < cutoff or wk > last_day:
                continue
            tr = weinstein_trade(d, s, below)
            status = ("not filled" if not tr["filled"] else
                      "holding" if tr["why"] == "still open" else tr["why"].split(" (")[0])
            if status.startswith("weekly"):
                status = "exited (weekly close < 30w SMA)"
            c = d.close.iat[-1]
            rows.append({"symbol": sym, "week": f"{wk:%d %b}", "buy": round(s[1], 2), "stop": round(s[2], 2),
                         "risk_%": round((1 - s[2] / s[1]) * 100, 1), "vol_x": round(w.volume[wk] / w.vol4[wk], 1),
                         "close": round(c, 2), "vs_buy_%": round((c / s[1] - 1) * 100, 1), "status": status})
        x = w.iloc[-1]
        if w.index[-1] > last_day:                           # unfinished week
            prev = w.sma30.iloc[-2]
            ok_px = x.close > x.base_hi and x.close > x.sma30 and x.sma30 >= prev
            fresh = not (w.close.iloc[-2] > w.base_hi.iloc[-2])
            if ok_px and fresh:
                forming.append({"symbol": sym, "close": round(x.close, 2), "base_high": round(x.base_hi, 2),
                                "vol_so_far_x": round(x.volume / x.vol4, 1), "stop_8w": round(x.low8, 2),
                                "risk_%": round((1 - x.low8 / x.close) * 100, 1)})
        if near is not None:
            y = done.iloc[-1]
            gap = (y.base_hi / y.close - 1) * 100
            if 0 < gap <= near and y.close > y.sma30 and y.sma30 >= done.sma30.iloc[-2]:
                watch.append({"symbol": sym, "close": round(y.close, 2), "base_high": round(y.base_hi, 2),
                              "below_%": round(gap, 1), "stop_8w": round(y.low8, 2)})
    return last_day, pd.DataFrame(rows), pd.DataFrame(forming), pd.DataFrame(watch)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--weeks", type=int, default=4, help="completed weeks to look back (default 4)")
    ap.add_argument("--near", type=float, help="also list stocks within this %% below their 26-week high")
    ap.add_argument("--symbols", help="comma list (default: all 499)")
    a = ap.parse_args()
    data = cup.load(a.symbols.upper().split(",") if a.symbols else None)
    last, br, fm, wt = scan(data, a.weeks, a.near)
    print(f"Prices up to {last:%a %d %b %Y}\n")
    print(f"Breakouts in the last {a.weeks} completed weeks: {len(br)}")
    if len(br):
        print(br.sort_values(["status", "week"]).to_string(index=False))
    print(f"\nForming this week (not final until the weekly close): {len(fm)}")
    if len(fm):
        print(fm.sort_values("vol_so_far_x", ascending=False).to_string(index=False))
    if a.near is not None:
        print(f"\nWithin {a.near}% below the 26-week high, above a non-falling 30-week SMA: {len(wt)}")
        if len(wt):
            print(wt.sort_values("below_%").to_string(index=False))


if __name__ == "__main__":
    main()
