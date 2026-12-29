"""Test the "precautionary trade" variant of GFS 40 (journal 51, ICICIBANK 7 Oct 2021) on every stored stock.

Variant: a GFS 40 signal (first alert or re-alert) whose reward to the pullback top is between 2.5 and 3 (so the
playbook skips it), taken anyway when the weekly RSI (live) also turns up from about 60 on the same candle: it was
58-62 on one of the 3 days before and is higher today. Managed as a new-high trade: buy stop above the signal
candle (2 days, cancelled if its low breaks first), stop at its low, no target, 3-candle trail once +1R is reached.

Every signal is judged as its own trade (no one-position limit), in R, before costs. Groups compared:
  A  rr 2.5-3, weekly turned up from 60   (the variant)
  B  rr 2.5-3, no weekly turn             (control: is the weekly confluence what matters?)
  C  rr >= 3                              (what the playbook already takes), same management
Each group also with the fixed target at the pullback top instead of the trail.

Usage: .venv/bin/python scripts/gfs_precaution.py
Output: reports/gfs_precaution/ and a saved run in docs/results/gfs_precaution_<date>_<time>/ (runs.csv).
"""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from niftyta.backtest.gfs_video import setups  # noqa: E402
from niftyta.data.store import DEFAULT_DB  # noqa: E402
from niftyta.reporting.run_record import md_table, save_run  # noqa: E402
from niftyta.strategies.base import config  # noqa: E402

OUT = ROOT / "reports" / "gfs_precaution"
RR_LOW, W_LOW, W_HIGH, LOOK = 2.5, 58.0, 62.0, 3


def trade(o, h, l, c, t, target, valid=2, trail=3):
    """(R with the trail from +1R, R with the fixed target) for the signal candle t, or None if never filled."""
    entry, sl0 = h[t], l[t]
    risk = entry - sl0
    if risk <= 0:
        return None
    k, fill = t + 1, None
    while k < len(o) and k <= t + valid:
        if o[k] >= entry:
            fill = o[k]
        elif l[k] <= sl0:
            return None
        elif h[k] >= entry:
            fill = entry
        if fill is not None:
            break
        k += 1
    if fill is None:
        return None
    r = fill - sl0
    out = []
    for use_target in (False, True):
        sl, on, res = sl0, False, None
        for j in range(k, len(o)):
            if j > k and o[j] <= sl:
                res = o[j]; break
            if l[j] <= sl:
                res = sl; break
            if use_target and h[j] >= target:
                res = max(o[j], target) if j > k else target; break
            if not use_target:
                if h[j] >= fill + r:
                    on = True
                if on and j + 1 >= trail:
                    sl = max(sl, l[j + 1 - trail:j + 1].min())
        if res is None:
            res = c[-1]
        out.append((res - fill) / r)
    return tuple(out)


def main() -> None:
    cfg = {**config()["gfs_video"], "realert": True}
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as con:
        prices = con.execute("SELECT symbol, date, open, high, low, close, adj_close, volume "
                             "FROM yfinance_prices_daily ORDER BY symbol, date").df()
    prices["date"] = pd.to_datetime(prices["date"])
    rows = []
    for sym, d in prices.groupby("symbol"):
        d = d.set_index("date").dropna(subset=["open", "high", "low", "close"])
        if len(d) < 300:
            continue
        s = setups(d, cfg)
        o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        if len(o) != len(s.signal):
            continue
        w = s.rsi_week
        for t in np.flatnonzero(s.signal):
            rr = s.rr[t]
            if np.isnan(rr) or rr < RR_LOW or t < LOOK:
                continue
            before = w[t - LOOK:t]
            turned = bool(w[t] > w[t - 1] and np.nanmin(before) <= W_HIGH and np.nanmin(before) >= W_LOW)
            group = "C rr>=3" if rr >= cfg["min_rr"] else ("A rr2.5-3 weekly turn" if turned else "B rr2.5-3 no turn")
            res = trade(o, h, l, c, t, s.target[t])
            rows.append({"symbol": sym, "date": d.index[t].date(), "group": group, "rr": round(rr, 2),
                         "realert": bool(s.realert[t]), "weekly": round(w[t], 1), "filled": res is not None,
                         "R_trail": None if res is None else round(res[0], 3),
                         "R_target": None if res is None else round(res[1], 3)})
    df = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "signals.csv", index=False)
    f = df[df.filled]

    def stats(x: pd.Series) -> dict:
        x = x.dropna()
        win, loss = x[x > 0].sum(), -x[x < 0].sum()
        return {"trades": len(x), "win_rate": round((x > 0).mean(), 3) if len(x) else np.nan,
                "avg_R": round(x.mean(), 3) if len(x) else np.nan, "total_R": round(x.sum(), 1),
                "R_without_best_5": round(x.sort_values().iloc[:-5].sum(), 1) if len(x) > 5 else np.nan,
                "profit_factor": round(win / loss, 2) if loss else np.nan}

    table = pd.DataFrame([{"group": g, "exit": e, "signals": int((df.group == g).sum()), **stats(f[f.group == g][col])}
                          for g in sorted(df.group.unique()) for e, col in (("trail from +1R", "R_trail"),
                                                                            ("target", "R_target"))])
    table.to_csv(OUT / "summary.csv", index=False)
    print(table.to_string(index=False))
    a = table[(table.group.str.startswith("A")) & (table.exit == "trail from +1R")].iloc[0]
    summary = ("Precautionary GFS 40 trade (journal 51): rr 2.5-3 to the pullback top, weekly RSI (live) turned up "
               f"from {W_LOW:g}-{W_HIGH:g} within {LOOK} days, re-alerts on. Each signal as its own trade, R before "
               "costs.\n\n" + md_table(table, index=False) + "\n")
    (OUT / "README.md").write_text(summary)
    save_run("gfs_precaution", {"summary.csv": OUT / "summary.csv", "signals.csv": OUT / "signals.csv"},
             [ROOT / "docs" / "strategies" / "gfs_playbook.md"],
             {"parameters": {**cfg, "rr_low": RR_LOW, "weekly_band": [W_LOW, W_HIGH], "weekly_look": LOOK}},
             summary, headline={"trades": int(a.trades), "win_rate": a.win_rate, "avg_R": a.avg_R,
                                "total_R": a.total_R, "R_without_best_5": a.R_without_best_5,
                                "profit_factor": a.profit_factor},
             label="precautionary GFS 40: rr 2.5-3 with the weekly turning up from 60, trail from +1R")


if __name__ == "__main__":
    main()
