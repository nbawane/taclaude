"""Sector RSI heatmap: which sector indices are strong on month, week and day, and which beat the Nifty 50."""
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import duckdb  # noqa: E402
import pandas as pd  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import streamlit as st  # noqa: E402
from plotly.subplots import make_subplots  # noqa: E402

from niftyta.analysis import transforms as T  # noqa: E402
from niftyta.data.store import DEFAULT_DB  # noqa: E402
from niftyta.pipeline import topdown  # noqa: E402

BENCHMARKS = ["Nifty 50", "Nifty 100", "Nifty 500", "Nifty Next 50"]
SECTORS = [s for s in topdown.SECTORS if s != "Nifty 500"]  # Nifty 500 is the whole market, not a sector
LOW, MID, HIGH = 20.0, 50.0, 80.0
RED, NEUTRAL, GREEN = (214, 69, 65), (245, 245, 245), (46, 160, 90)

st.set_page_config(page_title="Sector RSI heatmap", layout="wide")


@st.cache_data(show_spinner=False)
def index_close(name: str) -> pd.Series:
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as conn:
        df = conn.execute("SELECT date, close FROM index_daily WHERE index_name = ? AND close IS NOT NULL "
                          "ORDER BY date", [name]).df()
    return pd.Series(df["close"].to_numpy(), index=pd.to_datetime(df["date"]), name=name)


def cell_colour(v: float) -> str:
    """Diverging colour fixed on 20-80, neutral at 50."""
    if pd.isna(v):
        return "background-color: #eeeeee; color: #888888"
    t = (min(max(v, LOW), HIGH) - MID) / (HIGH - MID)
    end = GREEN if t > 0 else RED
    rgb = [round(n + (e - n) * abs(t)) for n, e in zip(NEUTRAL, end)]
    return f"background-color: rgb({rgb[0]},{rgb[1]},{rgb[2]}); color: #111111"


side = st.sidebar
side.header("Sector RSI heatmap")
benchmark = side.selectbox("Benchmark", BENCHMARKS)
period = int(side.number_input("RSI period", 2, 50, 14))
completed = side.checkbox("Completed weekly/monthly candles only", value=True,
                          help="Off: the week and month still forming are used, and marked with *.")
side.subheader("Score weights (normalised to 100%)")
weights = {k: side.number_input(f"{k.title() if k != 'ratio' else 'Ratio RSI'} %", 0.0, 100.0, v * 100, 5.0)
           for k, v in T.WEIGHTS.items()}
min_values = int(side.number_input("Minimum RSI values per timeframe", 1, 60, T.MIN_RSI_VALUES,
                                   help="A timeframe with fewer RSI values than this is left blank, because "
                                        "Wilder's smoothing is still dominated by its starting average."))
side.subheader("Pattern thresholds")
thresholds = {
    "strong": side.number_input("Strong RSI above", 50.0, 90.0, T.THRESHOLDS["strong"], 1.0),
    "weak": side.number_input("Weak RSI below", 10.0, 50.0, T.THRESHOLDS["weak"], 1.0),
    "ratio_mid": side.number_input("Ratio RSI line", 30.0, 70.0, T.THRESHOLDS["ratio_mid"], 1.0),
}
if sum(weights.values()) <= 0:
    st.error("The weights add up to zero. Give at least one a value above zero.")
    st.stop()

bench = index_close(benchmark)
closes = {s: index_close(s) for s in SECTORS}
if bench.empty:
    st.error(f"No data for {benchmark} in index_daily.")
    st.stop()
today = pd.Timestamp(date.today())
table = T.sector_table({k: v for k, v in closes.items() if not v.empty}, bench, period, weights, thresholds,
                       completed, today, min_values)
missing = [s for s, v in closes.items() if v.empty]

st.title("Sector RSI heatmap")
latest = bench.index.max()
st.caption(f"**Data as of {latest:%d %b %Y}** ({benchmark} last close). Ratio RSI = weekly RSI of sector / "
           f"{benchmark}; above {thresholds['ratio_mid']:.0f} means the sector is beating it. Score = weighted "
           f"average of the four RSIs, blank if any is missing. "
           + ("Only completed weeks and months are used." if completed else
              "**\\*** marks a value from a candle that is still forming."))

def history_chart(frames: dict, ratio_title: str):
    """Four stacked panels on ONE date axis. Weekly, monthly and ratio RSI are carried forward as steps onto the
    daily dates (a value is shown from the day its candle closed), so zooming, panning and the hover line move
    together and the hover shows all four values for the same day."""
    titles = {"monthly": "Monthly RSI", "weekly": "Weekly RSI", "daily": "Daily RSI", "ratio": ratio_title}
    days = frames["daily"].dropna(subset=["rsi"]).index
    fig = make_subplots(rows=4, cols=1, shared_xaxes=True, vertical_spacing=0.04,
                        subplot_titles=list(titles.values()))
    for row, (name, frame) in enumerate(frames.items(), start=1):
        f = frame.dropna(subset=["rsi"])
        line = f["rsi"].reindex(days.union(f.index)).ffill().reindex(days) if name != "daily" else f["rsi"]
        fig.add_trace(go.Scatter(x=line.index, y=line, mode="lines", name=titles[name], showlegend=False,
                                 line=dict(color="#2a6fbb", width=1.6, shape="hv" if name != "daily" else "linear"),
                                 hovertemplate="%{y:.1f}<extra>" + titles[name] + "</extra>"), row=row, col=1)
        open_bars = f[f["forming"]]
        if not open_bars.empty:
            fig.add_trace(go.Scatter(x=open_bars.index, y=open_bars["rsi"], mode="markers", showlegend=False,
                                     marker=dict(symbol="circle-open", size=10, color="#d9822b"),
                                     hovertemplate="%{y:.1f} (forming)<extra></extra>"), row=row, col=1)
        for level, dash in ((40, "dot"), (50, "dash"), (60, "dot")):
            fig.add_hline(y=level, line=dict(color="#888888", width=1, dash=dash), row=row, col=1)
        fig.update_yaxes(range=[0, 100], row=row, col=1)
    if len(days):
        fig.update_xaxes(range=[days.max() - pd.DateOffset(years=5), days.max() + pd.Timedelta(days=5)])
    fig.update_xaxes(showspikes=True, spikemode="across", spikesnap="cursor", spikethickness=1,
                     spikecolor="#999999", spikedash="dot")
    fig.update_layout(height=900, hovermode="x unified", margin=dict(l=40, r=20, t=40, b=30))
    return fig


def data_notes(tab: pd.DataFrame, name_col: str = "Sector") -> list[str]:
    out = []
    for _, r in tab.iterrows():
        notes = []
        if r["monthly_bars"] < min_values:
            notes.append(f"only {r['monthly_bars']} monthly RSI values (needs {min_values}): the index or stock is "
                         "too new, so it is left blank rather than shown unreliable")
        if pd.notna(r["data_to"]) and r["data_to"] < latest:
            notes.append(f"data stops at {r['data_to']:%d %b %Y}")
        if r["Pattern"] == "Insufficient data" and not notes:
            notes.append("an RSI is missing")
        if notes:
            out.append(f"**{r[name_col]}**: " + "; ".join(notes))
    return out


def heat_table(tab: pd.DataFrame, first_col: str, rename: dict | None = None):
    cols = ["Monthly", "Weekly", "Daily", "Ratio RSI", "Score"]
    show = tab[[first_col, *cols, "Pattern"]].copy()
    flags = {"Monthly": "monthly_forming", "Weekly": "weekly_forming", "Ratio RSI": "ratio_forming"}
    for col in cols:
        flag = tab[flags[col]] if col in flags and not completed else pd.Series(False, index=tab.index)
        show[col] = [("" if pd.isna(v) else f"{v:.1f}" + ("*" if f else "")) for v, f in zip(tab[col], flag)]
    st_df = pd.DataFrame("", index=show.index, columns=show.columns)
    st_df[cols] = tab[cols].map(cell_colour)
    return show.style.apply(lambda _: st_df, axis=None).hide(axis="index"), len(show)


styled, n_rows = heat_table(table, "Sector")
st.dataframe(styled, width="stretch", height=38 * (n_rows + 1) + 3, hide_index=True)

problems = data_notes(table)
problems += [f"**{s}**: no data in index_daily" for s in missing]
if problems:
    with st.expander(f"{len(problems)} sector(s) with missing or insufficient data"):
        st.markdown("\n\n".join(problems))

choice = st.selectbox("Sector", [s for s in SECTORS if s not in missing], index=0, key="sector_pick")
with st.expander(f"RSI history: {choice} (monthly, weekly, daily, ratio on one timeline)"):
    st.plotly_chart(history_chart(T.timeframe_rsis(closes[choice], bench, period, completed, today),
                                  f"Ratio RSI (weekly, vs {benchmark})"), width="stretch")

# ---- zoom in: the stocks grouped under the chosen sector ---------------------------------------------------------
st.divider()
st.subheader(f"Zoom in: stocks under {choice}")


@st.cache_data(show_spinner=False)
def stock_lists():
    listing = pd.read_csv(ROOT / "data" / "reference" / "ind_nifty500list.csv")
    banks = list(pd.read_csv(ROOT / "data" / "reference" / "ind_niftybanklist.csv")["Symbol"])
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as conn:
        available = list(conn.execute("SELECT DISTINCT symbol FROM yfinance_prices_daily").df()["symbol"])
    return listing, banks, available


@st.cache_data(show_spinner=False)
def stock_closes(symbols: tuple[str, ...]) -> dict[str, pd.Series]:
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as conn:
        df = conn.execute("SELECT symbol, date, close FROM yfinance_prices_daily WHERE symbol IN "
                          f"({','.join('?' * len(symbols))}) AND close IS NOT NULL ORDER BY symbol, date",
                          list(symbols)).df()
    df["date"] = pd.to_datetime(df["date"])
    return {sym: g.set_index("date")["close"] for sym, g in df.groupby("symbol")}


listing, banks, available = stock_lists()
symbols = topdown.stocks_for(choice, listing, banks, available)
vs = st.radio("Stock ratio RSI is measured against", [benchmark, choice], horizontal=True,
              help="Benchmark: is the stock beating the market? Sector index: is it beating its own sector?")
if not symbols:
    st.info(f"No stocks are grouped under {choice}.")
else:
    ref = bench if vs == benchmark else closes[choice]
    sc = stock_closes(tuple(symbols))
    names = dict(zip(listing["Symbol"], listing["Company Name"]))
    stock_tab = T.sector_table(sc, ref, period, weights, thresholds, completed, today, min_values)
    stock_tab.insert(1, "Company", stock_tab["Sector"].map(names).fillna(""))
    stock_tab = stock_tab.rename(columns={"Sector": "Stock"})
    styled_stocks, n = heat_table(stock_tab, "Stock")
    st.caption(f"{len(symbols)} stocks, grouped by the industry in the Nifty 500 list (not the index's official "
               f"members). Same columns and colours as above; ratio RSI is vs **{vs}**. Prices are Yahoo's, "
               f"split-adjusted only so they compare with the price-return index.")
    st.dataframe(styled_stocks.format(None), width="stretch", height=min(38 * (n + 1) + 3, 800), hide_index=True)
    notes = data_notes(stock_tab, "Stock")
    if notes:
        with st.expander(f"{len(notes)} stock(s) with missing or insufficient data"):
            st.markdown("\n\n".join(notes))
    with st.expander("RSI history of one stock (monthly, weekly, daily, ratio on one timeline)"):
        pick = st.selectbox("Stock", list(stock_tab["Stock"]), format_func=lambda x: f"{x} - {names.get(x, x)}")
        st.plotly_chart(history_chart(T.timeframe_rsis(sc[pick], ref, period, completed, today),
                                      f"Ratio RSI (weekly, vs {vs})"), width="stretch")

st.caption("Guide lines at 40, 50 and 60. Orange rings mark candles that are still forming. Index prices are "
           "price-return (no dividends). Not financial advice.")
