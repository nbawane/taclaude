"""Build the backtest bucket: stocks with complete, clean daily data for the last 10 years.

A stock is in the bucket when, in yfinance_prices_daily:
  - its data starts by --start (default 2017-01-31) and runs to within 10 days of the latest date
  - it has at least 97% of the NSE trading days in that span (few gaps)
  - no zero/negative/missing prices, and high >= low on every day
  - no unexplained jumps: no day where |close / previous close - 1| > 35% (a split or bad tick left unadjusted)
  - it is liquid: median daily traded value (close x volume) in the first year >= --min-value crore
Writes data/reference/backtest_bucket.csv (symbol, first, last, days, coverage, max_jump, median_value_cr, in_bucket,
reason) and prints the counts. Use it with: scripts/trend_study.py --universe bucket

The list used for research rounds 4+ is frozen in data/reference/backtest_bucket_2026-12-29.csv (rebuilding
changes backtest_bucket.csv only). Used by: trend_study.py --universe bucket, niftyta.universe.bucket_symbols(),
and the Strategy tester's "All stocks" mode (Stocks: Backtest bucket).

Usage: .venv/bin/python scripts/backtest_bucket.py [--start 2017-01-31] [--min-value 5]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from niftyta.data.store import DEFAULT_DB  # noqa: E402

OUT = ROOT / "data" / "reference" / "backtest_bucket.csv"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--start", default="2017-01-31")
    ap.add_argument("--min-value", type=float, default=5.0, help="median traded value in crore, first year")
    a = ap.parse_args()
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as c:
        px = c.execute("SELECT symbol, date, open, high, low, close, volume FROM yfinance_prices_daily").df()
        cal = c.execute("SELECT DISTINCT date FROM index_daily WHERE index_name = 'Nifty 50'").df()
    px["date"], cal["date"] = pd.to_datetime(px["date"]), pd.to_datetime(cal["date"])
    start, latest = pd.Timestamp(a.start), px["date"].max()
    trading = cal[(cal.date >= start) & (cal.date <= latest)].date
    rows = []
    for sym, d in px.groupby("symbol"):
        d = d.sort_values("date")
        first, last = d.date.min(), d.date.max()
        span = d[d.date >= start]
        cover = span.date.nunique() / max(trading[trading >= first].size, 1)
        bad = span[["open", "high", "low", "close"]].le(0).any(axis=1).sum() + span[["open", "high", "low",
                                                                                      "close"]].isna().any(axis=1).sum()
        bad += (span.high < span.low).sum()
        jump = span.close.pct_change().abs().max()
        y1 = span[span.date < start + pd.Timedelta(days=365)]
        value = (y1.close * y1.volume).median() / 1e7 if len(y1) else 0.0
        reason = ("starts " + str(first.date()) if first > start else
                  "stale" if (latest - last).days > 10 else
                  f"gaps ({cover:.0%})" if cover < 0.97 else
                  f"{int(bad)} bad rows" if bad else
                  f"jump {jump:.0%}" if jump > 0.35 else
                  f"illiquid ({value:.1f} cr)" if value < a.min_value else "")
        rows.append({"symbol": sym, "first": first.date(), "last": last.date(), "days": len(span),
                     "coverage": round(cover, 3), "max_jump": round(float(jump), 3),
                     "median_value_cr": round(float(value), 1), "in_bucket": reason == "", "reason": reason})
    out = pd.DataFrame(rows).sort_values(["in_bucket", "symbol"], ascending=[False, True])
    out.to_csv(OUT, index=False)
    print(f"{out.in_bucket.sum()} of {len(out)} stocks in the bucket -> {OUT.relative_to(ROOT)}")
    print(out[~out.in_bucket].reason.str.split(" ").str[0].value_counts().to_string())


if __name__ == "__main__":
    main()
