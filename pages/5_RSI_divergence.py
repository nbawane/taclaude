"""RSI divergence scanner: sector indices or stock lists, from the local DuckDB (no downloads)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import duckdb  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from niftyta.data.store import DEFAULT_DB  # noqa: E402
from niftyta.indicators import divergence  # noqa: E402
from niftyta.pipeline import divergence_scan as ds  # noqa: E402
from niftyta.reporting import divergence_chart  # noqa: E402

st.set_page_config(page_title="RSI divergence", layout="wide")


@st.cache_data(show_spinner=False)
def indices(names: tuple[str, ...]) -> dict[str, pd.DataFrame]:
    return ds.load_indices(list(names))


@st.cache_data(show_spinner=False)
def stocks(symbols: tuple[str, ...]) -> dict[str, pd.DataFrame]:
    return ds.load_stocks(list(symbols))


@st.cache_data(show_spinner=False)
def lists():
    listing, banks, nifty50 = ds.reference_lists()
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as conn:
        available = [r[0] for r in conn.execute("SELECT DISTINCT symbol FROM yfinance_prices_daily").fetchall()]
    return listing, banks, nifty50, available


listing, banks, nifty50, available = lists()
names_by_symbol = dict(zip(listing["Symbol"], listing["Company Name"]))

side = st.sidebar
what = side.radio("Scan", ["Sector indices", "Stocks"])
if what == "Sector indices":
    group = "Sector indices"
    data = indices(tuple(ds.SECTOR_INDICES))
else:
    group = side.selectbox("Stock list", list(ds.STOCK_LISTS) + [s for s in ds.SECTORS if s != "Nifty 500"],
                           help="A sector groups Nifty 500 stocks by their industry, as on the Top down page.")
    data = stocks(tuple(ds.stock_universe(group, listing, banks, nifty50, available)))

side.divider()
period = int(side.number_input("RSI period", 2, 50, 14))
lookback = int(side.number_input("Swing lookback (bars each side)", 2, 15, 5,
                                 help="A swing is the highest or lowest RSI within this many bars on both sides. "
                                      "Signals appear this many bars after the swing."))
recent = side.slider("Signals confirmed in the last N bars", 1, 60, 10)
types = side.multiselect("Types", list(divergence.TYPES), default=list(divergence.TYPES))
use_close = side.checkbox("Use closing prices for swings", value=False,
                          help="Off: lows and highs, as TradingView's built-in RSI divergence does.")
params = {"rsi_period": period, "left": lookback, "right": lookback, "price": "close" if use_close else "hl"}

st.title("RSI divergence")
st.caption("Regular divergence warns of a possible turn; hidden divergence suggests the trend continues. "
           "Swings are found on the RSI line, as in TradingView's built-in indicator. Not financial advice.")

if not data:
    st.warning("No price data for this choice.")
    st.stop()

with st.spinner(f"Scanning {len(data)} instruments..."):
    found = ds.scan(data, recent=recent, **params)
found = found[found["type"].isin(types)]
rsi_now = ds.latest_rsi(data, period)
last_bar = max(b.index.max() for b in data.values())


def label(name: str) -> str:
    return f"{name} - {names_by_symbol[name]}" if name in names_by_symbol else name


cols = st.columns(4)
cols[0].metric("Bullish signals", int((found["bias"] == "Bullish").sum()))
cols[1].metric("Bearish signals", int((found["bias"] == "Bearish").sum()))
if not rsi_now.empty:
    cols[2].metric("Lowest RSI", rsi_now.idxmin(), f"RSI {rsi_now.min():.1f}", delta_color="off")
    cols[3].metric("Highest RSI", rsi_now.idxmax(), f"RSI {rsi_now.max():.1f}", delta_color="off")
st.caption(f"{group}: {len(data)} instruments, data to {last_bar:%d %b %Y}. Refresh the data with "
           "scripts/sync_indices.py and scripts/fetch_yfinance_daily.py --refresh.")

st.subheader(f"Signals in the last {recent} bars")
if found.empty:
    st.info("No divergence confirmed in this window. Widen it with the slider in the sidebar.")
else:
    view = found.assign(**{c: found[c].dt.date for c in ("pivot1", "pivot2", "confirmed", "last_bar")})
    st.dataframe(view, hide_index=True, width="stretch", column_config={
        "name": "Name", "type": "Type", "bias": "Bias", "pivot1": "Swing 1", "pivot2": "Swing 2",
        "confirmed": "Confirmed", "last_bar": "Last bar",
        "price1": st.column_config.NumberColumn("Price 1", format="%.2f"),
        "price2": st.column_config.NumberColumn("Price 2", format="%.2f"),
        "rsi1": st.column_config.NumberColumn("RSI 1", format="%.1f"),
        "rsi2": st.column_config.NumberColumn("RSI 2", format="%.1f"),
        "rsi_now": st.column_config.NumberColumn("RSI now", format="%.1f"),
        "bars_ago": st.column_config.NumberColumn("Bars ago", help="Bars since the signal was confirmed"),
    })
    st.download_button("Download CSV", view.to_csv(index=False), file_name="rsi_divergence.csv", mime="text/csv")

st.subheader("Chart")
names = sorted(data)
first = found["name"].iloc[0] if not found.empty else names[0]
name = st.selectbox("Instrument", names, index=names.index(first), format_func=label, key=f"chart_{group}")
all_found = divergence.detect(data[name], **params)
all_found = all_found[all_found["type"].isin(types)]
divergence_chart.chart(data[name], all_found, title=label(name), rsi_period=period).load()
st.caption("Every divergence in the data is drawn. Green is bullish, red bearish; solid is regular, dashed hidden. "
           "Arrows mark the confirmation bar (R = regular, H = hidden).")

with st.expander("What the four types mean"):
    for kind in divergence.TYPES:
        st.markdown(f"**{kind}**: {divergence.MEANING[kind]}")
    st.markdown("A swing is only known after the lookback bars have passed, so signals never use future prices. "
                "Divergence is a warning, not an entry on its own: wait for price to confirm, for example a "
                "break of the latest swing high for a bullish signal.")
