"""Which stocks have a GFS 40, GFS 50 or GFS 60 signal now, and what state is the order in?

Reads the stored daily prices (run scripts/sync_daily.py / fetch_yfinance_daily.py first if they are old) and applies
the lab rules (niftyta.backtest.gfs_video.variant_signals): monthly and weekly RSI above 60 (live), daily RSI pullback,
green candle with RSI up. For each signal in the last N days it replays the buy-stop (valid 2 days, cancelled if the
candle's low breaks first) and reports: pending / filled / cancelled / expired. Also lists stocks waiting (pullback
holding, no green turn yet).

Usage: .venv/bin/python scripts/gfs_today.py [--days 5] [--variants gfs40,gfs50,gfs60_any] [--symbols A,B]
Output: printed tables and reports/gfs_today.csv.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from niftyta.backtest.gfs_advanced import advanced_state  # noqa: E402
from niftyta.backtest.gfs_video import variant_signals  # noqa: E402
from niftyta.data.store import DEFAULT_DB  # noqa: E402
from niftyta.strategies.base import config  # noqa: E402

LABEL = {"gfs40": "GFS 40", "gfs50": "GFS 50", "gfs60_any": "GFS 60"}
VALID = 2


def order_state(o, h, l, t: int, last: int) -> tuple[str, float | None, int | None]:
    """State of the buy stop above candle t's high with the stop at its low, as of day `last`."""
    trigger, floor = h[t], l[t]
    for k in range(t + 1, min(t + 1 + VALID, last + 1)):
        if o[k] >= trigger:
            return "filled", float(o[k]), k
        if l[k] <= floor:
            return "cancelled (low broke first)", None, k
        if h[k] >= trigger:
            return "filled", float(trigger), k
    return ("expired unfilled" if last - t >= VALID else "pending"), None, None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=5)
    ap.add_argument("--variants", default="gfs40,gfs50,gfs60_any")
    ap.add_argument("--symbols", default="")
    a = ap.parse_args()
    variants = tuple(v for v in a.variants.split(",") if v)
    only = {s for s in a.symbols.split(",") if s}
    cfg = config()["gfs_video"]
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as con:
        px = con.execute("SELECT symbol, date, open, high, low, close FROM yfinance_prices_daily "
                         "ORDER BY symbol, date").df()
    px["date"] = pd.to_datetime(px["date"])
    newest = px["date"].max()
    names = {}
    try:
        lst = pd.read_csv(ROOT / "data" / "reference" / "ind_nifty500list.csv")
        names = dict(zip(lst["Symbol"], lst["Company Name"]))
    except OSError:
        pass
    sig_rows, wait_rows = [], []
    for sym, d in px.groupby("symbol"):
        if only and sym not in only:
            continue
        d = d.set_index("date").dropna(subset=["open", "high", "low", "close"])
        if len(d) < 400 or d.index[-1] < newest - pd.Timedelta(days=5):
            continue
        sig, s = variant_signals(d, cfg, variants)
        if len(s.rsi_day) != len(d):
            continue
        o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
        last = len(d) - 1
        for v in variants:
            hits = np.flatnonzero(sig[v][0][max(0, last - a.days + 1):]) + max(0, last - a.days + 1)
            for t in hits:
                state, px_in, k = order_state(o, h, l, t, last)
                sig_rows.append({"variant": LABEL.get(v, v), "symbol": sym, "company": names.get(sym, ""),
                                 "signal_date": d.index[t].date(), "age": last - t, "buy_above": h[t],
                                 "stop_candle_low": l[t], "stop_8pct": round(h[t] * 0.92, 2), "last_close": c[last],
                                 "state": state, "filled_at": px_in, "monthly": s.rsi_month[last],
                                 "weekly": s.rsi_week[last], "daily": s.rsi_day[last]})
            fresh = len(hits) and hits[-1] >= last - a.days + 1
            if v == "gfs60_any":
                _, low_now = advanced_state(s.rsi_day, o, c, s.htf_ok)
                wait = s.htf_ok[last] and 57 <= low_now[last] < 63 and not fresh
            else:
                lo, hi = (50, 55) if v == "gfs50" else (cfg["support"], cfg["near_support"])
                low = s.pullback_low[last]
                wait = bool(s.htf_ok[last]) and bool(s.holding[last] if v == "gfs40" else lo <= low <= hi) and not fresh
            if wait:
                wait_rows.append({"variant": LABEL.get(v, v), "symbol": sym, "company": names.get(sym, ""),
                                  "last_close": c[last], "monthly": s.rsi_month[last], "weekly": s.rsi_week[last],
                                  "daily": s.rsi_day[last]})
    sigs, waits = pd.DataFrame(sig_rows), pd.DataFrame(wait_rows)
    pd.set_option("display.width", 220)
    print(f"Data to {newest:%d %b %Y}. Signals in the last {a.days} trading days; 'pending' = order still live.")
    for v in variants:
        name = LABEL.get(v, v)
        x = sigs[sigs.variant == name].sort_values(["age", "symbol"]) if len(sigs) else sigs
        print(f"\n== {name}: {len(x)} signal(s)")
        if len(x):
            print(x.drop(columns=["variant"]).round(1).to_string(index=False))
        w = waits[waits.variant == name] if len(waits) else waits
        if len(w):
            print(f"-- {name} waiting (pullback holding, no green turn yet): {len(w)}")
            print(w.drop(columns=["variant"]).round(1).to_string(index=False))
    out = ROOT / "reports" / "gfs_today.csv"
    out.parent.mkdir(exist_ok=True)
    pd.concat([sigs.assign(kind="signal"), waits.assign(kind="waiting")]).to_csv(out, index=False)
    print(f"\nSaved {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
