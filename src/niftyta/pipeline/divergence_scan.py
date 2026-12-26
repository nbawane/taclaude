"""Load daily bars from the local DuckDB and scan them for RSI divergences.

Indices come from index_daily (NSE's own index values). Stocks come from yfinance_prices_daily, scaled to
split- and dividend-adjusted prices like the other pages. TradingView adjusts for splits only, so stock
prices (not index values) can differ a little from TradingView's chart."""
from __future__ import annotations

from pathlib import Path

import duckdb
import pandas as pd

from ..data.store import DEFAULT_DB, PROJECT_ROOT
from ..indicators import divergence
from .mtf_sma_run import adjusted
from .topdown import SECTORS, stocks_for

REFERENCE = PROJECT_ROOT / "data" / "reference"
HISTORY_YEARS = 3       # RSI and the pivots need warm-up; three years is ample for daily bars

# The sector indices of the Top down page, with Nifty 50 first.
SECTOR_INDICES = ["Nifty 50"] + [s for s in SECTORS if s != "Nifty 50"]
STOCK_LISTS = ("Nifty 50", "Nifty Bank", "Nifty 500")


def _query(sql: str, params: list, db: Path | str = DEFAULT_DB) -> pd.DataFrame:
    with duckdb.connect(str(db), read_only=True) as conn:
        df = conn.execute(sql, params).df()
    df["date"] = pd.to_datetime(df["date"])
    return df


def _split(df: pd.DataFrame, key: str) -> dict[str, pd.DataFrame]:
    out = {}
    for name, g in df.groupby(key, sort=True):
        bars = g.drop(columns=key).set_index("date").sort_index()
        bars = bars.dropna(subset=["high", "low", "close"])
        if not bars.empty:
            out[name] = bars
    return out


def load_indices(names: list[str], years: int = HISTORY_YEARS, db: Path | str = DEFAULT_DB) -> dict[str, pd.DataFrame]:
    if not names:
        return {}
    marks = ",".join("?" * len(names))
    df = _query(f"SELECT index_name, date, open, high, low, close FROM index_daily WHERE index_name IN ({marks}) "
                f"AND date >= (SELECT max(date) FROM index_daily) - INTERVAL {int(years)} YEAR ORDER BY date",
                list(names), db)
    return _split(df, "index_name")


def load_stocks(symbols: list[str], years: int = HISTORY_YEARS, db: Path | str = DEFAULT_DB) -> dict[str, pd.DataFrame]:
    if not symbols:
        return {}
    marks = ",".join("?" * len(symbols))
    df = _query(f"SELECT symbol, date, open, high, low, close, adj_close FROM yfinance_prices_daily "
                f"WHERE symbol IN ({marks}) AND date >= (SELECT max(date) FROM yfinance_prices_daily) "
                f"- INTERVAL {int(years)} YEAR ORDER BY date", list(symbols), db)
    df = df.dropna(subset=["open", "high", "low", "close", "adj_close"])
    return {s: adjusted(b).drop(columns=["adj_close", "deliv_qty"]) for s, b in _split(df, "symbol").items()}


def reference_lists() -> tuple[pd.DataFrame, list[str], list[str]]:
    """(Nifty 500 listing, Nifty Bank symbols, Nifty 50 symbols)."""
    listing = pd.read_csv(REFERENCE / "ind_nifty500list.csv")
    banks = list(pd.read_csv(REFERENCE / "ind_niftybanklist.csv")["Symbol"])
    nifty50 = list(pd.read_csv(REFERENCE / "ind_nifty50list.csv")["Symbol"])
    return listing, banks, nifty50


def stock_universe(choice: str, listing: pd.DataFrame, banks: list[str], nifty50: list[str],
                   available: list[str]) -> list[str]:
    """Symbols for a list name (STOCK_LISTS) or a sector index name (SECTORS), limited to those with data."""
    if choice == "Nifty 50":
        wanted = set(nifty50)
    elif choice == "Nifty Bank":
        wanted = set(banks)
    elif choice == "Nifty 500":
        wanted = set(listing["Symbol"])
    else:
        return stocks_for(choice, listing, banks, available)
    return sorted(wanted & set(available))


def scan(instruments: dict[str, pd.DataFrame], recent: int = 10, **params) -> pd.DataFrame:
    return divergence.scan(instruments, recent=recent, **params)


def latest_rsi(instruments: dict[str, pd.DataFrame], period: int = 14) -> pd.Series:
    out = {n: divergence.rsi(b["close"], period).iloc[-1] for n, b in instruments.items() if len(b) > period}
    return pd.Series(out, dtype=float).dropna()
