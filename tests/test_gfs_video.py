import numpy as np
import pandas as pd
import pytest

from niftyta.backtest.gfs_video import DEFAULTS, Setup, setups, simulate

ZERO = {"brokerage_per_order_inr": 0, "exchange_txn_charge": 0, "sebi_fee": 0, "gst_rate": 0,
        "stamp_duty_buy": 0, "stt_delivery": 0, "slippage_per_side": 0}


def bars(rows):
    idx = pd.bdate_range("2024-01-01", periods=len(rows))
    return pd.DataFrame(rows, columns=["open", "high", "low", "close"], index=idx).assign(volume=1000.0)


def setup(n, at, target, rsi):
    alert = np.zeros(n, bool); alert[at] = True
    tgt = np.full(n, np.nan); tgt[at] = target
    rr = np.full(n, np.nan); rr[at] = 3.0
    return Setup(np.asarray(rsi, float), np.full(n, 70.0), np.full(n, 70.0), alert, alert, tgt, rr)


def test_target_is_taken_while_rsi_is_below_60():
    rows = [(100, 101, 99, 100.5)] * 3 + [(101, 105, 100.5, 104), (104, 120, 103, 119), (119, 121, 118, 120)]
    res = simulate(bars(rows), setup(6, 2, 110.0, [45] * 6), costs=ZERO)
    t = res.trades.iloc[0]
    assert t.entry_price == 101 and t.exit_price == 110 and t.reason == "target (swing high)"
    assert t.R == pytest.approx((110 - 101) / (101 - 99))


def test_after_rsi_60_the_target_is_dropped_and_the_stop_trails():
    rows = [(100, 101, 99, 100.5)] * 3 + [(101, 105, 100.5, 104),     # fills at 101; RSI closes at 62
                                          (104, 112, 103.5, 111),     # beyond the 110 target: no exit
                                          (111, 115, 110, 114),
                                          (114, 114.5, 100, 101)]     # breaks the trailing stop: lows of the last 3 days 100.5, 103.5, 110
    rsi = [45, 45, 45, 62, 65, 66, 50]
    res = simulate(bars(rows), setup(7, 2, 110.0, rsi), costs=ZERO)
    t = res.trades.iloc[0]
    assert t.reason == "trailing stop"
    assert t.exit_price == 100.5             # lowest of those 3 lows, above the first stop of 99


def test_stop_below_signal_candle_and_cancel_when_its_low_breaks_first():
    rows = [(100, 101, 99, 100.5)] * 3 + [(100, 100.8, 98.5, 99)] + [(100, 103, 99.5, 102)] * 2
    res = simulate(bars(rows), setup(6, 2, 110.0, [45] * 6), costs=ZERO)
    assert res.trades.empty and not res.open_at_end


def test_signals_follow_the_rules_on_stored_nifty_futures():
    duckdb = pytest.importorskip("duckdb")
    from niftyta.data.store import DEFAULT_DB
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as conn:
        d = conn.execute("SELECT date, open, high, low, close, volume FROM nse_futures_daily "
                         "WHERE symbol = 'NSE:NIFTY1!' ORDER BY date").df()
    if d.empty:
        pytest.skip("no stored NIFTY1! data")
    d = d.assign(date=pd.to_datetime(d["date"])).set_index("date")
    s = setups(d)
    o, c = d["open"].to_numpy(), d["close"].to_numpy()
    for t in np.flatnonzero(s.signal):
        assert s.rsi_month[t] > 60 and s.rsi_week[t] > 60
        assert c[t] > o[t] and s.rsi_day[t] > s.rsi_day[t - 1]
        start = max(k for k in range(t) if s.rsi_day[k] >= DEFAULTS["reset_rsi"])
        window = s.rsi_day[start + 1:t + 1]
        assert DEFAULTS["support"] <= window.min() <= DEFAULTS["near_support"]
    assert (s.alert == (s.signal & (s.rr >= DEFAULTS["min_rr"]))).all()


def _stored_nifty():
    duckdb = pytest.importorskip("duckdb")
    from niftyta.data.store import DEFAULT_DB
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as conn:
        d = conn.execute("SELECT date, open, high, low, close, volume FROM nse_futures_daily "
                         "WHERE symbol = 'NSE:NIFTY1!' ORDER BY date").df()
    if d.empty:
        pytest.skip("no stored NIFTY1! data")
    return d.assign(date=pd.to_datetime(d["date"])).set_index("date")


def test_chart_conditions_agree_with_signals_and_every_signal_has_an_outcome():
    d = _stored_nifty()
    s = setups(d)
    assert (s.signal <= (s.htf_ok & s.holding & s.trigger)).all()      # a signal only where every check passes
    assert s.low_mark.sum() == s.signal.sum()                            # one RSI low per signal's pullback
    res = simulate(d, s)
    assert len(res.signals) == s.signal.sum()
    status = pd.Series([x["status"] for x in res.signals])
    assert (status == "traded").sum() == len(res.trades) + len(res.open_positions)
    assert not status.eq("not checked").any()


def test_annotations_for_the_chart():
    from niftyta.backtest.portfolio import PortfolioConfig
    from niftyta.pipeline import tester
    from niftyta.reporting import mtf_chart
    from niftyta.strategies import all_strategies
    d = _stored_nifty().assign(adj_close=lambda x: x["close"])
    gfs = all_strategies()["gfs"]
    p = {**gfs.defaults(), "entries": "value", "exit_kind": "video", "mark_gfs50": "off"}
    f = tester.prepare(gfs, d, p)
    res, _ = tester.run({"N": f}, PortfolioConfig(max_positions=1, max_position_pct=1.0), f.index[0], f.index[-1],
                        gfs, p)
    notes = gfs.annotate(f, p, res)
    assert len(notes["signals"]) == f["gfs_signal"].sum()
    assert all(len(c["data"]) == len(f) for c in notes["checks"])
    # a low dot never appears before the signal that identifies it
    assert all(m["reveal"] >= m["time"] for m in notes["markers"] if "reveal" in m)
    panes = mtf_chart.chart_data(gfs, f, p, res.trades, None, True, notes)
    daily = panes[-1]
    assert len(daily["shade"]) == len(daily["candles"]) and daily["checks"]
    assert any("color" in x for x in panes[0]["panel"][0]["data"])        # monthly RSI coloured by the 60 level
    mtf_chart.html(panes, "N", focus={"date": f.index[-100], "replay": True})   # no NaN in the page data


def test_advanced_entry_holds_57_to_63_and_both_entries_trade_in_the_tester():
    from niftyta.backtest.gfs_advanced import advanced_state
    from niftyta.backtest.portfolio import PortfolioConfig
    from niftyta.pipeline import tester
    from niftyta.reporting import mtf_chart
    from niftyta.strategies import all_strategies
    #        a pullback from 65 that dips to 58 and turns up on a green candle -> signal on day 4
    rsi = np.array([50, 65, 61, 58, 62, 66, 59, 55, 60], float)
    o = np.array([1, 1, 2, 2, 1, 1, 2, 2, 1], float)
    c = np.array([2, 2, 1, 1, 2, 2, 1, 1, 2], float)
    sig, low = advanced_state(rsi, o, c, np.ones(9, bool))
    assert list(np.flatnonzero(sig)) == [4]                # day 8 does not count: that dip broke 57 (55)
    assert low[3] == 58 and np.isnan(low[8])
    d = _stored_nifty().assign(adj_close=lambda x: x["close"])
    gfs = all_strategies()["gfs"]
    p = {**gfs.defaults(), "mark_gfs50": "off"}
    assert (p["entries"], p["exit_kind"]) == ("both", "weekly_60")
    f = tester.prepare(gfs, d, p)
    s = setups(d, {"htf_reading": p["htf_reading"]})
    for t in np.flatnonzero(f["gfs_adv_signal"].to_numpy()):
        assert s.rsi_month[t] > 60 and s.rsi_week[t] > 60 and 57 <= f["gfs_adv_low"].iloc[t - 1] < 63
    res, _ = tester.run({"N": f}, PortfolioConfig(max_positions=1, max_position_pct=1.0), f.index[0], f.index[-1],
                        gfs, p)
    assert set(res.trades["setup"]) <= {"value 40", "advanced 60"} and len(res.trades)
    notes = gfs.annotate(f, p, res)
    assert len(notes["signals"]) == f["entry"].sum()
    assert not any("traded" in n["text"] or "not filled" in n["text"] for n in notes["notes"])
    panes = mtf_chart.chart_data(gfs, f, p, res.trades, None, True, notes)
    mtf_chart.html(panes, "N", focus={"date": f.index[-100], "replay": True, "on": True})


def test_live_reading_uses_the_forming_candle():
    """htf_reading 'live' = RSI of the week and month still forming, as at each day's close: on a period's last day
    it equals the completed value, and it never looks past the day."""
    d = _stored_nifty()
    live, done = setups(d, {"htf_reading": "live"}), setups(d)
    month_end = ~d.index.to_period("M").duplicated(keep="last")
    nxt = np.flatnonzero(month_end)[:-1] + 1                    # first day of the next month reads the completed one
    ok = ~np.isnan(done.rsi_month[nxt])
    assert np.allclose(live.rsi_month[np.flatnonzero(month_end)[:-1]][ok], done.rsi_month[nxt][ok])
    cut = setups(d.iloc[:-30], {"htf_reading": "live"})          # no lookahead: same values with later days removed
    assert np.allclose(cut.rsi_month, live.rsi_month[:-30], equal_nan=True)
    assert np.allclose(cut.rsi_week, live.rsi_week[:-30], equal_nan=True)


def test_high_in_the_way_finds_the_nearest_unbroken_swing_high_inside_the_3r_line():
    from niftyta.strategies.gfs import high_in_the_way
    h = np.array([100, 101, 102, 103, 104, 110, 104, 103, 102, 101, 100, 99, 98, 97, 96, 95, 95.5], float)
    lo = h - 2
    # alert on the last candle: entry 95.5, risk 2, 3R line 101.5 -> the 110 swing high is outside
    assert high_in_the_way(h, len(h) - 1, 3.0, lo) is None
    lo2 = h - 6                                    # risk 6 -> 3R line 113.5: 110 (index 5) is in the way
    assert high_in_the_way(h, len(h) - 1, 3.0, lo2) == (5, 110.0)


def test_failed_on_cancel_expiry_and_stop():
    from niftyta.backtest.gfs_video import failed_on
    o = np.array([10, 10.0, 10, 10, 10]); h = np.array([11, 10.5, 10.5, 10.5, 10.5])
    l = np.array([9, 8.5, 9.5, 9.5, 9.5])
    assert failed_on(o, h, l, 0, 5, 2) == 1                         # low broke before the buy stop: cancelled
    l2 = np.array([9, 9.5, 9.5, 9.5, 9.5])
    assert failed_on(o, h, l2, 0, 5, 2) == 2                        # never traded above 11 in 2 days: expired
    h3 = np.array([11, 11.5, 12, 12, 12]); l3 = np.array([9, 9.5, 9.6, 8.9, 9.5])
    assert failed_on(o, h3, l3, 0, 5, 2) == 3                       # filled, then stopped out
    assert failed_on(o, h3, l3, 0, 3, 2) is None                    # still open before day 3


def test_realert_on_stored_icicibank_october_2021():
    """ICICIBANK (stored prices, no download): the 4 Oct 2021 order was cancelled on 5 Oct (low broke 667.61), and
    the 7 Oct green turn in the same pullback is a re-alert only when re-alerts are on."""
    import duckdb
    from niftyta.data.store import DEFAULT_DB
    from niftyta.strategies.base import config
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as c:
        d = c.execute("SELECT date, open, high, low, close, adj_close, volume FROM yfinance_prices_daily "
                      "WHERE symbol = 'ICICIBANK' ORDER BY date").df()
    if d.empty:
        pytest.skip("no stored ICICIBANK prices")
    d = d.assign(date=pd.to_datetime(d["date"])).set_index("date")
    from niftyta.pipeline import tester
    from niftyta.strategies import all_strategies
    s = all_strategies()["gfs"]
    cfg = dict(config()["gfs_video"])
    for on in (True, False):
        f = tester.prepare(s, d, {**s.defaults(), "realert": "on" if on else "off"})
        assert bool(f.at[pd.Timestamp("2021-10-04"), "gfs_signal"]) and not f.at[pd.Timestamp("2021-10-04"), "gfs_realert"]
        assert bool(f.at[pd.Timestamp("2021-10-07"), "gfs_signal"]) == on
        assert bool(f.at[pd.Timestamp("2021-10-07"), "gfs_realert"]) == on
    assert cfg.get("realert") is True


@pytest.mark.parametrize("variant", ["gfs50", "gfs_4060", "gfsm_any"])
def test_variant_in_the_tester_matches_trend_study(variant):
    """Stored DIVISLAB data (no download): the tester's GFS variant has the same signals as the research script and
    mostly the same trades (candle-low stop, 150-day SMA exit). The tester waits for its warm-up and skips a signal while an
    earlier order is live, so a few trades differ."""
    from niftyta.data.store import DEFAULT_DB
    from niftyta.strategies.base import config
    if not DEFAULT_DB.exists():
        pytest.skip("no stored database")
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    from journal import bars
    import trend_study as ts
    from niftyta.backtest.costs import buy_cost_rate, load_costs, sell_cost_rate
    from niftyta.backtest.portfolio import PortfolioConfig
    from niftyta.pipeline import tester
    from niftyta.strategies import all_strategies
    d = bars("DIVISLAB")
    s = all_strategies()["gfs"]
    p = {**s.defaults(), "entries": variant, "exit_kind": "sma150_close"}
    f = tester.prepare(s, d, p)
    res, _ = tester.run({"DIVISLAB": f}, PortfolioConfig(max_positions=1, max_position_pct=1.0, initial_cash=1e6),
                        f.index[0], f.index[-1], s, p)
    cfg = dict(config()["gfs_video"])
    sig, st = ts.signals(f[["open", "high", "low", "close"]], cfg)
    c_ = load_costs()
    roll = lambda n: f["close"].rolling(n).mean().to_numpy()      # noqa: E731
    mine = ts.run(f, sig[variant], "sma150_close", st.rsi_day, st.rsi_week, roll(50),
                  (buy_cost_rate(c_), sell_cost_rate(c_), c_["slippage_per_side"]), "candle", sma=roll(20),
                  sma150=roll(150), sma50=roll(50))
    assert len(mine) > 3
    assert f["entry"].sum() == len(sig[variant])                    # the same signals
    theirs = set(pd.to_datetime(res.trades.entry_date))
    assert len(theirs & {t["entry_date"] for t in mine}) >= 0.75 * len(theirs)   # warm-up and order handling differ
    assert set(res.trades.setup) == {variant}


def test_gfs50_signals_are_marked_on_the_chart():
    from niftyta.backtest.portfolio import PortfolioConfig
    from niftyta.pipeline import tester
    from niftyta.strategies import all_strategies
    d = _stored_nifty().assign(adj_close=lambda x: x["close"])
    gfs = all_strategies()["gfs"]
    cfg = PortfolioConfig(max_positions=1, max_position_pct=1.0)

    def notes_for(**extra):
        p = {**gfs.defaults(), **extra}
        f = tester.prepare(gfs, d, p)
        res, _ = tester.run({"N": f}, cfg, f.index[0], f.index[-1], gfs, p)
        return f, gfs.annotate(f, p, res)

    f, on = notes_for()                                    # default: GFS 50 marked on top of the chosen entries
    g50 = f.index[f["gfs50_signal"].to_numpy(bool)]
    assert len(g50)
    marked = {pd.Timestamp(m["time"]) for m in on["markers"] if m.get("text") == "GFS 50"}
    assert marked and marked <= set(g50)
    assert (on["signals"]["setup"] == "GFS 50").any()
    _, off = notes_for(mark_gfs50="off")
    assert not any(m.get("text") == "GFS 50" for m in off["markers"])
    # picking GFS 50 as the entry marks the same days (once each) and names them
    f2, own = notes_for(entries="gfs50", exit_kind="sma150_close")
    assert {pd.Timestamp(m["time"]) for m in own["markers"] if m.get("shape") == "square"} == set(g50)
    assert set(own["signals"]["setup"]) == {"GFS 50"}
