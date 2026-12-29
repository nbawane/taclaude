import numpy as np
import pandas as pd
import pytest
import talib

from niftyta.analysis import transforms as T


def bdays(start, end=None, periods=None):
    return pd.bdate_range(start, end, periods=periods)


def series(values, start="2024-01-01"):
    values = list(values)
    return pd.Series(values, index=bdays(start, periods=len(values)), dtype=float)


# ---- RSI ----------------------------------------------------------------------------------------------------------

def test_rsi_hand_worked_reference():
    # changes +1 -1 +2 +1, period 3: seed avg gain 1, avg loss 1/3 -> RS 3 -> 75; next +1 -> RS 4.5 -> 81.818...
    r = T.wilder_rsi(series([10, 11, 10, 12, 13]), 3)
    assert r.iloc[:3].isna().all()
    assert r.iloc[3] == pytest.approx(75.0)
    assert r.iloc[4] == pytest.approx(100 - 100 / 5.5)


def test_rsi_matches_talib_on_random_walk():
    rng = np.random.default_rng(1)
    s = series(100 + rng.normal(0, 1, 300).cumsum())
    mine = T.wilder_rsi(s, 14)
    ref = talib.RSI(s.to_numpy(), 14)
    np.testing.assert_allclose(mine.to_numpy()[14:], ref[14:], atol=1e-9)
    assert mine.iloc[:14].isna().all()


def test_rsi_all_gains_all_losses_flat():
    assert (T.wilder_rsi(series(range(1, 40)), 14).dropna() == 100).all()
    assert (T.wilder_rsi(series(range(40, 1, -1)), 14).dropna() == 0).all()
    assert (T.wilder_rsi(series([50.0] * 40), 14).dropna() == 50).all()


def test_rsi_short_history_is_nan_and_gaps_are_dropped_not_zeroed():
    assert T.wilder_rsi(series([1, 2, 3]), 14).isna().all()
    s = series(100 + np.arange(30.0))
    gappy = s.copy()
    gappy.iloc[10] = np.nan
    out = T.wilder_rsi(gappy, 14)
    assert len(out) == 29 and 10 not in out.index  # dropped; a zero would have crashed the RSI instead
    assert out.iloc[-1] == 100


# ---- resampling ---------------------------------------------------------------------------------------------------

def test_weekly_uses_last_session_when_friday_is_a_holiday():
    idx = bdays("2026-03-30", "2026-04-10").drop(pd.Timestamp("2026-04-03"))  # Good Friday
    s = pd.Series(np.arange(len(idx), dtype=float) + 100, index=idx)
    w = T.resample_close(s, "W", completed_only=True, as_of="2026-04-12")
    assert pd.Timestamp("2026-04-02") in w.index  # Thursday stands in for the week ending 3 Apr
    assert w.loc["2026-04-02", "close"] == s.loc["2026-04-02"]
    assert w.index[-1] == pd.Timestamp("2026-04-10")


def test_monthly_uses_last_session_of_a_month_ending_on_weekend():
    s = pd.Series(1.0, index=bdays("2026-01-01", "2026-03-31")).cumsum()
    m = T.resample_close(s, "M", completed_only=True, as_of="2026-04-01")
    assert pd.Timestamp("2026-02-27") in m.index  # 28 Feb 2026 is a Saturday
    assert m.loc["2026-02-27", "close"] == s.loc["2026-02-27"]


def test_completed_mode_drops_the_forming_period():
    s = pd.Series(np.arange(30.0) + 100, index=bdays("2026-03-02", periods=30))  # ends Fri 10 Apr
    s = s[:-2]  # ends Wed 8 Apr: the week is still forming
    done = T.resample_close(s, "W", completed_only=True, as_of="2026-04-08")
    live = T.resample_close(s, "W", completed_only=False, as_of="2026-04-08")
    assert live["forming"].iloc[-1] and live.index[-1] == pd.Timestamp("2026-04-08")
    assert done.index[-1] < pd.Timestamp("2026-04-06") and not done["forming"].any()
    assert T.resample_close(s, "M", completed_only=False, as_of="2026-04-08")["forming"].iloc[-1]


def test_stale_data_is_not_called_complete():
    s = pd.Series(np.arange(20.0) + 1, index=bdays("2026-03-02", periods=20))  # ends Fri 27 Mar
    s = s[:-4]  # stops Mon 23 Mar, but today is the following week
    w = T.resample_close(s, "W", completed_only=False, as_of="2026-04-02")
    assert w["forming"].iloc[-1]


# ---- no lookahead -------------------------------------------------------------------------------------------------

def test_completed_mode_ignores_unfinished_periods():
    rng = np.random.default_rng(7)
    idx = bdays("2022-01-03", "2026-04-08")  # ends Wednesday: week and month unfinished
    bench = pd.Series(100 + rng.normal(0, 1, len(idx)).cumsum() + 300, index=idx)
    sector = pd.Series(100 + rng.normal(0, 1, len(idx)).cumsum() + 300, index=idx)
    base = T.timeframe_rsis(sector, bench, 14, True, "2026-04-08")
    wild = sector.copy()
    wild.loc["2026-04-06":] *= 3  # rewrite only the unfinished week (from Mon 6 Apr) and month (April)
    changed = T.timeframe_rsis(wild, bench, 14, True, "2026-04-08")
    for k in ("monthly", "weekly", "ratio"):
        pd.testing.assert_frame_equal(base[k], changed[k])
    assert not base["daily"]["rsi"].equals(changed["daily"]["rsi"])  # daily does use the latest close
    live = T.timeframe_rsis(wild, bench, 14, False, "2026-04-08")
    assert live["weekly"]["rsi"].iloc[-1] != base["weekly"]["rsi"].iloc[-1]


# ---- ratio, alignment, short history -----------------------------------------------------------------------------

def test_ratio_aligns_on_common_dates():
    idx = bdays("2025-01-01", periods=300)
    bench = pd.Series(np.linspace(100, 200, 300), index=idx)
    sector = pd.Series(np.linspace(50, 80, 300), index=idx).drop(idx[[5, 100, 101]])
    bench = bench.drop(idx[[7, 200]])
    r = T.ratio_series(sector, bench)
    assert set(r.index) == set(sector.index) & set(bench.index)
    assert r.loc[idx[10]] == pytest.approx(sector.loc[idx[10]] / bench.loc[idx[10]])


def test_short_history_gives_nan_score_and_label():
    idx = bdays("2026-01-01", "2026-04-08")
    bench = pd.Series(np.linspace(100, 110, len(idx)), index=idx)
    t = T.sector_table({"Nifty New": pd.Series(np.linspace(10, 12, len(idx)), index=idx)}, bench, 14, as_of="2026-04-08")
    row = t.iloc[0]
    assert np.isnan(row["Monthly"]) and np.isnan(row["Score"]) and row["Pattern"] == "Insufficient data"
    assert not np.isnan(row["Daily"])


def test_empty_series_does_not_crash():
    empty = pd.Series(dtype=float, index=pd.DatetimeIndex([]))
    t = T.sector_table({"Nothing": empty}, empty, 14)
    assert np.isnan(t.loc[0, "Score"])


# ---- score and pattern --------------------------------------------------------------------------------------------

def test_score_normalises_weights_and_blanks_on_nan():
    v = {"monthly": 60.0, "weekly": 70.0, "daily": 50.0, "ratio": 40.0}
    default = 0.15 * 60 + 0.35 * 70 + 0.20 * 50 + 0.30 * 40
    assert T.weighted_score(v) == pytest.approx(default)
    assert T.weighted_score(v, {"monthly": 15, "weekly": 35, "daily": 20, "ratio": 30}) == pytest.approx(default)
    assert T.weighted_score(v, {"monthly": 1, "weekly": 1, "daily": 1, "ratio": 1}) == pytest.approx(55.0)
    assert np.isnan(T.weighted_score({**v, "daily": np.nan}))
    with pytest.raises(ValueError):
        T.weighted_score(v, {"monthly": 0, "weekly": 0, "daily": 0, "ratio": 0})


@pytest.mark.parametrize("m,w,d,r,label", [
    (65, 65, 50, 55, "Leader"),
    (65, 50, 35, 55, "Pullback in uptrend"),
    (65, 65, 35, 55, "Leader"),                   # first match wins: Leader is checked before Pullback
    (65, 65, 35, 45, "Pullback in uptrend"),      # Pullback is checked before "rising but lagging"
    (65, 65, 50, 50, "Rising but lagging"),       # ratio exactly 50 is "<= 50"
    (35, 50, 65, 50, "Bounce only"),
    (35, 35, 50, 50, "Weak"),
    (50, 50, 50, 50, "Mixed"),
    (60, 65, 50, 55, "Mixed"),                    # monthly must be strictly above 60
    (np.nan, 65, 50, 55, "Insufficient data"),
])
def test_pattern_order(m, w, d, r, label):
    assert T.pattern_label(m, w, d, r) == label


def test_pattern_thresholds_are_parameters():
    assert T.pattern_label(55, 55, 50, 55) == "Mixed"
    assert T.pattern_label(55, 55, 50, 55, {"strong": 50}) == "Leader"


def test_table_sorted_by_score_blank_last():
    rng = np.random.default_rng(3)
    idx = bdays("2020-01-01", "2026-04-08")
    bench = pd.Series(300 + rng.normal(0, 1, len(idx)).cumsum(), index=idx)
    up = pd.Series(np.linspace(100, 300, len(idx)), index=idx)
    down = pd.Series(np.linspace(300, 100, len(idx)), index=idx)
    short = pd.Series(np.linspace(1, 2, 20), index=idx[-20:])
    t = T.sector_table({"short": short, "down": down, "up": up}, bench, 14, as_of="2026-04-08")
    assert list(t["Sector"]) == ["up", "down", "short"]


def test_too_few_rsi_values_is_blank():
    rng = np.random.default_rng(5)
    idx = bdays("2025-03-11", "2026-12-28")  # like Nifty Chemicals: 7 monthly RSI values
    bench = pd.Series(300 + rng.normal(0, 1, len(idx)).cumsum(), index=idx)
    new = pd.Series(100 + rng.normal(0, 1, len(idx)).cumsum() + 50, index=idx)
    blank = T.sector_table({"new": new}, bench, 14, as_of="2026-12-29").iloc[0]
    assert np.isnan(blank["Monthly"]) and np.isnan(blank["Score"]) and blank["Pattern"] == "Insufficient data"
    shown = T.sector_table({"new": new}, bench, 14, as_of="2026-12-29", min_rsi_values=1).iloc[0]
    assert not np.isnan(shown["Monthly"])
