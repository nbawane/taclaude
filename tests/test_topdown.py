import numpy as np
import pandas as pd

from niftyta.pipeline import topdown
from niftyta.reporting import topdown_chart


def bars(start, end):
    dates = pd.bdate_range(start, end)
    close = pd.Series(100 + np.sin(np.arange(len(dates)) / 7) * 5, index=dates)
    return pd.DataFrame({"open": close, "high": close + 1, "low": close - 1, "close": close, "volume": 1000})


def test_every_listed_industry_has_a_sector():
    listing = pd.read_csv("data/reference/ind_nifty500list.csv")
    grouped = {i for industries in topdown.SECTORS.values() for i in industries}
    assert set(listing["Industry"]) <= grouped


def test_stocks_for_keeps_only_the_sector_and_those_with_data():
    listing = pd.DataFrame({"Symbol": ["AAA", "BBB", "CCC"],
                            "Industry": ["Information Technology", "Realty", "Information Technology"]})
    assert topdown.stocks_for("Nifty IT", listing, [], ["AAA", "BBB"]) == ["AAA"]
    assert topdown.stocks_for("Nifty Bank", listing, ["BBB"], ["AAA", "BBB"]) == ["BBB"]


def test_aligned_instruments_share_dates_and_blank_rows_stay_blank():
    long = topdown.views(bars("2024-01-01", "2026-11-27"))
    short = topdown.views(bars("2025-03-03", "2026-11-20"))
    a, b = topdown.align([long, short])
    for rule, _ in topdown.TIMEFRAMES:
        assert a[rule].index.equals(b[rule].index)
    assert pd.isna(b["1D"].loc["2026-11-27", "close"])
    assert pd.isna(b["1M"].loc["2024-01-31", "close"])
    # week and month candles of both end on the same label, so they line up
    assert b["1M"].loc["2026-11-30", "close"] == short["1M"]["close"].iloc[-1]


def test_panes_cover_three_timeframes_per_instrument():
    views = topdown.views(bars("2024-01-01", "2026-11-27"))
    other = topdown.views(bars("2024-01-01", "2026-11-20"))
    panes = topdown_chart.panes(["A", "B"], topdown.align([views, other]),
                                [pd.Timestamp("2026-11-27"), pd.Timestamp("2026-11-20")])
    assert [(p["group"], p["rank"]) for p in panes] == [(0, 2), (0, 1), (0, 0), (1, 2), (1, 1), (1, 0)]
    assert set(panes[5]["candles"][-1]) == {"time"}            # B has no candle on the last day
    assert len(panes[2]["candles"]) == len(panes[5]["candles"])
    assert "/*DATA*/" not in topdown_chart.html(panes)
