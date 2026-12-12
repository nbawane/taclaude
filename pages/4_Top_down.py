"""Top-down view: Nifty, then a sector index, then a stock, on month, week and day charts."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import duckdb  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from niftyta.data.store import DEFAULT_DB  # noqa: E402
from niftyta.pipeline import topdown  # noqa: E402
from niftyta.pipeline.mtf_sma_run import adjusted  # noqa: E402
from niftyta.reporting import mtf_chart, topdown_chart  # noqa: E402

FUTURES, INDEX = "NSE:NIFTY1!", "Nifty 50"
REFERENCE = ROOT / "data" / "reference"

st.set_page_config(page_title="Top down", layout="wide")


def query(sql: str, params: list | None = None) -> pd.DataFrame:
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as conn:
        df = conn.execute(sql, params or []).df()
    if "date" in df:
        df["date"] = pd.to_datetime(df["date"])
    return df


@st.cache_data(show_spinner=False)
def market_bars(name: str) -> pd.DataFrame:
    if name == FUTURES:
        sql = "SELECT date, open, high, low, close, volume FROM nse_futures_daily WHERE symbol = ? ORDER BY date"
    else:
        sql = "SELECT date, open, high, low, close, volume FROM index_daily WHERE index_name = ? ORDER BY date"
    return query(sql, [name]).set_index("date")


@st.cache_data(show_spinner=False)
def stock_bars(symbol: str) -> pd.DataFrame:
    df = query("SELECT * FROM yfinance_prices_daily WHERE symbol = ? ORDER BY date", [symbol])
    return adjusted(df.set_index("date").dropna(subset=["open", "high", "low", "close", "adj_close"]))


@st.cache_data(show_spinner=False)
def lists() -> tuple[pd.DataFrame, list[str], list[str]]:
    listing = pd.read_csv(REFERENCE / "ind_nifty500list.csv")
    banks = list(pd.read_csv(REFERENCE / "ind_niftybanklist.csv")["Symbol"])
    available = list(query("SELECT DISTINCT symbol FROM yfinance_prices_daily ORDER BY symbol")["symbol"])
    return listing, banks, available


listing, banks, available = lists()
side = st.sidebar
market = side.selectbox("1. Market", [FUTURES, INDEX])
sector = side.selectbox("2. Sector", list(topdown.SECTORS))
every = side.checkbox("List every stock, not only this sector's")
choices = available if every else topdown.stocks_for(sector, listing, banks, available)
if not choices:
    st.warning(f"No stock is grouped under {sector}. Tick the box in the sidebar to list every stock.")
    st.stop()
names_by_symbol = dict(zip(listing["Symbol"], listing["Company Name"]))
stock = side.selectbox(f"3. Stock ({len(choices)})", choices,
                       format_func=lambda s: f"{s} - {names_by_symbol.get(s, s)}", key=f"stock_{sector}_{every}")
period = side.number_input("RSI period", 2, 50, 14)
layout = side.radio("Chart layout", list(topdown_chart.LAYOUTS), format_func=topdown_chart.LAYOUTS.get)

st.title("Top down: market, sector, stock")
st.caption("Hover on any chart to mark the same date on all nine. Scrolling or zooming a chart moves the other "
           "charts of that timeframe with it. Unfinished weeks and months are fainter. **Replay** (above the charts) "
           "hides everything after a chosen day and steps forward one day at a time; keys: right and left arrow to "
           "step, space to play or pause.")

mtf_chart.help_panel()

names = [market, sector, stock]
bars = [market_bars(market), market_bars(sector), stock_bars(stock)]
if any(b.dropna(subset=["open", "high", "low", "close"]).empty for b in bars):
    st.warning("One of these has no candle data. Choose another.")
    st.stop()
instruments = [topdown.views(b, int(period)) for b in bars]
first = [v["1D"].index.min() for v in instruments]
last = [v["1D"].index.max() for v in instruments]
st.caption(" | ".join(f"**{n}**: {a:%b %Y} to {b:%d %b %Y}" for n, a, b in zip(names, first, last)))
if min(last) < max(last):
    st.warning("The data does not end on the same day: "
               + ", ".join(f"{n} stops at {b:%d %b}" for n, b in zip(names, last) if b < max(last))
               + ". Compare the latest candles with care.")
short = [n for n, v in zip(names, instruments) if v["1M"]["rsi"].count() < 24]
if short:
    st.warning(f"Short history for {', '.join(short)}: the monthly RSI is missing or unreliable.")

steps = [topdown.replay_steps(b, v, int(period)) for b, v in zip(bars, instruments)]
panes = topdown_chart.panes(names, topdown.align(instruments), last, steps)
st.iframe(topdown_chart.html(panes, layout), height=topdown_chart.height())
st.caption("Stocks are grouped under sectors by the industry shown in the Nifty 500 list, not by each index's "
           "official members; the three bank indices all list the Nifty Bank stocks. Stock prices are Yahoo's, "
           "adjusted for splits and dividends, so they can differ from TradingView. Not financial advice.")
