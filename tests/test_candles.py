import numpy as np
import pandas as pd
import pytest

from niftyta.indicators.candles import patterns, strongest
from niftyta.pipeline import tester
from niftyta.reporting import mtf_chart
from niftyta.strategies import all_strategies


def bars(rows, start="2024-01-01"):
    """rows: (open, high, low, close), after 12 quiet candles so TA-Lib has its averages."""
    calm = [(100 + i * 0.1, 101 + i * 0.1, 99 + i * 0.1, 100.3 + i * 0.1) for i in range(12)]
    o, h, l, c = zip(*(calm + list(rows)))
    return pd.DataFrame({"open": o, "high": h, "low": l, "close": c},
                        index=pd.bdate_range(start, periods=len(o)))


def found(df):
    p = patterns(df)
    return set(p.loc[p["time"] == df.index[-1], "name"])


def test_bullish_and_bearish_engulfing():
    up = bars([(101.6, 101.8, 100.4, 100.6), (100.4, 102.4, 100.3, 102.2)])     # red, then a green that covers it
    assert "Bullish engulfing" in found(up)
    down = bars([(101.0, 102.2, 100.9, 102.0), (102.3, 102.4, 100.2, 100.5)])
    assert "Bearish engulfing" in found(down)


def test_hammer_after_a_fall():
    fall = [(101.2 - i, 101.4 - i, 100.0 - i, 100.2 - i) for i in range(6)]
    hammer = (95.0, 95.4, 92.0, 95.3)                     # small body at the top, long lower shadow
    assert "Hammer" in found(bars(fall + [hammer]))


def test_pro_gap_up_bull_sash_and_pro_gap_down():
    red = (101.5, 101.7, 99.9, 100.0)                     # real red body, closes at its low
    assert found(bars([red, (100.8, 101.6, 100.6, 101.4)])) >= {"Pro gap up"}         # opens 0.8 above the close
    assert "Bull sash" in found(bars([red, (100.05, 100.9, 99.95, 100.8)]))           # opens just above, closes up
    assert not found(bars([red, (100.0, 100.5, 99.5, 100.2)])) & {"Pro gap up", "Bull sash"}   # no gap
    green = (100.0, 101.7, 99.9, 101.5)
    assert "Pro gap down" in found(bars([green, (100.7, 100.9, 100.2, 100.4)]))


def test_strongest_keeps_one_pattern_per_candle():
    df = bars([(101.5, 101.7, 99.9, 100.0), (99.9, 102.5, 99.9, 102.5)])     # engulfing that is also a marubozu
    s = strongest(df)
    assert s["time"].is_unique
    last = s.iloc[-1]
    assert last["name"] == "Bullish engulfing" and "Bullish marubozu" in last["also"]


def test_empty_and_short_input():
    assert patterns(bars([]).iloc[:2]).empty
    assert strongest(bars([]).iloc[:2]).empty


def raw(seed, n=1500):
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0.0005, 0.02, n)))
    opn = close * (1 + rng.normal(0, 0.006, n))
    return pd.DataFrame({"open": opn, "high": np.maximum(opn, close) * 1.01, "low": np.minimum(opn, close) * 0.99,
                         "close": close, "adj_close": close, "volume": 1000.0},
                        index=pd.bdate_range("2019-01-01", periods=n))


@pytest.mark.parametrize("which", [0, 1])           # 0 = monthly pane, 1 = weekly pane
def test_forming_week_or_month_gets_no_pattern(which):
    """Cut the data mid-period at a day where the forming candle itself shows a pattern; the chart must not label
    it (a pattern is known only when the candle has closed), but must label completed candles."""
    s = all_strategies()["gfs"]
    p = s.defaults()
    f = tester.prepare(s, raw(5), p)
    tf = s.timeframes[which]
    for end in f.index[400:][::-1]:
        cut = f.loc[:end]
        view = tester.timeframe_view(cut, tf, p, include_forming=True)
        if not view["forming"].iloc[-1]:
            continue
        if strongest(view)["time"].eq(view.index[-1]).any():
            break
    else:
        pytest.skip("no cut with a pattern on the forming candle")
    pane = mtf_chart.chart_data(s, cut, p, pd.DataFrame())[which]
    forming = pane["forming"]["time"]
    times = [m["time"] for m in pane["patterns"]]
    assert forming not in times and times
    assert all(m["reveal"] == m["time"] for m in pane["patterns"])


def test_daily_patterns_reach_the_chart_sorted():
    s = all_strategies()["gfs"]
    f = tester.prepare(s, raw(7), s.defaults())
    daily = mtf_chart.chart_data(s, f, s.defaults(), pd.DataFrame())[-1]
    times = [m["time"] for m in daily["patterns"]]
    assert times and times == sorted(times) and len(set(times)) == len(times)
    assert {m["dir"] for m in daily["patterns"]} <= {-1, 0, 1}
