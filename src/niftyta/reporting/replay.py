"""Bar replay data: how each weekly or monthly candle, and its indicator values, looked on every trading day
while it was still forming. The chart page uses this to step through history without showing the future."""
from __future__ import annotations

from typing import Callable

import numpy as np
import pandas as pd

ROLL = {"1W": pd.offsets.Week(0, weekday=4), "1M": pd.offsets.MonthEnd(0)}   # same labels as resample_ohlcv


def _seconds(dates) -> list[int]:
    return [int(x) for x in pd.DatetimeIndex(dates).normalize().as_unit("s").asi8]


def forming_steps(daily: pd.DataFrame, rule: str, values: Callable[[pd.DataFrame], pd.DataFrame],
                  columns: list[str], last_is_partial: bool) -> dict:
    """daily: open/high/low/close/volume by date. values(bars) -> indicator columns for higher-timeframe bars.

    One entry per trading day: the label (period end) of the candle that day belongs to, that candle as it stood at
    the close of the day, the indicator values with that candle as the latest, and `done` when the candle was
    complete that day. Uses only data up to each day."""
    daily = daily.dropna(subset=["open", "high", "low", "close"])[["open", "high", "low", "close", "volume"]]
    label = daily.index + ROLL[rule]
    g = daily.groupby(label)
    now = pd.DataFrame({"open": g["open"].transform("first"), "high": g["high"].cummax(), "low": g["low"].cummin(),
                        "close": daily["close"], "volume": g["volume"].cumsum()}, index=daily.index)
    last_day = ~pd.Series(label, index=daily.index).duplicated(keep="last")
    full = now[last_day.to_numpy()].set_axis(label[last_day.to_numpy()])          # each period's final candle
    position = full.index.get_indexer(label)

    out = {c: np.full(len(daily), np.nan) for c in columns}
    frame = full.copy()
    for i, k in enumerate(position):
        bars = frame.iloc[:k + 1].copy()
        bars.iloc[-1] = now.iloc[i].to_numpy()
        row = values(bars).iloc[-1]
        for c in columns:
            out[c][i] = row[c]
    done = last_day.to_numpy().copy()
    if last_is_partial and len(done):
        done[position == position[-1]] = False
    r = lambda a: [None if pd.isna(x) else round(float(x), 2) for x in a]   # noqa: E731
    return {"t": _seconds(daily.index), "label": _seconds(label), "o": r(now["open"]), "h": r(now["high"]),
            "l": r(now["low"]), "c": r(now["close"]), "done": [bool(x) for x in done],
            "v": [r(out[c]) for c in columns]}
