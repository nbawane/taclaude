"""Mark Minervini's VCP (volatility contraction pattern), his rules only (niftyta.patterns.minervini.vcp_setup,
explainer docs/strategies/vcp.md). Setup on a close, buy-stop at the pivot the next day, stop at the last contraction's
low (at most 10% risk). Minervini gives no fixed exit, so the exit is a choice."""
import numpy as np
import pandas as pd

from ..backtest import gfs_advanced as ga
from ..backtest.engine import Result
from ..patterns import minervini as mv
from .base import BLUE, ORANGE, PURPLE, Line, Param, Strategy

_EXITS = (("sma50_close", "Close below the 50-day SMA"), ("sma150_close", "Close below the 150-day SMA"))


def compute(bars: pd.DataFrame, p: dict) -> pd.DataFrame:
    h, l, c, v = (bars[k].to_numpy(float) for k in ("high", "low", "close", "volume"))
    tt = mv.trend_template(c, mv.rs_percentile(bars["close"]))
    found = mv.vcp_setups(h, l, c, v, tt, all_days=True)   # no peeking at the next day
    sig, stop, buy = np.zeros(len(c), bool), np.full(len(c), np.nan), np.full(len(c), np.nan)
    for t, x in found.items():
        sig[t], stop[t], buy[t] = True, x["stop"], x["pivot"]
    s = pd.Series(c, index=bars.index)
    out = pd.DataFrame({"entry": sig, "exit": False, "vcp_stop": stop, "vcp_pivot": buy, "template": tt,
                        "sma50": s.rolling(50).mean(), "sma150": s.rolling(150).mean(),
                        "sma200": s.rolling(200).mean()}, index=bars.index)
    out["rsi_day"] = np.nan
    return out


def execute(frame: pd.DataFrame, p: dict, cash: float) -> Result:
    sig = frame["entry"].to_numpy(bool)
    return ga.simulate(frame, np.zeros(len(sig), bool), sig, frame["rsi_day"].to_numpy(float),
                       np.full(len(sig), np.nan), p.get("exit_kind", "sma150_close"), initial_cash=cash,
                       valid=1, labels=("", "VCP"), stops=frame["vcp_stop"].to_numpy(float),
                       buy_at=frame["vcp_pivot"].to_numpy(float), max_risk=0.10)


STRATEGY = Strategy(
    key="vcp", name="Minervini VCP (volatility contraction)", order=6,
    rules="Minervini's rules only. Trend template: close above the 150- and 200-day SMA, 150 above 200, 200 rising for "
          "a month, 50 above 150 and 200, close above the 50, at least 30% above the 52-week low, within 25% of the "
          "52-week high, relative strength rank >= 70. VCP: at least 2 contractions, each smaller than the one before, "
          "highs flat or lower (none more than 2% above the previous), first at most 35%, last at most 10%, volume of the last "
          "contraction below the 50-day average. Buy-stop at the pivot (the last contraction's high) the next day; "
          "stop at the last contraction's low, at most 10% risk. Exit: a choice (Minervini gives no fixed rule). Backtest (499 stocks, 2011-2026, 150-day SMA exit): +15.4% a trade, 29% winners, ₹10 L at 0.5% risk -> ₹2.35 Cr (21.8% a year, drawdown -18.3%).",
    params=(Param("exit_kind", "Exit", "sma150_close", 0, 0, _EXITS),),
    compute=compute, execute=execute,
    overlays=(Line("sma50", "50-day SMA", BLUE), Line("sma150", "150-day SMA", ORANGE),
              Line("sma200", "200-day SMA", PURPLE)))
