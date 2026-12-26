import duckdb
import numpy as np
import pandas as pd
import pytest

from niftyta.data.store import DEFAULT_DB
from niftyta.indicators import divergence as dv
from niftyta.pipeline import divergence_scan as ds
from niftyta.reporting import divergence_chart


def frame(low, high=None, close=None):
    low = np.asarray(low, float)
    high = low + 2 if high is None else np.asarray(high, float)
    close = (low + high) / 2 if close is None else np.asarray(close, float)
    idx = pd.bdate_range("2025-01-01", periods=len(low))
    return pd.DataFrame({"open": close, "high": high, "low": low, "close": close}, index=idx)


def two_swings(kind, p1=10, p2=30, n=45):
    """Bars and an RSI with two swings (lows for bullish kinds, highs for bearish) at p1 and p2."""
    low, rsi = np.full(n, 100.0), np.full(n, 50.0)
    high = low + 2
    if "bullish" in kind:
        regular = kind == dv.REGULAR_BULLISH
        rsi[p1], rsi[p2] = (25, 35) if regular else (35, 25)
        low[p1], low[p2] = (90, 85) if regular else (85, 90)
    else:
        regular = kind == dv.REGULAR_BEARISH
        rsi[p1], rsi[p2] = (80, 70) if regular else (70, 80)
        high[p1], high[p2] = (110, 115) if regular else (115, 110)
    bars = frame(low, high)
    return bars, pd.Series(rsi, index=bars.index)


# --- pivots ---
def test_pivots_are_strict_and_never_in_the_last_right_bars():
    x = [1, 2, 3, 9, 3, 2, 1, 0, -5, 0, 1, 2, 3, 20, 1]
    highs, lows = dv.pivots(x, 2, 2)
    assert list(highs) == [3] and list(lows) == [8]        # 20 at position 13 has only one bar after it
    assert list(dv.pivots([1, 2, 5, 5, 2, 1, 0], 2, 2)[0]) == []   # a flat top is not a pivot


def test_pivots_skip_windows_with_nan():
    x = [np.nan] * 3 + [1, 2, 9, 2, 1, 0, 1]
    assert list(dv.pivots(x, 2, 2)[0]) == [5]


# --- detection ---
@pytest.mark.parametrize("kind", dv.TYPES)
def test_each_type_is_found_on_its_swings(kind):
    bars, rsi = two_swings(kind)
    out = dv.detect(bars, rsi_values=rsi)
    assert list(out["type"]) == [kind]
    row = out.iloc[0]
    assert row["pivot1"] == bars.index[10] and row["pivot2"] == bars.index[30]
    assert row["confirmed"] == bars.index[35]                 # known only `right` bars later
    assert row["bars_ago"] == len(bars) - 1 - 35
    assert row["bias"] == ("Bullish" if "bullish" in kind else "Bearish")
    assert row["price1"] == (bars["low"] if "bullish" in kind else bars["high"]).iloc[10]


def test_no_signal_when_price_and_rsi_agree():
    bars, rsi = two_swings(dv.REGULAR_BULLISH)
    rsi.iloc[30] = 20                                         # RSI also makes a lower low
    assert dv.detect(bars, rsi_values=rsi).empty


def test_range_counts_one_bar_fewer_than_the_gap_like_pine():
    # gap 6 -> Pine's barssince(plFound[1]) is 5: inside range_lower=5; gap 5 is outside.
    for gap, expected in ((6, 1), (5, 0)):
        bars, rsi = two_swings(dv.REGULAR_BULLISH, p1=10, p2=10 + gap, n=40)
        assert len(dv.detect(bars, rsi_values=rsi, left=2, right=2)) == expected
    bars, rsi = two_swings(dv.REGULAR_BULLISH, p1=10, p2=80, n=100)   # 69 bars between: over 60
    assert dv.detect(bars, rsi_values=rsi).empty
    assert len(dv.detect(bars, rsi_values=rsi, range_upper=70)) == 1


def test_close_mode_uses_closes_not_lows():
    bars, rsi = two_swings(dv.REGULAR_BULLISH)
    bars["close"] = 100.0                                     # closes flat: no lower low in close
    assert len(dv.detect(bars, rsi_values=rsi)) == 1
    assert dv.detect(bars, rsi_values=rsi, price="close").empty


def test_detect_on_real_rsi_finds_regular_bullish():
    close = np.concatenate([100 + np.sin(np.arange(20)), np.linspace(100, 80, 15),
                            np.linspace(80, 92, 11)[1:], np.linspace(92, 78, 26)[1:], np.linspace(78, 90, 16)[1:]])
    out = dv.detect(frame(close - 0.5, close + 0.5, close))
    assert (out["type"] == dv.REGULAR_BULLISH).any()


def test_short_or_missing_input_is_empty():
    assert dv.detect(None).empty
    assert dv.detect(frame(np.full(10, 100.0))).empty
    assert list(dv.detect(frame(np.full(80, 100.0))).columns) == dv.COLUMNS


def test_signals_never_change_when_later_bars_arrive():
    rng = np.random.default_rng(3)
    close = 100 + np.cumsum(rng.normal(0, 1, 400))
    bars = frame(close - 1, close + 1, close)
    full = dv.detect(bars)
    cut = bars.index[250]
    early = dv.detect(bars.loc[:cut])
    later = full[full["confirmed"] <= cut].drop(columns="bars_ago").reset_index(drop=True)
    pd.testing.assert_frame_equal(early.drop(columns="bars_ago"), later, check_dtype=False)


# --- scan ---
def test_scan_keeps_recent_signals_and_adds_name_and_rsi():
    bars, _ = two_swings(dv.REGULAR_BULLISH)
    close = np.concatenate([100 + np.sin(np.arange(20)), np.linspace(100, 80, 15),
                            np.linspace(80, 92, 11)[1:], np.linspace(92, 78, 26)[1:], np.linspace(78, 90, 16)[1:]])
    data = {"A": frame(close - 0.5, close + 0.5, close), "Empty": bars.iloc[:0]}
    out = dv.scan(data, recent=1000)
    assert set(out["name"]) == {"A"} and {"rsi_now", "last_bar"} <= set(out.columns)
    assert dv.scan(data, recent=-1).empty
    assert dv.scan({}).empty


def test_stock_universe_lists_and_sectors():
    listing = pd.DataFrame({"Symbol": ["AAA", "BBB", "CCC"],
                            "Industry": ["Information Technology", "Realty", "Information Technology"]})
    avail = ["AAA", "BBB"]
    assert ds.stock_universe("Nifty 500", listing, [], [], avail) == ["AAA", "BBB"]
    assert ds.stock_universe("Nifty 50", listing, [], ["BBB", "ZZZ"], avail) == ["BBB"]
    assert ds.stock_universe("Nifty Bank", listing, ["AAA"], [], avail) == ["AAA"]
    assert ds.stock_universe("Nifty IT", listing, [], [], avail) == ["AAA"]


def test_load_from_a_small_database(tmp_path):
    db = tmp_path / "t.duckdb"
    d = pd.bdate_range("2024-01-01", periods=5)
    with duckdb.connect(str(db)) as conn:
        conn.execute("CREATE TABLE index_daily (index_name VARCHAR, date DATE, open DOUBLE, high DOUBLE, "
                     "low DOUBLE, close DOUBLE)")
        conn.execute("CREATE TABLE yfinance_prices_daily (symbol VARCHAR, date DATE, open DOUBLE, high DOUBLE, "
                     "low DOUBLE, close DOUBLE, adj_close DOUBLE, volume DOUBLE)")
        for i, day in enumerate(d):
            conn.execute("INSERT INTO index_daily VALUES ('Nifty IT', ?, 1, 2, 0.5, ?)", [day.date(), 1 + i])
            conn.execute("INSERT INTO yfinance_prices_daily VALUES ('AAA', ?, 10, 12, 8, 10, 5, 100)", [day.date()])
    idx = ds.load_indices(["Nifty IT", "Missing"], db=db)
    assert list(idx) == ["Nifty IT"] and list(idx["Nifty IT"]["close"]) == [1, 2, 3, 4, 5]
    stk = ds.load_stocks(["AAA"], db=db)["AAA"]
    assert stk["close"].iloc[0] == 5 and stk["high"].iloc[0] == 6     # scaled by adj_close / close


# --- chart ---
def test_chart_markers_are_sorted_and_labelled():
    found = []
    for kind in (dv.HIDDEN_BEARISH, dv.REGULAR_BULLISH):
        bars, rsi = two_swings(kind, p2=30 if kind == dv.REGULAR_BULLISH else 28)
        found.append(dv.detect(bars, rsi_values=rsi))
    found = pd.concat(found, ignore_index=True)
    marks = divergence_chart.markers(found)
    assert [m["time"] for m in marks] == sorted(m["time"] for m in marks)
    assert {m["text"] for m in marks} == {"R+", "H-"}
    assert divergence_chart.style(dv.HIDDEN_BEARISH) == "dashed" and divergence_chart.colour("Regular bullish") == "#008300"


# --- against TradingView ---
# Signals of TradingView's built-in RSI divergence rules (RSI 14, lookback 5/5, range 5-60, lows and highs) on
# NSE:BANKNIFTY daily, read on 2026-12-19 with run_pine_indicator. Positive: regular, negative: hidden.
TV_BANKNIFTY = {
    "bullish": [-20240517, 20240822, -20241230, 20250201, 20250310, -20250626, -20250725, -20251226, -20260105,
                -20260119, 20260401],
    "bearish": [20240104, 20240507, 20240703, -20240910, 20241113, 20250616, 20250704, -20250925, 20251127,
                20251205, 20260123, -20260602, 20260713, 20260724, -20261026],
}


@pytest.mark.skipif(not DEFAULT_DB.exists(), reason="no stored database")
def test_matches_tradingview_on_nifty_bank():
    bars = ds.load_indices(["Nifty Bank"], years=12)["Nifty Bank"]
    if bars.index.max() < pd.Timestamp("2026-11-27"):
        pytest.skip("database ends before the TradingView reading")
    bars = bars.loc[:"2026-11-27"]
    want = {(pd.Timestamp(str(abs(v))), ("Regular " if v > 0 else "Hidden ") + bias)
            for bias, vals in TV_BANKNIFTY.items() for v in vals}
    out = dv.detect(bars)
    got = {(c, t) for c, t in zip(out["confirmed"], out["type"]) if c >= pd.Timestamp("2024-01-01")}
    assert got == want
