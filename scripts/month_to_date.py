"""How are these stocks doing this month so far, compared with the same month in past years?

For each symbol (yfinance_prices_daily, adjusted closes): the return from the last close of the previous month to the
latest stored close, and for the same calendar month in each of the past --years years: % of years up, median and
average return. Nothing is downloaded (top up first with scripts/fetch_nse_mcp.py --symbols ...).

--past 1,2,3 instead shows only the history of those calendar months (Jan, Feb, Mar): per stock, years up and median
return for each month, plus the three months together.

--index reads index_daily instead (names as stored, e.g. "Nifty 50" "Nifty 500" "Nifty Midcap 100").

Usage: .venv/bin/python scripts/month_to_date.py FACT GPIL NMDC ... [--month 2026-12] [--years 10] [--past 1,2,3]
       .venv/bin/python scripts/month_to_date.py "Nifty 50" "Nifty 500" --index --past 1,2,3,4,5,6,7,8,9,10,11,12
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


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("symbols", nargs="+")
    ap.add_argument("--month", default=None, help="YYYY-MM; default the month of the latest stored day")
    ap.add_argument("--years", type=int, default=10)
    ap.add_argument("--past", default=None, help="comma-separated month numbers: history only")
    ap.add_argument("--index", action="store_true", help="the names are indices (index_daily)")
    a = ap.parse_args()
    syms = [s.strip() if a.index else s.strip().upper() for s in a.symbols]
    sql = ("SELECT index_name AS symbol, date, close AS adj_close FROM index_daily WHERE index_name IN"
           if a.index else "SELECT symbol, date, adj_close FROM yfinance_prices_daily WHERE symbol IN")
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as c:
        px = c.execute(f"{sql} ({','.join('?' * len(syms))}) ORDER BY date", syms).df()
    px["date"] = pd.to_datetime(px["date"])
    if a.past:
        months = [int(x) for x in a.past.split(",")]
        names = {m: pd.Timestamp(2000, m, 1).strftime("%b") for m in months}
        rows = []
        for sym in syms:
            s = px[px.symbol == sym].set_index("date").adj_close.dropna()
            ret = s.resample("ME").last().pct_change().iloc[:-1].dropna()   # complete months only
            row = {"symbol": sym}
            for m in months:
                r = ret[ret.index.month == m].tail(a.years)
                row[f"{names[m]} up"] = f"{(r > 0).sum()}/{len(r)}"
                row[f"{names[m]} median %"] = round(r.median() * 100, 1)
            rows.append(row)
        out = pd.DataFrame(rows)
        print(out.to_string(index=False))
        print("\nAll stocks: " + ", ".join(f"{names[m]} median {out[f'{names[m]} median %'].median():+.1f}%"
                                         for m in months))
        return
    rows = []
    for sym in syms:
        s = px[px.symbol == sym].set_index("date").adj_close.dropna()
        if s.empty:
            rows.append({"symbol": sym, "note": "no stored prices"})
            continue
        m = pd.Period(a.month) if a.month else s.index[-1].to_period("M")
        monthly = s.resample("ME").last()
        ret = monthly.pct_change()
        past = ret[(ret.index.month == m.month) & (ret.index.to_period("M") < m)].tail(a.years).dropna()
        before = s[s.index.to_period("M") < m]
        now = s[s.index.to_period("M") == m]
        mtd = now.iloc[-1] / before.iloc[-1] - 1 if len(now) and len(before) else float("nan")
        rows.append({"symbol": sym, "this_month_%": round(mtd * 100, 1),
                     "high_in_month_%": round((now.max() / before.iloc[-1] - 1) * 100, 1) if len(now) else None,
                     "past_up_years": f"{(past > 0).sum()}/{len(past)}",
                     "past_median_%": round(past.median() * 100, 1), "past_avg_%": round(past.mean() * 100, 1),
                     "as_of": now.index[-1].date() if len(now) else None})
    out = pd.DataFrame(rows)
    print(out.to_string(index=False))
    ok = out.dropna(subset=["this_month_%"])
    print(f"\nUp so far: {(ok['this_month_%'] > 0).sum()} of {len(ok)}; "
          f"average {ok['this_month_%'].mean():+.1f}% (past median for these: {ok['past_median_%'].mean():+.1f}%)")


if __name__ == "__main__":
    main()
