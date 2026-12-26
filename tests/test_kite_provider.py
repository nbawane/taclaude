from datetime import date

import pandas as pd

from niftyta.data import kite_provider as kp
from niftyta.data.store import PriceStore


def test_checksum_is_sha256_of_concatenation():
    import hashlib
    assert kp.checksum("k", "t", "s") == hashlib.sha256(b"kts").hexdigest()


def test_extract_request_token():
    url = "https://127.0.0.1/?request_token=abc123&action=login&status=success"
    assert kp.extract_request_token(url) == "abc123"
    assert kp.extract_request_token(" abc123 ") == "abc123"


def test_windows_cover_range_without_overlap():
    w = kp.windows(date(2020, 1, 1), date(2020, 12, 31), "60minute")
    assert w[0][0] == date(2020, 1, 1) and w[-1][1] == date(2020, 12, 31)
    assert all((b - a).days < 400 for a, b in w)
    assert all(w[i][1] < w[i + 1][0] for i in range(len(w) - 1))


def test_parse_candles_ist_and_oi(tmp_path):
    rows = [["2024-01-02T09:15:00+0530", 1, 2, 0.5, 1.5, 100, 7],
            ["2024-01-02T09:15:00+0530", 1, 2, 0.5, 1.5, 100, 7]]
    df = kp.parse_candles(rows, "X", "60minute")
    assert len(df) == 1 and df.loc[0, "ts"] == pd.Timestamp("2024-01-02 09:15") and df.loc[0, "oi"] == 7
    day = kp.parse_candles([["2024-01-02T00:00:00+0530", 1, 2, 0.5, 1.5, 100]], "X", "day")
    assert day.loc[0, "ts"] == pd.Timestamp("2024-01-02") and pd.isna(day.loc[0, "oi"])
    store = PriceStore(tmp_path / "t.duckdb")
    assert store.upsert_kite(df) == 1 and store.upsert_kite(df) == 1
    got = store.load_kite("X", "60minute", date(2024, 1, 1), date(2024, 1, 3))
    assert len(got) == 1 and got.iloc[0]["close"] == 1.5
    store.close()
