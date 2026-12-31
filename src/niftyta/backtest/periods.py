"""The one build/test split for every backtest (agreed with the user 2026-12-31).

Build: 2011-2020. Ideas are tried and tuned only here.
Test: 2021-2026. Run once with the rules frozen; if a rule fails here, the idea fails. No re-tuning against these years.
Trades are assigned to a period by their entry date. (Prices start in Dec 2009; 2010 is indicator warm-up.)
"""
import pandas as pd

TEST_START = pd.Timestamp("2021-01-01")
BUILD_LABEL, TEST_LABEL = "build 2011-20", "test 2021-26"


def is_test(dates) -> "pd.Series":
    """True for entry dates in the test period."""
    return pd.to_datetime(pd.Series(dates)) >= TEST_START
