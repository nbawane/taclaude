"""Minervini VCP scan and backtest on the stored daily prices (adjusted). Nothing is downloaded. Minervini's rules
only: docs/strategies/vcp.md, code niftyta.patterns.minervini.vcp_setup (the same as the Strategy Tester's
"Minervini VCP").

Scan (every stock, trend template true incl. relative strength rank >= 70):
  setting up   a valid VCP on the last close: >= 2 contractions, each smaller than the one before, highs flat or lower,
               first <= 35%, last <= 10%, last contraction's volume below the 50-day average, stop (last contraction
               low) <= 10% below the pivot. Buy-stop at the pivot.
  breakout     a day in the last --recent days whose high crossed the pivot of the setup the day before.
--backtest     every VCP trade 2011-2026, one position per stock: buy-stop at the pivot (or the open if it gaps above;
               skipped if the gap makes the risk > 10%), stop at the last contraction's low, exit on a close below the
               50- and the 150-day SMA (both tested; Minervini gives no fixed exit), costs included. Writes
               reports/vcp_backtest/trades.csv (portfolio_sim.py format: entry vcp_m, stop contraction) and saves the run
               (docs/results/, runs.csv). Money: portfolio_sim.py --trades reports/vcp_backtest/trades.csv
               --combo vcp_m,sma50_close,contraction --risk 0.005 --cap 0.08

Usage: .venv/bin/python scripts/vcp_scan.py [--symbols A,B | --bucket] [--recent 5] [--max-to-pivot 8] [--csv out.csv]
       .venv/bin/python scripts/vcp_scan.py --backtest [--bucket] [--label "..."]
       .venv/bin/python scripts/vcp_scan.py --show PHOENIXLTD[:2026-12-28]   (interactive chart of one VCP breakout)
       .venv/bin/python scripts/vcp_scan.py --weekly SYM --legs HIGHDATE:LOWDATE,... [--start] [--note "DATE=text"]
           (weekly explainer; refused if the contraction highs rise)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from niftyta.patterns import minervini as mv  # noqa: E402
from niftyta.patterns.cup import load  # noqa: E402


def scan(sym: str, d: pd.DataFrame, recent: int, max_to_pivot: float) -> dict | None:
    o, h, l, c, v = (d[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
    n = len(c)
    if n < 260:
        return None
    tt = mv.trend_template(c, mv.rs_percentile(d["close"]))
    setups = mv.vcp_setups(h, l, c, v, tt)
    base = {"symbol": sym, "close": round(c[-1], 2)}

    def row(x: dict) -> dict:
        return {"pivot": round(x["pivot"], 2), "stop": round(x["stop"], 2), "risk_%": round(x["risk"] * 100, 1),
                "contractions": " > ".join(f"{dd:.1%}" for dd in x["depths"]),
                "last_contraction_vol_x": round(x["last_vol_x"], 2)}
    for t in sorted(setups, reverse=True):
        if n - 1 - recent <= t < n - 1 and h[t + 1] > setups[t]["pivot"]:
            x = setups[t]
            stage = "breakout, stopped" if l[t + 1:].min() <= x["stop"] else "breakout"
            return {**base, "stage": stage, "breakout": d.index[t + 1].date(),
                    "bought": round(max(o[t + 1], x["pivot"]), 2), **row(x)}
    x = setups.get(n - 1)
    if x is None or (x["pivot"] / c[-1] - 1) * 100 > max_to_pivot:
        return None
    return {**base, "stage": "setting up", "breakout": None, "to_pivot_%": round((x["pivot"] / c[-1] - 1) * 100, 1),
            **row(x)}


def backtest(data: dict, label: str) -> None:
    """Every VCP trade per stock (one at a time), exits sma50_close and sma150_close; saves the run."""
    from niftyta.backtest.costs import buy_cost_rate, load_costs, sell_cost_rate
    from niftyta.reporting.run_record import save_run
    c_ = load_costs()
    buy_r, sell_r, slip = buy_cost_rate(c_), sell_cost_rate(c_), c_["slippage_per_side"]
    rows = []
    for i, (sym, d) in enumerate(data.items()):
        if len(d) < 260:
            continue
        o, h, l, c, v = (d[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
        tt = mv.trend_template(c, mv.rs_percentile(d["close"]))
        setups = mv.vcp_setups(h, l, c, v, tt)
        rs126 = d["close"].pct_change(126).to_numpy()
        sma = {n_: pd.Series(c).rolling(n_).mean().to_numpy() for n_ in (50, 150)}
        for ex, n_ in (("sma50_close", 50), ("sma150_close", 150)):
            free = 0
            for t in sorted(setups):
                k = t + 1
                x = setups[t]
                if k < free or k >= len(c) or h[k] <= x["pivot"]:
                    continue
                fill = max(o[k], x["pivot"])
                if (fill - x["stop"]) / fill > 0.10:
                    continue
                px, sl = fill * (1 + slip), x["stop"]
                out, j = None, k
                if l[k] <= sl:
                    out, j = sl, k                     # stopped the same day
                while out is None and j + 1 < len(c):
                    j += 1
                    if l[j] <= sl:
                        out = min(o[j], sl)
                    elif c[j] < sma[n_][j] and j + 1 < len(c):
                        j += 1
                        out = o[j]
                still_open = out is None
                if still_open:
                    out = c[-1]                        # still open: marked at the last close
                ret = (out * (1 - slip) * (1 - sell_r)) / (px * (1 + buy_r)) - 1
                risk = (px - sl) / px
                rows.append({"symbol": sym, "entry": "vcp_m", "exit": ex, "stop": "contraction",
                             "entry_date": d.index[k].date(), "exit_date": d.index[j].date(), "R": ret / risk,
                             "return": ret, "risk_pct": risk, "days": (d.index[j] - d.index[k]).days,
                             "rs126": rs126[t], "open_at_end": still_open})
                free = j + 1
        if i % 100 == 0:
            print(f"{i}/{len(data)} stocks", flush=True)
    t = pd.DataFrame(rows)
    out_dir = ROOT / "reports" / "vcp_backtest"
    out_dir.mkdir(parents=True, exist_ok=True)
    t.to_csv(out_dir / "trades.csv", index=False)
    t["year"] = pd.to_datetime(t.entry_date).dt.year
    summ = []
    for ex, g in t.groupby("exit"):
        win, loss = g["return"][g["return"] > 0].sum(), -g["return"][g["return"] <= 0].sum()
        early, late = g[g.year <= 2021], g[g.year >= 2022]
        summ.append({"exit": ex, "trades": len(g), "win_rate": round((g["return"] > 0).mean(), 3),
                     "avg_return_%": round(g["return"].mean() * 100, 2), "avg_R": round(g.R.mean(), 2),
                     "median_risk_%": round(g.risk_pct.median() * 100, 1),
                     "profit_factor": round(win / loss, 2) if loss else np.nan,
                     "avg_%_2011_21": round(early["return"].mean() * 100, 2),
                     "avg_%_2022_26": round(late["return"].mean() * 100, 2),
                     "stocks_positive_%": round((g.groupby("symbol")["return"].sum() > 0).mean() * 100),
                     "avg_days": round(g.days.mean())})
    s = pd.DataFrame(summ)
    s.to_csv(out_dir / "summary.csv", index=False)
    print(s.to_string(index=False))
    best = s.sort_values("avg_return_%").iloc[-1]
    folder = save_run("vcp_minervini", {"summary.csv": out_dir / "summary.csv", "trades.csv": out_dir / "trades.csv"},
                      [ROOT / "docs" / "strategies" / "vcp.md"],
                      {"parameters": {"rules": "Minervini only (vcp_setup)", "stocks": len(data),
                                      "exits": ["sma50_close", "sma150_close"], "max_risk": 0.10}},
                      "Minervini VCP, his rules only, every stock, one position per stock, costs.\n\n"
                      + "```\n" + s.to_string(index=False) + "\n```\n",
                      headline={"trades": int(best.trades), "win_rate": best.win_rate, "avg_R": best.avg_R,
                                "profit_factor": best.profit_factor}, label=label)
    print(folder)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--symbols", default="")
    ap.add_argument("--bucket", action="store_true")
    ap.add_argument("--recent", type=int, default=5)
    ap.add_argument("--max-to-pivot", type=float, default=8.0, help="setting up: at most this %% below the pivot")
    ap.add_argument("--csv", default=None)
    ap.add_argument("--weekly", default=None, metavar="SYMBOL", help="weekly VCP explainer chart; needs --legs")
    ap.add_argument("--legs", default="", help="contractions as HIGHDATE:LOWDATE,HIGHDATE:LOWDATE,...")
    ap.add_argument("--start", default=None, help="weekly chart: first date shown")
    ap.add_argument("--note", action="append", help="weekly chart: DATE=text label on that day's high")
    ap.add_argument("--backtest", action="store_true", help="every VCP trade 2011-2026 (Minervini rules)")
    ap.add_argument("--label", default="Minervini VCP, his rules only")
    ap.add_argument("--show", default=None, metavar="SYMBOL[:YYYY-MM-DD]", help="chart a VCP breakout (interactive)")
    a = ap.parse_args()
    if a.weekly:
        sym = a.weekly
        legs = [tuple(x.split(":")) for x in a.legs.split(",")]
        notes = [tuple(x.split("=", 1)) for x in a.note] if a.note else None
        fig = mv.weekly_figure(sym, load([sym])[sym], legs, a.start, notes)
        out = ROOT / "reports" / f"vcp_weekly_{sym}.html"
        fig.write_html(out, include_plotlyjs="cdn")
        print(out)
        return
    if a.show:
        sym, _, day = a.show.partition(":")
        fig, info = mv.figure(sym, load([sym])[sym], day or None)
        out = ROOT / "reports" / f"vcp_{sym}_{info['breakout']:%Y%m%d}.html"
        fig.write_html(out, include_plotlyjs="cdn")
        for k, val in info.items():
            print(f"{k}: {val}")
        print(out)
        return
    syms = [s for s in a.symbols.split(",") if s] or None
    if a.bucket:
        from niftyta.universe import bucket_symbols
        syms = bucket_symbols()
    data = load(syms)
    if a.backtest:
        backtest(data, a.label)
        return
    rows = []
    for s, d in data.items():
        r = scan(s, d, a.recent, a.max_to_pivot)
        if r:
            r["rs_rank"] = round(float(mv.rs_percentile(d["close"])[-1]) * 100)
            rows.append(r)
    latest = max(d.index[-1] for d in data.values())
    print(f"Minervini VCP scan, {len(data)} stocks, prices to {latest.date()}")
    t = pd.DataFrame(rows)
    if t.empty:
        print("no VCP setups")
        return
    t = t.sort_values(["stage", "risk_%"], key=lambda s: s.map({"breakout": 0, "breakout, stopped": 1, "setting up": 2})
                      if s.name == "stage" else s)
    print(t.groupby("stage", sort=False).size().to_string())
    print(t.dropna(axis=1, how="all").to_string(index=False))
    if a.csv:
        t.to_csv(a.csv, index=False)


if __name__ == "__main__":
    main()
