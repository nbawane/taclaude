"""Top-down view: the market, then one sector index, then one stock, on month, week and day candles.

Stocks are grouped under a sector by the Industry column of the Nifty 500 list. That is a grouping by
business, not the official list of each index's members."""
from __future__ import annotations

import pandas as pd
import talib

from ..data.timeframes import resample_ohlcv

TIMEFRAMES = (("1M", "Monthly"), ("1W", "Weekly"), ("1D", "Daily"))
BANKS = "banks"         # stands for the stocks on the Nifty Bank list

# sector index -> the industries listed under it. The order is the order shown.
SECTORS = {
    "Nifty Bank": (BANKS,),
    "Nifty Private Bank": (BANKS,),
    "Nifty PSU Bank": (BANKS,),
    "Nifty Financial Services": ("Financial Services",),
    "Nifty IT": ("Information Technology",),
    "Nifty Auto": ("Automobile and Auto Components",),
    "Nifty Pharma": ("Healthcare",),
    "Nifty Healthcare Index": ("Healthcare",),
    "Nifty FMCG": ("Fast Moving Consumer Goods",),
    "Nifty Metal": ("Metals & Mining",),
    "Nifty Energy": ("Power", "Oil Gas & Consumable Fuels"),
    "Nifty Oil & Gas": ("Oil Gas & Consumable Fuels",),
    "Nifty Realty": ("Realty",),
    "Nifty Infrastructure": ("Construction", "Telecommunication", "Construction Materials", "Capital Goods"),
    "Nifty India Manufacturing": ("Capital Goods", "Textiles", "Chemicals"),
    "Nifty Commodities": ("Chemicals", "Construction Materials", "Metals & Mining"),
    "Nifty Chemicals": ("Chemicals",),
    "Nifty Consumer Durables": ("Consumer Durables",),
    "Nifty India Consumption": ("Consumer Services", "Textiles"),
    "Nifty Media": ("Media Entertainment & Publication",),
    "Nifty Services Sector": ("Services",),
    "Nifty 500": ("Diversified",),
}


def stocks_for(sector: str, listing: pd.DataFrame, banks: list[str], available: list[str]) -> list[str]:
    """Symbols grouped under `sector` that have price data. listing: the Nifty 500 list (Symbol, Industry)."""
    industries = SECTORS[sector]
    wanted = set(listing.loc[listing["Industry"].isin(industries), "Symbol"])
    if BANKS in industries:
        wanted |= set(banks)
    return sorted(wanted & set(available))


def views(daily: pd.DataFrame, rsi_period: int = 14) -> dict[str, pd.DataFrame]:
    """daily: one instrument's open/high/low/close/volume by date. Returns candles and RSI per timeframe;
    the unfinished week or month is included and flagged `forming`."""
    daily = daily.dropna(subset=["open", "high", "low", "close"])
    daily = daily[["open", "high", "low", "close", "volume"]].assign(adj_close=daily["close"], deliv_qty=float("nan"))
    out = {}
    for rule, _ in TIMEFRAMES:
        bars = resample_ohlcv(daily, rule)
        frame = bars[["open", "high", "low", "close"]].copy()
        frame["rsi"] = talib.RSI(bars["close"].to_numpy(float), rsi_period)
        frame["forming"] = bars["partial"]
        out[rule] = frame
    return out


def _rsi(period: int):
    return lambda bars: pd.DataFrame({"rsi": talib.RSI(bars["close"].to_numpy(float), period)}, index=bars.index)


def replay_steps(daily: pd.DataFrame, views_: dict[str, pd.DataFrame], rsi_period: int = 14) -> dict[str, dict]:
    """For bar replay: each week and month candle and its RSI as they stood on every trading day."""
    from ..reporting.replay import forming_steps
    return {rule: forming_steps(daily, rule, _rsi(rsi_period), ["rsi"], bool(views_[rule]["forming"].iloc[-1]))
            for rule, _ in TIMEFRAMES if rule != "1D"}


def align(instruments: list[dict[str, pd.DataFrame]]) -> list[dict[str, pd.DataFrame]]:
    """Give every instrument the same dates on each timeframe (blank rows where it has no candle), so charts
    of one timeframe can scroll together and a hovered date exists on all of them."""
    out = [dict(x) for x in instruments]
    for rule, _ in TIMEFRAMES:
        dates = pd.DatetimeIndex([])
        for x in instruments:
            dates = dates.union(x[rule].index)
        for x in out:
            frame = x[rule].reindex(dates)
            frame["forming"] = frame["forming"].eq(True)
            x[rule] = frame
    return out
