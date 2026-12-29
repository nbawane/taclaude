"""The same test layout for every strategy in src/niftyta/strategies/."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import duckdb  # noqa: E402
import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import streamlit as st  # noqa: E402

from niftyta.backtest.portfolio import PortfolioConfig  # noqa: E402
from niftyta.data.store import DEFAULT_DB  # noqa: E402
from niftyta.pipeline import tester  # noqa: E402
from niftyta.reporting.charts import equity_figure  # noqa: E402
from niftyta.reporting import mtf_chart  # noqa: E402
from niftyta.reporting.lw_chart import price_chart  # noqa: E402
from niftyta.strategies import all_strategies  # noqa: E402
from niftyta.universe import bucket_symbols  # noqa: E402

ONE, ALL = "One stock", "All stocks (shared account)"
INDICES = ("Nifty 50", "Nifty Bank", "Nifty 500")     # can be tested like a stock
FUTURES = "NSE:NIFTY1!"                         # continuous front-month future; listed first, so it is the default

st.set_page_config(page_title="Strategy tester", layout="wide")


def query(sql: str, params: list | None = None) -> pd.DataFrame:
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as conn:
        return conn.execute(sql, params or []).df()


@st.cache_data(show_spinner=False)
def prices() -> dict[str, pd.DataFrame]:
    df = query("SELECT * FROM yfinance_prices_daily ORDER BY symbol, date")
    df["date"] = pd.to_datetime(df["date"])
    return {s: d.set_index("date").dropna(subset=["open", "high", "low", "close", "adj_close"])
            for s, d in df.groupby("symbol")}


@st.cache_data(show_spinner=False)
def index_bars() -> dict[str, pd.DataFrame]:
    """NSE index bars in the same shape as the stock bars (an index has nothing to adjust)."""
    df = query("SELECT index_name, date, open, high, low, close, close AS adj_close, volume FROM index_daily "
               f"WHERE index_name IN ({', '.join('?' * len(INDICES))}) ORDER BY date", list(INDICES))
    df["date"] = pd.to_datetime(df["date"])
    found = {n: d.drop(columns="index_name").set_index("date").dropna(subset=["open", "high", "low", "close"])
             for n, d in df.groupby("index_name")}
    return {n: found[n] for n in INDICES if n in found}


@st.cache_data(show_spinner=False)
def futures_bars() -> dict[str, pd.DataFrame]:
    df = query("SELECT date, open, high, low, close, close AS adj_close, volume FROM nse_futures_daily "
               "WHERE symbol = ? ORDER BY date", [FUTURES])
    df["date"] = pd.to_datetime(df["date"])
    return {FUTURES: df.set_index("date")} if len(df) else {}


def other_bars() -> dict[str, pd.DataFrame]:
    """Everything testable that is not a share: the future first, then the indices."""
    return {**futures_bars(), **index_bars()}


@st.cache_data(show_spinner="Calculating signals...", max_entries=6)
def frames_for(key: str, params: tuple, symbols: tuple) -> dict[str, pd.DataFrame]:
    s = all_strategies()[key]
    bars = {**prices(), **other_bars()}
    return {x: tester.prepare(s, bars[x], dict(params)) for x in symbols}


@st.cache_data(show_spinner="Testing every stock...", max_entries=6)
def every_stock(key: str, params: tuple, cfg: PortfolioConfig, start, end) -> pd.DataFrame:
    strategy = all_strategies()[key]
    frames = frames_for(key, params, tuple(prices()))
    rows = []
    for symbol, f in frames.items():
        ready = tester.first_ready({symbol: f})
        if ready is None or len(f.loc[max(ready, start):end]) < 250:
            continue
        a = max(ready, start)
        _, m = tester.run({symbol: f}, cfg, a, end, strategy, dict(params))
        rows.append({"symbol": symbol, "total_return": m["total_return"], "cagr": m["cagr"],
                     "max_drawdown": m["max_drawdown"], "win_rate": m["win_rate"], "trades": m["trades"]})
    return pd.DataFrame(rows)


def percent(df: pd.DataFrame):
    cols = [c for c in df.select_dtypes("number").columns
            if any(k in c for k in ("cagr", "drawdown", "return", "win_rate"))]
    return df.style.format({c: "{:.1%}" for c in cols}, na_rep="-", precision=2)


# ---------- sidebar ----------
strategies = {k: s for k, s in all_strategies().items() if s.in_tester}
side = st.sidebar
key = side.selectbox("Strategy", list(strategies), format_func=lambda k: strategies[k].name)
strategy = strategies[key]
own = strategy.execute is not None     # has its own entry orders and exits
mode = side.radio("Test on", [ONE] if own else [ONE, ALL])
names = list(prices())                              # stocks only: used for the all-stock tests
if mode == ALL:
    bucket = set(bucket_symbols())
    pick = side.radio("Stocks", ["bucket", "all"], format_func={
        "bucket": f"Backtest bucket ({len(bucket)}: clean data since 2017)", "all": "All stored stocks"}.get)
    if pick == "bucket":
        names = [n for n in names if n in bucket]
symbol = side.selectbox("Future, index or stock", list(other_bars()) + names) if mode == ONE else None
is_index, is_future = symbol in INDICES, symbol == FUTURES

side.subheader("Strategy settings")
params = {}
for p in strategy.params:
    if p.choices:
        labels = dict(p.choices)
        params[p.name] = side.selectbox(p.label, list(labels), list(labels).index(p.default),
                                        format_func=labels.get, key=f"{key}_{p.name}")
        continue
    cast = int if isinstance(p.default, int) else float
    params[p.name] = side.number_input(p.label, cast(p.minimum), cast(p.maximum), cast(p.default),
                                       key=f"{key}_{p.name}")
params_key = tuple(sorted(params.items()))

side.subheader("Trade management")
one = mode == ONE
k = "one" if one else "all"
cash = side.number_input("Capital (INR)", 10_000, 100_000_000, 1_000_000 if is_index or is_future else 100_000, step=10_000,
                         key=f"cash_{is_index or is_future}")
if own:
    side.caption("This strategy sets its own entry, stoploss and exit, and invests all capital in each trade.")
    cfg = PortfolioConfig(max_positions=1, max_position_pct=1.0, initial_cash=float(cash))
else:
    stops = {"none": "No stoploss", "atr": "ATR multiple", "swing": "Recent 10-day low"}
    stop = side.selectbox("Stoploss", list(stops), index=0 if one else 1, format_func=stops.get, key=f"stop_{k}")
    stop_atr = side.number_input("ATR multiple", 0.5, 10.0, 2.0, 0.5) if stop == "atr" else 2.0
    exits = {"sma": "Strategy's sell signal", "target": "Target (multiple of risk)",
             "half_trail": "Half at target, then trail", "atr_trail": "Trailing stop (ATR)"}
    if strategy.key == "sma_mtf":
        exits["weekly"] = "Close below weekly SMA"
    if stop == "none":   # targets are measured in units of the stop distance
        exits = {x: v for x, v in exits.items() if x not in ("target", "half_trail")}
    exit_ = side.selectbox("Exit", list(exits), format_func=exits.get)
    target_r = side.number_input("Target (times risk)", 0.5, 10.0, 3.0, 0.5) if exit_ in ("target", "half_trail") else 3.0
    trail = side.number_input("Trail (ATR multiple)", 0.5, 10.0, 3.0, 0.5) if exit_ in ("atr_trail", "half_trail") else 3.0
    risk = side.number_input("Risk per trade (%)", 0.1, 10.0, 1.0, 0.25, key=f"risk_{k}") / 100 if stop != "none" else 0.01
    positions = 1 if one else side.number_input("Maximum positions", 1, 50, 5)
    max_pct = side.number_input("Maximum in one stock (%)", 1, 100, 100 if one else 25 if stop != "none" else 20,
                                key=f"max_{k}") / 100
    cfg = PortfolioConfig(risk_pct=risk, max_positions=int(positions), max_position_pct=max_pct, stop=stop,
                          stop_atr=stop_atr, exit=exit_, target_r=target_r, trail_atr=trail, initial_cash=float(cash))

frames = frames_for(key, params_key, (symbol,) if one else tuple(names))
ready = tester.first_ready(frames)
last_date = max(f.index.max() for f in frames.values())
st.title(f"Strategy tester: {strategy.name}")
st.caption(strategy.rules + " Orders fill at the next open, with costs and slippage.")
if is_index:
    st.info(f"{symbol} is an index and cannot be bought directly. This test trades whole units at the index level "
            "with share delivery costs. Real trades would use an ETF or futures, so results would differ. "
            f"Index data runs to {last_date:%d %b %Y}.")
if is_future:
    st.info(f"{symbol}: this shows how the signals behave on the futures price, not real futures profit or loss. It "
            "buys whole units with cash, with share delivery costs: no lot size, margin, futures charges or "
            "rollover, and the monthly contracts are joined without adjustment. "
            f"Data runs to {last_date:%d %b %Y}.")
if ready is None:
    st.warning("Not enough history for these settings.")
    st.stop()
last = max(f.index.max() for f in frames.values())
default_start = max(ready, pd.Timestamp("2018-07-01")) if not one else ready
default_start = min(default_start, last)
dates = side.date_input("Date range", (default_start.date(), last.date()), min_value=ready.date(),
                        max_value=last.date(), key=f"dates_{key}_{k}_{symbol}_{params_key}")
if len(dates) != 2:
    st.info("Choose both a start and an end date.")
    st.stop()
start, end = pd.Timestamp(dates[0]), pd.Timestamp(dates[1])
out = tester.run(frames, cfg, start, end, strategy, params)
if out is None:
    st.warning("The date range is too short.")
    st.stop()
result, m = out

# ---------- 1. summary ----------
st.header("1. Summary")
cols = st.columns(6)
cols[0].metric("Total profit", f"{m['total_return']:+.1%}")
cols[1].metric("Yearly return", f"{m['cagr']:+.1%}")
cols[2].metric("Worst fall", f"{m['max_drawdown']:.1%}")
cols[3].metric("Win rate", "-" if pd.isna(m["win_rate"]) else f"{m['win_rate']:.1%}")
cols[4].metric("Profit factor", "-" if pd.isna(m["profit_factor"]) else f"{m['profit_factor']:.2f}")
cols[5].metric("Closed trades", f"{m['trades']}")
st.caption(f"{start:%d %b %Y} to {end:%d %b %Y}: INR {cash:,.0f} became INR {result.equity.iloc[-1]:,.0f}, after "
           f"costs. Average share of the account invested: {m['exposure']:.0%}.")

# ---------- 2. price chart ----------
st.header("2. Price chart")
trades = result.trades
open_now = {p["symbol"]: p for p in result.open_positions}
if not one:
    traded = sorted(set(trades["symbol"] if len(trades) else []) | set(open_now))
    symbol = st.selectbox("Stock to show", traded) if traded else None
if symbol is None:
    st.info("No trades to show.")
else:
    f = frames[symbol].loc[start:end]
    t = trades[trades.symbol == symbol] if len(trades) else trades
    held = open_now.get(symbol)
    st.caption("Scroll to zoom, drag to move. Green arrow = buy, red arrow = sell with the trade's return. Dashed "
               "lines = stop and target at entry; trailing moves are not drawn.")
    open_trade = (held["entry_date"], held["entry_price"]) if held else None
    levels = own or cfg.stop != "none"
    notes = strategy.annotate(frames[symbol].loc[:end], params, result) if strategy.annotate else None
    focus = None
    if notes is not None and len(notes["signals"]):
        st.caption(notes.get("legend") or
                   "Background: light green = monthly and weekly RSI above 60; darker green = also a daily "
                   "pullback holding 40. Blue dot = the pullback's RSI low. Square above a candle = a signal "
                   "(green = traded, grey = skipped, with the reason in the table below). RSI lines turn green "
                   "above 60. Hover on a day for the checklist under the daily chart's header.")
        sig = notes["signals"]
        labels = ["(latest data)"] + [f"{r.date:%d %b %Y}: " + (f"{r.setup}, " if hasattr(r, "setup") else "")
                                      + r.status + (f", {r.R:+.2f}R" if pd.notna(r.R) else "")
                                      for r in sig.itertuples()]
        a, b = st.columns([3, 2])
        pick = a.selectbox("Show a signal on the charts", range(len(labels)), format_func=labels.__getitem__,
                           key=f"focus_{key}_{symbol}")
        replay_from = b.checkbox("Start a replay the day before it", key=f"focus_replay_{key}_{symbol}")
        if pick:
            focus = {"date": sig["date"].iloc[pick - 1], "replay": replay_from}
    if strategy.timeframes:
        st.caption("Replay (above the charts) hides everything after a chosen day and steps forward one day at a "
                   "time, with weeks and months rebuilt as they formed. Keys: arrows to step, space to play.")
        st.caption("One chart per timeframe. Hover on any chart to mark the same time on all of them. Month and week "
                   "include the unfinished candle (fainter), as TradingView does. The rules use completed candles only; "
                   "the daily header shows the values they used that day.")
        mtf_chart.show(strategy, frames[symbol].loc[:end], params, t, open_trade, levels, symbol, notes, focus)
    else:
        price_chart(f, f, t, open_trade, title=symbol, visible_years=2, levels=levels, height=720,
                    overlays=[(x.column, x.label, x.color) for x in strategy.overlays],
                    panel=[(x.column, x.label, x.color) for x in strategy.panel], rsi=strategy.rsi_panel).load()

# ---------- 3. equity ----------
st.header("3. Account value and drawdown")
st.plotly_chart(equity_figure({"Strategy": result.equity}), width="stretch")

# ---------- 4. checks ----------
st.header("4. Honesty checks")
periods = tester.by_period(frames, cfg, {}, start, end, strategy, params)
for text in tester.warnings(m, periods, {}):
    st.warning(text)
st.dataframe(percent(periods), width="stretch", hide_index=True)
st.caption("Each period starts fresh. Trying many settings and keeping the best overfits past data. All-stock tests "
           "use today's Nifty 500 list (survivorship bias). Yahoo prices are unverified. Tax is ignored. "
           "Not financial advice.")

# ---------- 5. trades ----------
st.header("5. Trades")
shown = trades if len(trades) else pd.DataFrame()
if shown.empty:
    st.info("No closed trades.")
else:
    shown = shown.assign(reason=shown["reason"].replace("close below daily SMA", "strategy sell signal"))
    shown = shown.round({"entry_price": 2, "exit_price": 2, "stop": 2, "target": 2, "pnl": 0, "R": 2, "costs": 2})
    shown = shown.replace([float("inf"), float("-inf")], float("nan"))
    st.dataframe(percent(shown), width="stretch", hide_index=True)
    st.download_button("Download trades (CSV)", shown.to_csv(index=False), f"{key}_trades.csv")
if one and strategy.annotate and symbol is not None:
    sig = strategy.annotate(frames[symbol].loc[:end], params, result)["signals"]
    st.subheader("Signals")
    if sig.empty:
        st.info("No signal in this range.")
    else:
        sig = sig[pd.to_datetime(sig["date"]) >= start]
        st.write(f"{len(sig)} signals: " + ", ".join(f"{n} {k}" for k, n in
                                                    sig["status"].str.split(":").str[0].value_counts().items()) + ".")
        st.dataframe(sig.style.format({"return": "{:+.1%}", "R": "{:+.2f}"}, na_rep="-"), width="stretch",
                     hide_index=True)
        st.download_button("Download signals (CSV)", sig.to_csv(index=False), f"{key}_{symbol}_signals.csv")
if result.open_positions:
    st.write("Still open at the end (counted in the account value):")
    st.dataframe(pd.DataFrame(result.open_positions).replace([float("-inf")], float("nan")), width="stretch",
                 hide_index=True)

# ---------- 6. all stocks ----------
st.header("6. Stock by stock")
st.write("Each stock on its own account, all-in, with the same strategy, stoploss and exit.")
if st.toggle("Run on every stock (takes a while)"):
    solo = PortfolioConfig(**{**cfg.__dict__, "max_positions": 1, "max_position_pct": 1.0})
    table = every_stock(key, params_key, solo, start, end)
    if table.empty:
        st.info("No stock has enough history in this range.")
    else:
        profit = table["total_return"]
        st.write(f"{len(table)} stocks. Median total profit {profit.median():+.1%}, median yearly return "
                 f"{table['cagr'].median():+.1%}. {(profit > 0).mean():.0%} of stocks made a profit.")
        fig = px.histogram(table.assign(profit=profit * 100), x="profit", nbins=60,
                           labels={"profit": "Total profit %"})
        fig.update_layout(height=450, yaxis_title="Stocks")
        st.plotly_chart(fig, width="stretch")
        st.dataframe(percent(table), width="stretch", hide_index=True)
