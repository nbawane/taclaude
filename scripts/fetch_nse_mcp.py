"""Top up daily prices from NSE's own MCP servers (https://mcp.nseindia.in, official bhavcopy data, no login).

For every stock in yfinance_prices_daily, fetch the recent NSE bhavcopy history (get_stock_history) and:
  - keep every NSE row in table nse_mcp_daily (raw, unadjusted: symbol, date, OHLC, volume, traded value)
  - append the days after the stock's last stored day to yfinance_prices_daily, so the charts and tests are current.
    Only when the NSE close on that last stored day matches the stored close (within 0.5%): a split, bonus or other
    price change in between is reported and skipped, so raw NSE prices never mix with adjusted ones.
Indices: --indices tops up index_daily the same way from get_index_history.

Usage: .venv/bin/python scripts/fetch_nse_mcp.py [--months 1] [--symbols A,B] [--indices] [--sleep 0.15]
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from niftyta.data.store import PriceStore  # noqa: E402

BHAVCOPY = "https://mcp.nseindia.in/bhavcopy/cm/mcp"
TOLERANCE = 0.005


def call(url: str, tool: str, args: dict, tries: int = 3) -> dict:
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call",
                       "params": {"name": tool, "arguments": args}}).encode()
    req = urllib.request.Request(url, body, {"Content-Type": "application/json",
                                             "Accept": "application/json, text/event-stream",
                                             "User-Agent": "mcp-client"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                res = json.loads(r.read())["result"]
            if res.get("isError"):
                raise RuntimeError(res["content"][0]["text"][:200])
            return json.loads(res["content"][0]["text"])
        except Exception:                                   # noqa: BLE001 - retried, then raised
            if i == tries - 1:
                raise
            time.sleep(2 * (i + 1))


def stocks(store: PriceStore, symbols: list[str], months: int, pause: float) -> None:
    c = store.conn
    c.execute("""CREATE TABLE IF NOT EXISTS nse_mcp_daily (symbol VARCHAR NOT NULL, date DATE NOT NULL,
                 open DOUBLE, high DOUBLE, low DOUBLE, close DOUBLE, volume DOUBLE, traded_value DOUBLE,
                 series VARCHAR, PRIMARY KEY (symbol, date))""")
    last = dict(c.execute("SELECT symbol, max(date) FROM yfinance_prices_daily GROUP BY 1").fetchall())
    added, skipped, failed = 0, [], []
    for n, sym in enumerate(symbols, 1):
        try:
            rows = call(BHAVCOPY, "get_stock_history", {"symbol": sym, "months": months}).get("data", [])
        except Exception as e:                              # noqa: BLE001
            failed.append(f"{sym}: {e}")
            continue
        d = pd.DataFrame(rows)
        if d.empty:
            failed.append(f"{sym}: no NSE rows")
            continue
        d = d[d["series"].isin(["EQ", "BE", "BZ", "SM", "ST"])].copy()
        d["date"] = pd.to_datetime(d["date"]).dt.date
        d = d.sort_values("date").drop_duplicates("date", keep="last")
        raw = d[["date", "open", "high", "low", "close", "volume", "totalTradedValue", "series"]] \
            .rename(columns={"totalTradedValue": "traded_value"}).assign(symbol=sym)
        c.register("nse_in", raw[["symbol", "date", "open", "high", "low", "close", "volume", "traded_value",
                                  "series"]])
        c.execute("INSERT OR REPLACE INTO nse_mcp_daily SELECT * FROM nse_in")
        c.unregister("nse_in")
        stop = last.get(sym)
        new = d[d["date"] > stop] if stop is not None else d.iloc[0:0]
        if new.empty:
            continue
        mine = c.execute("SELECT close FROM yfinance_prices_daily WHERE symbol = ? AND date = ?",
                         [sym, stop]).fetchall()
        mine = mine[0] if mine else None
        theirs = d.loc[d["date"] == stop, "close"]
        if mine is None or theirs.empty or abs(theirs.iloc[0] / mine[0] - 1) > TOLERANCE:
            skipped.append(f"{sym}: close on {stop} stored {mine[0] if mine else '-'} vs NSE "
                           f"{theirs.iloc[0] if len(theirs) else '-'} (corporate action?)")
            continue
        top = new[["date", "open", "high", "low", "close", "volume"]].assign(symbol=sym, adj_close=new["close"])
        c.register("yf_in", top[["symbol", "date", "open", "high", "low", "close", "adj_close", "volume"]])
        c.execute("INSERT OR REPLACE INTO yfinance_prices_daily SELECT * FROM yf_in")
        c.unregister("yf_in")
        added += len(new)
        if n % 50 == 0:
            print(f"{n}/{len(symbols)} stocks, {added} new rows so far", flush=True)
        time.sleep(pause)
    print(f"stocks: {len(symbols)} checked, {added} new rows added to yfinance_prices_daily, "
          f"{len(skipped)} skipped, {len(failed)} failed")
    for x in skipped + failed:
        print("  " + x)


def indices(store: PriceStore, months: int, pause: float) -> None:
    c = store.conn
    names = [r[0] for r in c.execute("SELECT index_name FROM index_daily GROUP BY 1 "
                                     "HAVING max(date) >= current_date - 60").fetchall()]
    last = dict(c.execute("SELECT index_name, max(date) FROM index_daily GROUP BY 1").fetchall())
    added, failed = 0, []
    for name in names:
        try:
            rows = call(BHAVCOPY, "get_index_history", {"indexName": name, "months": months}).get("data", [])
        except Exception as e:                              # noqa: BLE001
            failed.append(f"{name}: {e}")
            continue
        d = pd.DataFrame(rows)
        if d.empty:
            continue
        d["date"] = pd.to_datetime(d["date"]).dt.date
        new = d[d["date"] > last[name]]
        if new.empty:
            continue
        top = new.assign(index_name=name)[["index_name", "date", "open", "high", "low", "close", "volume",
                                            "turnoverCr"]]
        c.register("ix_in", top)
        c.execute("INSERT OR REPLACE INTO index_daily SELECT * FROM ix_in")
        c.unregister("ix_in")
        added += len(new)
        time.sleep(pause)
    print(f"indices: {len(names)} checked, {added} new rows, {len(failed)} failed")
    for x in failed[:20]:
        print("  " + x)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--months", type=int, default=1, help="history per stock to fetch (NSE allows up to 3)")
    ap.add_argument("--symbols", default="", help="comma-separated; default all stocks in yfinance_prices_daily")
    ap.add_argument("--indices", action="store_true", help="also top up index_daily")
    ap.add_argument("--sleep", type=float, default=0.15)
    a = ap.parse_args()
    store = PriceStore()
    syms = a.symbols.split(",") if a.symbols else \
        [r[0] for r in store.conn.execute("SELECT DISTINCT symbol FROM yfinance_prices_daily ORDER BY 1").fetchall()]
    stocks(store, syms, min(a.months, 3), a.sleep)
    if a.indices:
        indices(store, min(a.months, 3), a.sleep)
    store.close()


if __name__ == "__main__":
    main()
