import numpy as np
import pandas as pd
import pytest

from niftyta.backtest.bbands_video import DEFAULTS, _w_bottom, setups, simulate

ZERO = {"brokerage_per_order_inr": 0, "exchange_txn_charge": 0, "sebi_fee": 0, "gst_rate": 0,
        "stamp_duty_buy": 0, "stt_delivery": 0, "slippage_per_side": 0}


def _stored_nifty():
    duckdb = pytest.importorskip("duckdb")
    from niftyta.data.store import DEFAULT_DB
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as conn:
        d = conn.execute("SELECT date, open, high, low, close, volume FROM nse_futures_daily "
                         "WHERE symbol = 'NSE:NIFTY1!' ORDER BY date").df()
    if d.empty:
        pytest.skip("no stored NIFTY1! data")
    return d.assign(date=pd.to_datetime(d["date"])).set_index("date")


def test_w_bottom_needs_outside_inside_and_a_close_above_the_peak():
    #           0    1    2    3    4    5    6    7    8    9   10   11
    low = np.array([100, 90, 95, 99, 104, 99, 95, 91, 94, 98, 101, 106], float)
    high = low + 3
    close = low + 2
    band = np.full(12, 90.5)                    # first low 90 is below it, second low 91 is inside
    cfg = {**DEFAULTS, "w_min_gap": 3}
    # peak = high on day 4 (107); day 11 closes at 108, the first close above it
    assert _w_bottom(11, low, high, close, band, cfg) == (1, 4, 7)
    assert _w_bottom(10, low, high, close, band, cfg) is None             # no close above the peak yet
    inside = band.copy(); inside[1] = 89.0                                # first low not outside the band
    assert _w_bottom(11, low, high, close, inside, cfg) is None
    far = low.copy(); far[7] = 80.0                                       # second low too far below (> 4%)
    assert _w_bottom(11, far, far + 3, far + 2, np.full(12, 79.0), cfg) is None


def test_signals_use_only_past_data_on_stored_nifty_futures():
    d = _stored_nifty()
    full = setups(d)
    cut = len(d) - 300
    part = setups(d.iloc[:cut])
    assert (full.alert[:cut] == part.alert).all()
    assert (full.kind[:cut] == part.kind).all()
    # every event is revealed on or after its own day, and W lows only on their confirmation day
    assert all(reveal >= day for day, reveal, *_ in full.events)
    o, c, h = (d[k].to_numpy() for k in ("open", "close", "high"))
    for t in np.flatnonzero(full.alert):
        if full.kind[t] == "squeeze":
            assert c[t] > full.upper[t] and full.rsi[t] > DEFAULTS["rsi_long"] and full.squeeze_recent[t]
        elif full.kind[t] == "dual":
            assert c[t] > o[t] and full.w_close[t] > full.w_middle[t]
        else:
            assert full.kind[t] == "w_bottom" and full.target[t] > c[t] > full.stop[t]


def test_every_signal_has_an_outcome_and_exits_follow_the_setup():
    d = _stored_nifty()
    s = setups(d)
    res = simulate(d, s, costs=ZERO)
    assert len(res.signals) == s.alert.sum()
    status = pd.Series([x["status"] for x in res.signals])
    assert (status == "traded").sum() == len(res.trades) + len(res.open_positions)
    t = res.trades
    assert t["reason"][t["setup"] == "w_bottom"].isin(["stop", "gap stop", "target (measured move)"]).all()
    assert t["reason"][t["setup"] == "squeeze"].isin(["stop", "gap stop", "closed back inside the band"]).all()
    stops = t[t["reason"] == "stop"]
    assert np.allclose(stops["exit_price"], stops["stop"])


def test_only_the_chosen_setup_trades():
    d = _stored_nifty()
    s = setups(d, use=("w_bottom",))
    assert set(s.kind[s.alert]) == {"w_bottom"}
    assert any(e[2] == "squeeze_alert" for e in setups(d).events)


def test_annotations_and_learning_notes_for_the_chart():
    from niftyta.backtest.portfolio import PortfolioConfig
    from niftyta.pipeline import tester
    from niftyta.reporting import mtf_chart
    from niftyta.strategies import all_strategies
    d = _stored_nifty().assign(adj_close=lambda x: x["close"])
    bb = all_strategies()["bbands"]
    p = bb.defaults()
    f = tester.prepare(bb, d, p)
    res, _ = tester.run({"N": f}, PortfolioConfig(max_positions=1, max_position_pct=1.0), f.index[0], f.index[-1],
                        bb, p)
    notes = bb.annotate(f, p, res)
    assert len(notes["signals"]) == f["entry"].sum()
    assert all(len(c["data"]) == len(f) for c in notes["checks"])
    assert all(m["reveal"] >= m["time"] for m in notes["markers"] if "reveal" in m)
    assert not any("Outcome" in n["text"] or "not filled" in n["text"] for n in notes["notes"])   # no future leak
    panes = mtf_chart.chart_data(bb, f, p, res.trades, None, True, notes)
    daily = panes[-1]
    assert len(daily["shade"]) == len(daily["candles"]) and daily["checks"]
    reveals = [n["reveal"] for n in daily["notes"]]
    assert reveals == sorted(reveals)
    assert sum(n["text"].startswith("BOUGHT") for n in daily["notes"]) == len(res.trades) + len(res.open_positions)
    assert len(daily["used"]) == 1                     # only the weekly value is used by the rules
    mtf_chart.html(panes, "N", focus={"date": f.index[-100], "replay": True})   # no NaN in the page data
