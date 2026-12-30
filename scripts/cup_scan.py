"""Cup-with-handle scan (William O'Neil, "How to Make Money in Stocks"; checks as in Bulkowski's pattern
encyclopedia), on the stored daily prices (yfinance_prices_daily, adjusted). Nothing is downloaded.

The pattern, on daily candles:
  left lip  a swing high (highest of the 10 candles each side), after a prior rise of >= --prior (30%) from the lowest
            low of the 130 days before it
  cup       7 to 65 weeks wide (35-325 days) from the left lip to the right lip; depth 12-35% below the left lip
            (--max-depth); no high inside the cup above the left lip (+2%); rounded, not a V: the low sits in the
            middle half of the cup and >= 15% of the cup's days close in its bottom third
  right lip the highest high after the cup low, back within 10% of the left lip (at most 5% above it)
  handle    5-30 days after the right lip, a pullback of at most 15% (and <= half the cup depth) that stays in the upper
            half of the cup; volume in the handle below its 50-day average is noted (dry-up, a plus)
  pivot     the right lip's high: buy above it; the natural stop is the handle low
Stages today:
  cup forming   right side building: price back to 80-90% of the left lip, no right lip yet
  cup ready     right lip in, handle not yet 5 days old
  handle        a valid handle: watch for a close above the pivot
  breakout      closed above the pivot in the last --recent days after a valid handle (volume vs 50-day average shown)
Each current cup also shows monthly / weekly / daily RSI (GFS reading) and gfs_ok (monthly and weekly > 60).
--history: every past breakout (a close above the pivot after a valid handle), traded from the next open with the
  stop at the handle low, and how often it reached +10% / +20% before the stop (within 120 days), in R too.

Usage: .venv/bin/python scripts/cup_scan.py [--symbols A,B | --bucket] [--recent 5] [--max-depth 0.35] [--prior 0.30]
       [--history] [--csv out.csv] [--show TRENT:2023-05-26] [--explain TECHM:2026-02-03[:2026-12-30]]
Output: a table of current cups (breakout, handle, ready, forming), sorted by stage and distance to the pivot.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from niftyta.backtest.gfs_video import setups  # noqa: E402
from niftyta.patterns.cup import K, MIN_W, PRIOR_DAYS, STAGE_ORDER, diagnose, figure, load, pivot_highs, stage  # noqa: E402,F401
from niftyta.strategies.base import config  # noqa: E402

def scan(name: str, d: pd.DataFrame, recent: int, max_depth: float, prior: float) -> dict | None:
    h, l, c, v = (d[k].to_numpy(float) for k in ("high", "low", "close", "volume"))
    n = len(c)
    if n < PRIOR_DAYS + MIN_W + K:
        return None
    piv = pivot_highs(h)
    for t in range(n - recent, n):                              # a breakout in the last `recent` days
        prev = stage(h, l, c, v, piv, t - 1, max_depth, prior)
        if prev and prev["stage"] == "handle" and c[t] > prev["pivot"]:
            vol50 = np.nanmean(v[t - 50:t])
            return row(name, d, {**prev, "stage": "breakout", "breakout_day": t,
                                 "breakout_volume_x": round(v[t] / vol50, 1) if vol50 else np.nan}, n - 1)
    now = stage(h, l, c, v, piv, n - 1, max_depth, prior)
    return row(name, d, now, n - 1) if now else None


def row(name: str, d: pd.DataFrame, s: dict, t: int) -> dict:
    ix, c = d.index, d["close"].to_numpy(float)
    return {"symbol": name, "stage": s["stage"], "close": round(c[t], 2), "pivot": round(s["pivot"], 2),
            "to_pivot_%": round((s["pivot"] / c[t] - 1) * 100, 1),
            "handle_low_stop": round(s["handle_low"], 2) if s["handle_days"] else None,
            "risk_%": round((1 - s["handle_low"] / s["pivot"]) * 100, 1) if s["handle_days"] else None,
            "depth_%": round(s["depth"] * 100, 1), "weeks": round(s["width"] / 5), "left_lip": ix[s["left_lip"]].date(),
            "cup_low": ix[s["cup_low"]].date(),
            "right_lip": ix[s["right_lip"]].date() if s["right_lip"] is not None else None,
            "handle_days": s["handle_days"], "dry_volume": s["dry_volume"],
            "breakout": ix[s["breakout_day"]].date() if "breakout_day" in s else None,
            "breakout_vol_x": s.get("breakout_volume_x")}


def gfs_rsi(d: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Monthly, weekly (live) and daily RSI as GFS reads them."""
    s = setups(d, dict(config()["gfs_video"]))
    return s.rsi_month, s.rsi_week, s.rsi_day


def history(name: str, d: pd.DataFrame, max_depth: float, prior: float) -> list[dict]:
    """Every past breakout: close above the pivot the day after a valid handle. Next-open entry, stop = handle low."""
    o, h, l, c, v = (d[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
    n, piv, out, free = len(c), pivot_highs(h), [], 0
    top20 = pd.Series(h).shift(1).rolling(20).max().to_numpy()
    m, w, _ = gfs_rsi(d)
    for t in np.flatnonzero(c > top20):                         # only days that close above the last 20 days' highs
        if t < free or t + 1 >= n:
            continue
        prev = stage(h, l, c, v, piv, t - 1, max_depth, prior)
        if not (prev and prev["stage"] == "handle" and c[t] > prev["pivot"]):
            continue
        e, stop = o[t + 1], prev["handle_low"]
        if e <= stop:
            continue
        risk, best, hit_stop, j = e - stop, 0.0, False, t + 1
        for j in range(t + 1, min(n, t + 121)):
            if l[j] <= stop:
                hit_stop = True
                break
            best = max(best, h[j] / e - 1)
        out.append({"symbol": name, "breakout": d.index[t].date(), "entry": round(e, 2), "stop": round(stop, 2),
                    "risk_%": round(risk / e * 100, 1), "depth_%": round(prev["depth"] * 100, 1),
                    "weeks": round(prev["width"] / 5), "vol_x": round(v[t] / np.nanmean(v[t - 50:t]), 1),
                    "dry_volume": prev["dry_volume"], "best_gain_%": round(best * 100, 1),
                    "best_R": round(best * e / risk, 1), "stopped": hit_stop,
                    "hit_10": best >= 0.10, "hit_20": best >= 0.20,
                    "gfs_ok": bool(m[t] > 60 and w[t] > 60), "year": d.index[t].year})
        free = j + 1
    return out


def show(sym: str, day: str, d: pd.DataFrame) -> Path:
    """Write the interactive chart of one breakout (niftyta.patterns.cup.figure) to reports/ and print its story."""
    fig, i = figure(sym, day, d)
    out = ROOT / "reports" / f"cup_{sym}_{i['breakout'][0]:%Y%m%d}.html"
    fig.write_html(out, include_plotlyjs="cdn")
    print(i)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--symbols", default="")
    ap.add_argument("--bucket", action="store_true", help="only the 205 backtest-bucket stocks")
    ap.add_argument("--recent", type=int, default=5, help="breakouts in the last N days count as current")
    ap.add_argument("--max-depth", type=float, default=0.35)
    ap.add_argument("--prior", type=float, default=0.30, help="rise before the left lip")
    ap.add_argument("--history", action="store_true", help="also test every past breakout")
    ap.add_argument("--csv", default=None)
    ap.add_argument("--explain", default=None, metavar="SYMBOL:LEFT_LIP[:DAY]",
                    help="check a possible cup rule by rule and chart it (why is / isn't it a cup)")
    ap.add_argument("--show", default=None, metavar="SYMBOL:YYYY-MM-DD", help="chart one breakout (interactive HTML)")
    a = ap.parse_args()
    if a.explain:
        sym, lip, *rest = a.explain.split(":")
        fig, checks, parts = diagnose(sym, load([sym])[sym], lip, rest[0] if rest else None)
        for name, ok, x in checks:
            print(f"{'pass' if ok else 'FAIL'}  {name}: {x}")
        print(parts)
        out = ROOT / "reports" / f"cup_check_{sym}_{lip}.html"
        fig.write_html(out, include_plotlyjs="cdn")
        print(out)
        return
    if a.show:
        sym, day = a.show.split(":")
        print(show(sym, day, load([sym])[sym]))
        return
    syms = [s for s in a.symbols.split(",") if s] or None
    if a.bucket:
        from niftyta.universe import bucket_symbols
        syms = bucket_symbols()
    data = load(syms)
    rows = []
    for s, d in data.items():
        r = scan(s, d, a.recent, a.max_depth, a.prior)
        if r:
            m, w, dy = gfs_rsi(d)
            r.update(rsi_month=round(m[-1], 1), rsi_week=round(w[-1], 1), rsi_day=round(dy[-1], 1),
                     gfs_ok=bool(m[-1] > 60 and w[-1] > 60))
            rows.append(r)
    t = pd.DataFrame(rows)
    latest = max(d.index[-1] for d in data.values())
    print(f"Cup-with-handle scan, {len(data)} stocks, prices to {latest.date()}")
    if t.empty:
        print("no cups found")
    else:
        t = t.sort_values(["stage", "to_pivot_%"], key=lambda s: s.map(STAGE_ORDER) if s.name == "stage" else s.abs())
        print(t.groupby("stage", sort=False).size().to_string())
        print(t.to_string(index=False))
        if a.csv:
            t.to_csv(a.csv, index=False)
    if a.history:
        hist = pd.DataFrame([x for s, d in data.items() for x in history(s, d, a.max_depth, a.prior)])
        if hist.empty:
            print("\nno past breakouts")
            return
        out = ROOT / "reports" / "cup_history.csv"
        hist.to_csv(out, index=False)
        print(f"\nPast breakouts: {len(hist)} in {hist.symbol.nunique()} stocks (all in {out.relative_to(ROOT)})")
        print(f"  reached +10% before the stop: {hist.hit_10.mean():.0%}; +20%: {hist.hit_20.mean():.0%}; "
              f"stopped at the handle low within 120 days: {hist.stopped.mean():.0%}")
        print(f"  median risk to the handle low {hist['risk_%'].median():.1f}%, median best move "
              f"{hist['best_gain_%'].median():.1f}% ({hist.best_R.median():.1f}R)")
        for col, label in (("dry_volume", "handle volume dried up"), ("vol_x", "breakout volume >= 1.4x"),
                           ("gfs_ok", "monthly and weekly RSI > 60 (GFS)")):
            m = hist[col] >= 1.4 if col == "vol_x" else hist[col]
            for flag, g in hist.groupby(m):
                print(f"  {label} {'yes' if flag else 'no '}: {len(g):4d} breakouts, +10% {g.hit_10.mean():.0%}, "
                      f"+20% {g.hit_20.mean():.0%}")


if __name__ == "__main__":
    main()
