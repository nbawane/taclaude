"""GFS 60: buy when daily RSI takes support at 60, or while it stays above 60? Every stored stock, one position at a
time per stock, costs, R from the first stop (scripts/trend_study.py's simulator). Monthly and weekly RSI above 60
(live) in every variant; buy-stop above the green turn candle, stop at its low, 2 days, cancelled if its low breaks.

Variants (daily RSI):
  dip 57-63   dips from 63+ into 57-63, never closes below 57, turns up (the current GFS 60)
  dip 55-63   the same, allowing a deeper dip to 55
  dip 60-63   the dip holds 60 itself (lowest close 60-63)
  dip 63-70   a shallow dip from 70+ that stays above 63 ("being above 60")
  cross 60    RSI closes back above 60 from below on a green candle (momentum, like 5 Nov 2026)
Exits: daily RSI < 40, weekly RSI < 60, 3-candle trail from +1R.

Usage: .venv/bin/python scripts/gfs60_variants.py   Output: reports/gfs60_variants/ + a saved run (runs.csv).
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

OUT = ROOT / "reports" / "gfs60_variants"
DIPS = {"dip 57-63": (63, 57), "dip 55-63": (63, 55), "dip 60-63": (63, 60), "dip 63-70": (70, 63)}
EXITS = ("rsi_40", "weekly_60", "trail3_1R")


def main() -> None:
    cfg = {**config()["gfs_video"], "realert": False, "min_rr": 0.0}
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
        s = setups(d, cfg)
        if len(s.rsi_day) != len(d):
            continue
        o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        r = s.rsi_day
        sig = {}
        for name, (top, low) in DIPS.items():
            a = advanced_setups(o, h, l, c, r, s.htf_ok, cfg, top, low)
            sig[name] = [(t, h[t], l[t]) for t in np.flatnonzero(a["signal"])]
        with np.errstate(invalid="ignore"):
            cross = s.htf_ok & (c > o) & (r >= 60) & (np.r_[np.nan, r[:-1]] < 60)
        sig["cross 60"] = [(t, h[t], l[t]) for t in np.flatnonzero(cross)]
        ema = d["close"].ewm(span=50, adjust=False).mean().to_numpy()
        for name, sg in sig.items():
            for x in EXITS:
                for tr in run(d, sg, x, r, s.rsi_week, ema, cost):
                    rows.append({"symbol": sym, "entry": name, "exit": x, **tr})
    t = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    t.to_csv(OUT / "trades.csv", index=False)
    table = []
    for (e, x), g in t.groupby(["entry", "exit"]):
        sa, sb, sall = stats(g[g.entry_date < SPLIT]), stats(g[g.entry_date >= SPLIT]), stats(g)
        yrs = g.groupby(g.entry_date.dt.year).R.sum()
        table.append({"entry": e, "exit": x, **{k: sall.get(k) for k in ("trades", "win_rate", "avg_R", "median_R",
                                                                          "total_R", "R_without_top_20",
                                                                          "profit_factor", "stocks_positive",
                                                                          "avg_days")},
                      "avg_R_build": sa.get("avg_R"), "avg_R_test": sb.get("avg_R"),
                      "losing_years": int((yrs < 0).sum())})
    table = pd.DataFrame(table).sort_values(["exit", "entry"])
    table.to_csv(OUT / "summary.csv", index=False)
    print(table.to_string(index=False))
    summary = ("GFS 60 entry variants (support at 60 vs staying above 60), every stored stock, one position per stock, "
               "costs. Split build 2011-20 / test 2021-26.\n\n" + md_table(table, index=False) + "\n")
    (OUT / "README.md").write_text(summary)
    best = table.sort_values("avg_R_test", ascending=False).iloc[0]
    save_run("gfs60_variants", {f: OUT / f for f in ("summary.csv", "trades.csv")},
             [ROOT / "docs" / "strategies" / "gfs_playbook.md"],
             {"parameters": {**cfg, "dips": {k: list(v) for k, v in DIPS.items()}, "exits": list(EXITS)}},
             summary, headline={"trades": int(best.trades), "win_rate": best.win_rate, "avg_R": best.avg_R,
                                "total_R": best.total_R, "profit_factor": best.profit_factor},
             label=f"GFS 60: support at 60 vs above 60 (headline = best out-of-sample: {best.entry} + {best.exit})")


if __name__ == "__main__":
    main()
