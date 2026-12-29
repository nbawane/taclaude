import numpy as np
import pandas as pd

from niftyta.reporting.mtf_chart import divergences


def _bars(close):
    idx = pd.bdate_range("2024-01-01", periods=len(close))
    c = np.asarray(close, float)
    return pd.DataFrame({"open": c, "high": c + 0.5, "low": c - 0.5, "close": c}, index=idx)


def test_bearish_divergence_higher_high_with_lower_rsi_and_revealed_k_days_later():
    # strong rise to a first peak, pullback, slow grind to a slightly higher peak (weaker RSI), then a fall
    up = list(np.linspace(100, 160, 40))
    close = up + list(np.linspace(158, 155, 4)) + list(np.linspace(156.2, 161, 5)) + list(np.linspace(159, 140, 12))
    d = divergences(_bars(close), "1D")
    bear = [x for x in d if x["kind"] == "bear"]
    assert bear, d
    x = bear[-1]
    assert x["p2"] > x["p1"] and x["r2"] < x["r1"] and x["r1"] >= 60
    idx = list(_bars(close).index)
    t2 = [i for i, t in enumerate(idx) if int(t.timestamp()) == x["t2"]][0]
    assert x["reveal"] == int(idx[t2 + 5].timestamp())          # known only once the swing is confirmed


def test_swings_more_than_10_candles_apart_are_not_marked():
    up = list(np.linspace(100, 160, 40))
    close = up + list(np.linspace(158, 150, 8)) + list(np.linspace(151, 161, 20)) + list(np.linspace(159, 140, 15))
    assert [x for x in divergences(_bars(close), "1D") if x["kind"] == "bear"] == []


def test_no_divergences_for_monthly_or_short_data():
    assert divergences(_bars(range(100, 140)), "1M") == []
    assert divergences(_bars(range(100, 110)), "1D") == []
