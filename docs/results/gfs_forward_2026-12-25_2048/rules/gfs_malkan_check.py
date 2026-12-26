"""Nifty Bank: GFS entries Malkan teaches vs the ones he does not (docs/research/malkan_advanced_gfs.md).

Malkan's entries: value (daily RSI holds 40; with the 38 floor and the 40 cross), advanced (daily holds 60, 57-63),
and a re-cross of 60 after the daily paused at 60. Not his: a straight cross of 60 out of the 40-60 range, and the
day the weekly or monthly turns above 60 while the daily is already above 60.
Every signal traded on its own with each exit, then one position at a time for each set.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from gfs_exits import load  # noqa: E402
from niftyta.backtest import gfs_advanced as ga  # noqa: E402
from niftyta.backtest.gfs_video import setups  # noqa: E402
from niftyta.reporting.run_record import md_table, save_run  # noqa: E402

SYMBOL = "Nifty Bank"
VARIANT = {"support": 38, "cross": True, "on_close": False}
EXITS = ("rsi_55", "trail_3", "weekly_60")
PAUSE = {"lookback": 10, "floor": 55.0}
OUT = ROOT / "reports" / "gfs_malkan_check"


def breakout_kind(rsi: np.ndarray, i: int, lookback: int = PAUSE["lookback"], floor: float = PAUSE["floor"]) -> str:
    """Why the breakout on day i fired: 'htf turned on' (daily already >= 60 yesterday), 're-cross after pause'
    (a close >= 60 within `lookback` days, and the dip since then stayed >= `floor`), else 'straight cross'."""
    if rsi[i - 1] >= 60:
        return "htf turned on"
    back = rsi[max(0, i - lookback):i]
    above = np.flatnonzero(back >= 60)
    if len(above) and np.nanmin(back[above[-1]:]) >= floor:
        return "re-cross after pause"
    return "straight cross"


def signals(d: pd.DataFrame) -> tuple[dict, object]:
    s = setups(d, {**ga._VALUE, "support": VARIANT["support"], "htf_on_close": VARIANT["on_close"]})
    o, c = d["open"].to_numpy(float), d["close"].to_numpy(float)
    htf_ok = (s.rsi_month > ga.ADV["htf"]) & (s.rsi_week > ga.ADV["htf"])
    value = s.signal | ga.cross_40_signals(s.rsi_day, o, c, htf_ok)
    adv = ga.advanced_signals(s.rsi_day, o, c, htf_ok)
    brk = ga.breakout_signals(s.rsi_day, o, c, htf_ok)
    kinds = {k: np.zeros(len(d), bool) for k in ("re-cross after pause", "straight cross", "htf turned on")}
    for i in np.flatnonzero(brk):
        kinds[breakout_kind(s.rsi_day, i)][i] = True
    return {"GFS 40 (value)": value, "GFS 60 (advanced)": adv, **{f"breakout: {k}": v for k, v in kinds.items()}}, s


def per_signal(d: pd.DataFrame, sig: dict, s) -> pd.DataFrame:
    o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    rows = []
    for name, arr in sig.items():
        for i in np.flatnonzero(arr):
            e, px = ga._fill(i, o, h, l)
            base = {"entry_type": name, "signal_date": d.index[i].date(), "rsi_day": round(s.rsi_day[i], 1)}
            if e is None or px - l[i] <= 0:
                rows.append({**base, "exit_kind": "", "status": "not filled"})
                continue
            for kind in EXITS:
                out = ga._exit(kind, e, px, l[i], o, h, l, c, s.rsi_day, s.rsi_week)
                if out is None:
                    rows.append({**base, "exit_kind": kind, "status": "open"})
                    continue
                x, xp, why = out
                rows.append({**base, "exit_kind": kind, "status": "closed", "entry_date": d.index[e].date(),
                             "entry": round(px, 2), "stop": round(l[i], 2), "exit_date": d.index[x].date(),
                             "exit": round(xp, 2), "why": why, "R": round((xp - px) / (px - l[i]), 2),
                             "days": int(x - e)})
    return pd.DataFrame(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    d = load()[1][SYMBOL].dropna(subset=["open", "high", "low", "close"])
    sig, s = signals(d)
    t = per_signal(d, sig, s)
    t.to_csv(OUT / "trades.csv", index=False)
    closed = t[t.status == "closed"]
    counts = t.drop_duplicates(["entry_type", "signal_date"]).groupby("entry_type") \
              .agg(signals=("status", "size"), not_filled=("status", lambda x: (x == "not filled").sum()))
    g = closed.groupby(["entry_type", "exit_kind"])["R"]
    tab = pd.DataFrame({"trades": g.size(), "wins": g.apply(lambda r: int((r > 0).sum())),
                        "sum_R": g.sum().round(2), "avg_R": g.mean().round(2), "best_R": g.max()}).reset_index()
    malkan = ["GFS 40 (value)", "GFS 60 (advanced)", "breakout: re-cross after pause"]
    closed = closed.assign(group=np.where(closed.entry_type.isin(malkan), "Malkan's", "not Malkan's"))
    # a re-cross and a GFS 60 signal can fall on the same day: count that trade once
    closed = closed.drop_duplicates(["group", "signal_date", "exit_kind"])
    g2 = closed.groupby(["group", "exit_kind"])["R"]
    grp = pd.DataFrame({"trades": g2.size(), "wins": g2.apply(lambda r: int((r > 0).sum())),
                        "sum_R": g2.sum().round(2), "avg_R": g2.mean().round(2)}).reset_index()
    # one position at a time, exit rsi_55, all capital
    seq = []
    any_m = np.logical_or.reduce([sig[k] for k in malkan])
    any_all = np.logical_or.reduce(list(sig.values()))
    for name, arr in (("Malkan's only", any_m), ("Malkan's + the rest", any_all)):
        r = ga.simulate(d, arr, np.zeros(len(d), bool), s.rsi_day, s.rsi_week, exit_kind="rsi_55")
        tr = r.trades
        seq.append({"set": name, "trades": len(tr), "wins": int((tr["R"] > 0).sum()),
                    "sum_R": round(tr["R"].sum(), 2), "profit_%": round((r.equity.iloc[-1] / 1e5 - 1) * 100, 1)})
    seq = pd.DataFrame(seq)
    for k, v in {"counts": counts, "by_entry": tab, "by_group": grp, "one_at_a_time": seq}.items():
        v.to_csv(OUT / f"{k}.csv")
    summary = f"""# Nifty Bank: Malkan's GFS entries vs the rest

{('Run note: ' + args.label + chr(10) + chr(10)) if args.label else ''}Data {d.index[0].date()} to \
{d.index[-1].date()}. Monthly and weekly RSI above 60 for all. Value: daily holds 40 (floor 38, plus the 40 cross).
Advanced: pullback from 63 holds 57-63. Breakout (all three RSI above 60 on a green candle) split by how it fired:
re-cross after a pause at 60 (a close >= 60 in the last {PAUSE['lookback']} days, dip stayed >= {PAUSE['floor']}),
straight cross (from below), htf turned on (daily already above 60). Buy stop above the signal candle (2 days),
first stop below it. Exits: {', '.join(f'`{k}` = {ga.EXITS[k]}' for k in EXITS)}. No costs in R.

## Signals

{md_table(counts)}

## Each signal on its own

{md_table(tab, index=False)}

## Grouped

{md_table(grp, index=False)}

## One position at a time (exit: daily RSI below 55, costs included)

{md_table(seq, index=False)}
"""
    save_run("gfs_malkan_check", {f"{k}.csv": OUT / f"{k}.csv" for k in
                                  ("trades", "counts", "by_entry", "by_group", "one_at_a_time")},
             [ROOT / "src" / "niftyta" / "backtest" / "gfs_advanced.py",
              ROOT / "docs" / "research" / "malkan_advanced_gfs.md"],
             {"symbol": SYMBOL, "variant": VARIANT, "exits": list(EXITS), "pause": PAUSE,
              "data": "index_daily"}, summary,
             headline={f"{r.group}|{r.exit_kind}": r.sum_R for r in grp.itertuples()}, label=args.label)
    print(summary)


if __name__ == "__main__":
    main()
