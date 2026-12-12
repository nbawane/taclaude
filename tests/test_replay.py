import numpy as np
import pandas as pd
import talib

from niftyta.data.timeframes import resample_ohlcv
from niftyta.reporting.mtf_chart import _seconds
from niftyta.reporting.replay import forming_steps


def daily(days=400):
    dates = pd.bdate_range("2024-01-01", periods=days)
    close = pd.Series(100 + np.cumsum(np.sin(np.arange(days) / 5)), index=dates)
    return pd.DataFrame({"open": close - 0.5, "high": close + 1, "low": close - 1, "close": close, "volume": 10.0})


def rsi(bars):
    return pd.DataFrame({"rsi": talib.RSI(bars["close"].to_numpy(float), 14)}, index=bars.index)


def test_each_period_ends_as_the_completed_candle_with_its_rsi():
    d = daily()
    for rule in ("1W", "1M"):
        s = forming_steps(d, rule, rsi, ["rsi"], last_is_partial=False)
        full = resample_ohlcv(d.assign(adj_close=d["close"], deliv_qty=np.nan), rule)
        steps = pd.DataFrame({"label": s["label"], "c": s["c"], "h": s["h"], "l": s["l"], "o": s["o"],
                              "rsi": np.array(s["v"][0], dtype=float), "done": s["done"]})
        last = steps.groupby("label").tail(1)
        assert list(last["label"]) == [_seconds(x) for x in full.index]
        assert np.allclose(last["c"], full["close"].round(2)) and np.allclose(last["h"], full["high"].round(2))
        assert np.allclose(last["o"], full["open"].round(2)) and np.allclose(last["l"], full["low"].round(2))
        assert np.allclose(last["rsi"], np.round(rsi(full)["rsi"], 2), equal_nan=True)
        assert last["done"].all() and steps["done"].sum() == len(full)


def test_a_forming_candle_uses_only_days_so_far():
    d = daily(30)
    s = forming_steps(d, "1M", rsi, ["rsi"], last_is_partial=True)
    jan = d.loc["2024-01"]
    i = 9                                              # the 10th trading day of January
    assert s["o"][i] == round(jan["open"].iloc[0], 2) and s["c"][i] == round(jan["close"].iloc[i], 2)
    assert s["h"][i] == round(jan["high"].iloc[:i + 1].max(), 2) and s["l"][i] == round(jan["low"].iloc[:i + 1].min(), 2)
    assert s["done"][len(jan) - 1] and not s["done"][-1]       # January ended; February is still forming
