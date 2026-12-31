"""GFS 60 stop study: how wide should the first stop be?

Entry: the current GFS 60 (green turn candle; monthly and weekly RSI above 60 live; daily dips from 63+ and holds
57-63; buy-stop above the turn candle, valid 2 days). Only the first stop changes (trend_study.run, `stop`):
  candle   the turn candle's low (now)         swing5 / swing10  lowest low of the last 5 / 10 candles
  pct5 / pct8   a fixed % below the buy-stop   atr2 / atr3      2 / 3 x ATR(20) below the buy-stop
Both versions: no reward check (GFS 60's own rules) and the 1:3 reward check (Malkan's number, measured to the
candle's own risk). Exits: daily RSI < 40 and 3-candle trail from +1R. R is per trade against its own first stop, so
a wider stop means fewer shares at 1% risk; compare R and the % return together. Note: in this simulator the order is
cancelled when the *stop* level breaks, so a wider stop also keeps the order alive longer.
Every stored stock, one position per stock, costs. Split build 2011-20 / test 2021-26.

Usage: .venv/bin/python scripts/gfs60_stops.py [--bucket]
"""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from trend_study import SPLIT, run, stats  # noqa: E402

from niftyta.backtest.costs import buy_cost_rate, load_costs, sell_cost_rate  # noqa: E402
from niftyta.backtest.gfs_video import advanced_setups, setups  # noqa: E402
from niftyta.data.store import DEFAULT_DB  # noqa: E402
from niftyta.reporting.run_record import md_table, save_run  # noqa: E402
from niftyta.strategies.base import config  # noqa: E402

OUT = ROOT / "reports" / "gfs60_stops"
STOPS = ("candle", "swing5", "swing10", "pct5", "pct8", "atr2", "atr3")
REWARD = {"no reward check": 0.0, "reward 1:3": 3.0}
EXITS = ("rsi_40", "trail3_1R")


def main() -> None:
    base = {**config()["gfs_video"], "realert": False}
    c_ = load_costs()
    cost = (buy_cost_rate(c_), sell_cost_rate(c_), c_["slippage_per_side"])
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as con:
        px = con.execute("SELECT symbol, date, open, high, low, close, adj_close, volume "
                         "FROM yfinance_prices_daily ORDER BY symbol, date").df()
    px["date"] = pd.to_datetime(px["date"])
    rows = []
    for sym, d in px.groupby("symbol"):
        d = d.set_index("date").dropna(subset=["open", "high", "low", "close"])
        if len(d) < 400:
            continue
        s = setups(d, {**base, "min_rr": 0.0})
        if len(s.rsi_day) != len(d):
            continue
        o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        r = s.rsi_day
        ema = d["close"].ewm(span=50, adjust=False).mean().to_numpy()
        sma, sma150, sma50 = (d["close"].rolling(n).mean().to_numpy() for n in (20, 150, 50))   # unused by these exits
        tr_ = np.maximum.reduce([h - l, np.abs(h - np.r_[np.nan, c[:-1]]), np.abs(l - np.r_[np.nan, c[:-1]])])
        atr = pd.Series(tr_).rolling(20).mean().to_numpy()
        for stop in STOPS:
            for rname, rr in REWARD.items():
                a = advanced_setups(o, h, l, c, r, s.htf_ok, {**base, "min_rr": rr}, 63.0, 57.0, "green")
                use = a["alert"] if rr else a["signal"]
                sg = [(t, h[t], l[t], np.nan) for t in np.flatnonzero(use)]
                for x in EXITS:
                    for tr in run(d, sg, x, r, s.rsi_week, ema, cost, stop, sma, atr, sma150, sma50):
                        rows.append({"symbol": sym, "stop": stop, "reward": rname, "exit": x, **tr})
    t = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    t.to_csv(OUT / "trades.csv", index=False)
    table = []
    for (e, rw, x), g in t.groupby(["stop", "reward", "exit"]):
        sa, sb, sall = stats(g[g.entry_date < SPLIT]), stats(g[g.entry_date >= SPLIT]), stats(g)
        table.append({"stop": e, "reward": rw, "exit": x,
                      **{k: sall.get(k) for k in ("trades", "win_rate", "avg_R", "total_R", "R_without_top_20",
                                                   "profit_factor", "stocks_positive")}, "avg_return": g["return"].mean(),
                      "stopped_out": float((g.R <= -0.9).mean()),
                      "avg_R_build": sa.get("avg_R"), "avg_R_test": sb.get("avg_R")})
    table = pd.DataFrame(table).sort_values(["exit", "reward", "stop"])
    table.to_csv(OUT / "summary.csv", index=False)
    print(table.to_string(index=False))
    summary = ("GFS 60 first stop: candle low vs swing lows vs fixed % vs ATR. Every stored stock, one position per stock, "
               "costs. Split build 2011-20 / test 2021-26.\n\n" + md_table(table, index=False) + "\n")
    (OUT / "README.md").write_text(summary)
    best = table.sort_values("avg_R_test", ascending=False).iloc[0]
    save_run("gfs60_stops", {f: OUT / f for f in ("summary.csv", "trades.csv")},
             [ROOT / "docs" / "strategies" / "gfs_playbook.md"],
             {"parameters": {**base, "stops": list(STOPS), "reward": REWARD, "exits": list(EXITS)}},
             summary, headline={"trades": int(best.trades), "win_rate": best.win_rate, "avg_R": best.avg_R,
                                "total_R": best.total_R, "profit_factor": best.profit_factor},
             label="GFS 60 first stop width (headline = best out-of-sample); own rules and Malkan 1:3 (both versions)")


if __name__ == "__main__":
    main()
