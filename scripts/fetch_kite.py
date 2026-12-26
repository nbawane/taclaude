"""Download Kite Connect candles into DuckDB table kite_prices. Re-running replaces rows in the window.

Usage: .venv/bin/python scripts/fetch_kite.py [--symbol NIFTY1!] [--interval day] [--years 10]
  NIFTY1!  continuous Nifty futures (day interval only, stitched across expiries, with open interest)
  NIFTY, BANKNIFTY   spot indices (NSE exchange, e.g. "NIFTY 50" / "NIFTY BANK")
  any other name     an NSE equity tradingsymbol, e.g. RELIANCE
Run scripts/kite_login.py first on the same day.
"""
from __future__ import annotations

import argparse
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from niftyta.data.kite_provider import KiteClient  # noqa: E402
from niftyta.data.store import PriceStore  # noqa: E402

INDEX_NAMES = {"NIFTY": "NIFTY 50", "BANKNIFTY": "NIFTY BANK"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--symbol", default="NIFTY1!")
    ap.add_argument("--interval", default="day")
    ap.add_argument("--years", type=int, default=10)
    args = ap.parse_args()
    kite = KiteClient()
    start = date.today() - timedelta(days=365 * args.years)
    sym = args.symbol
    if sym.endswith("1!"):
        token = kite.nearest_future(sym[:-2])
        df = kite.history(token, sym, args.interval, start, date.today(), continuous=True, oi=True)
    else:
        token = kite.find_instrument("NSE", INDEX_NAMES.get(sym, sym))
        df = kite.history(token, sym, args.interval, start, date.today())
    # Today's daily bar may still be forming.
    if args.interval == "day":
        df = df[df["ts"] < str(date.today())]
    store = PriceStore()
    try:
        n = store.upsert_kite(df)
    finally:
        store.close()
    print(f"{sym} {args.interval}: {n} bars, {df['ts'].min()} to {df['ts'].max()}" if n else f"{sym}: no bars")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
