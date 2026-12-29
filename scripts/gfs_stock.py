"""Run the current GFS rules on one or more stocks and show every trade and the money result.

Rule sets (--rules, default both):
  gfs40   playbook GFS 40: live monthly/weekly RSI > 60, daily dip 38-43, re-alerts, reward >= 2.5,
          no target, 3-candle trail from +1R (exit_kind video, config/strategies.yaml gfs_video)
  gfs60   GFS 60 trend rules under test: dip from 63 into 57-63, buy-stop above the turn candle,
          exit at the next open after daily RSI closes below 40 (exit_kind rsi_40)
One position at a time per stock, costs included. Money: --capital with 10% per trade and 1% risk per trade.

--bucket runs every stock in the backtest bucket (scripts/backtest_bucket.py); --csv PATH saves the summary;
--top N prints only the N best stocks by total R (plus totals).

Usage: .venv/bin/python scripts/gfs_stock.py LAURUSLABS [ICICIBANK ...] [--rules gfs40|gfs60|both]
       [--capital 1000000] [--from 2018-01-01] [--quiet] [--bucket] [--csv out.csv] [--top 10]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from journal import bars  # noqa: E402

from niftyta.backtest.portfolio import PortfolioConfig  # noqa: E402
from niftyta.pipeline import tester  # noqa: E402
from niftyta.strategies import all_strategies  # noqa: E402

RULES = {"gfs40": {"exit_kind": "video", "video_entries": "value"},
         "gfs60": {"exit_kind": "rsi_40", "entries": "advanced"}}


def run(symbol: str, rules: str, capital: float, start: str | None) -> pd.DataFrame:
    s = all_strategies()["gfs"]
    p = {**s.defaults(), **RULES[rules]}
    f = tester.prepare(s, bars(symbol), p)
    ready = tester.first_ready({symbol: f})
    if start:
        ready = max(ready, pd.Timestamp(start))
    res, _ = tester.run({symbol: f}, PortfolioConfig(max_positions=1, max_position_pct=1.0, initial_cash=capital),
                        ready, f.index[-1], s, p)
    t = res.trades.copy()
    if len(t):
        t["risk_pct"] = (t.entry_price - t.stop) / t.entry_price
    print(f"\n{symbol} · {rules} · {ready.date()} to {f.index[-1].date()}"
          + (" · a trade is still open" if res.open_positions else ""))
    return t


def money(t: pd.DataFrame, capital: float) -> tuple[float, float]:
    e10 = e1 = capital
    for _, r in t.iterrows():
        e10 *= 1 + 0.10 * r["return"]
        e1 *= 1 + min(0.01 / r["risk_pct"], 1.0) * r["return"]
    return e10, e1


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("symbols", nargs="*")
    ap.add_argument("--bucket", action="store_true", help="all stocks in the backtest bucket")
    ap.add_argument("--csv", default=None, help="save the summary table here")
    ap.add_argument("--top", type=int, default=0, help="show only the N best stocks by total R")
    ap.add_argument("--rules", default="both", choices=["gfs40", "gfs60", "both"])
    ap.add_argument("--capital", type=float, default=1_000_000)
    ap.add_argument("--from", dest="start", default=None)
    ap.add_argument("--quiet", action="store_true", help="summary only, no trade list")
    a = ap.parse_args()
    if a.bucket:
        from niftyta.universe import bucket_symbols
        a.symbols = bucket_symbols()
        a.quiet = True
    rows = []
    for sym in a.symbols:
        try:
            bars(sym)
        except SystemExit:
            print(f"\n{sym}: no stored prices, skipped")
            continue
        for rules in (["gfs40", "gfs60"] if a.rules == "both" else [a.rules]):
            t = run(sym, rules, a.capital, a.start)
            if t.empty:
                print("  no trades")
                rows.append({"symbol": sym, "rules": rules, "trades": 0})
                continue
            if not a.quiet:
                show = t[["entry_date", "exit_date", "entry_price", "stop", "exit_price", "R", "return", "reason"]]
                print(show.assign(entry_date=pd.to_datetime(show.entry_date).dt.date,
                                  exit_date=pd.to_datetime(show.exit_date).dt.date,
                                  **{"return": (show["return"] * 100).round(1)})
                      .round(2).to_string(index=False))
            e10, e1 = money(t, a.capital)
            rows.append({"symbol": sym, "rules": rules, "trades": len(t), "wins": int((t.pnl > 0).sum()),
                         "avg_R": round(t.R.mean(), 2), "total_R": round(t.R.sum(), 2),
                         "end_10pct_per_trade": round(e10), "end_1pct_risk": round(e1)})
    out = pd.DataFrame(rows)
    if a.csv:
        out.to_csv(a.csv, index=False)
    if a.top:
        for rules, g in out[out.trades > 0].groupby("rules"):
            print(f"\n{rules}: {len(g)} stocks with trades, {g.trades.sum()} trades, total {g.total_R.sum():.1f}R, "
                  f"{g.total_R.sum() / g.trades.sum():+.2f}R per trade, {(g.total_R > 0).sum()} stocks positive")
            print(g.sort_values("total_R", ascending=False).head(a.top).to_string(index=False))
    else:
        print("\n" + out.to_string(index=False))


if __name__ == "__main__":
    main()
