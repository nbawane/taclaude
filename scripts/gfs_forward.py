"""Does price actually go up after the GFS conditions are met, and how far? No trades: from the close of each signal
day, the close-to-close change after 5, 10, 20 and 60 days, and the highest high / lowest low within 20 and 60 days.

Signals (monthly and weekly RSI above 60 for all; definitions in scripts/gfs_malkan_check.py): GFS 40, GFS 60,
re-cross of 60 after a pause, straight cross of 60, weekly or monthly turning on. Reference rows: every day with
monthly and weekly above 60 ("GFS context, any day") and every day ("any day").

Usage: .venv/bin/python scripts/gfs_forward.py [--label "note"]
Output: reports/gfs_forward/ (signals.csv, summary.csv, report.html), saved as a run in docs/results/.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from gfs_exits import load  # noqa: E402
from gfs_malkan_check import signals  # noqa: E402
from niftyta.reporting.run_record import md_table, save_run  # noqa: E402

OUT = ROOT / "reports" / "gfs_forward"
HORIZONS = (5, 10, 20, 60)
PATH_DAYS = 60
ORDER = ["GFS 40 (value)", "GFS 60 (advanced)", "breakout: re-cross after pause", "breakout: straight cross",
         "breakout: htf turned on", "GFS context, any day", "any day"]
COLORS = dict(zip(ORDER, ("#089981", "#2962ff", "#7e57c2", "#f57c00", "#c2185b", "#9598a1", "#d1d4dc")))


def forward(d: pd.DataFrame, sym: str, group: str) -> tuple[pd.DataFrame, dict]:
    """One row per (signal type, day): forward changes from that day's close; plus the median path per type."""
    sig, s = signals(d)
    h, l, c = (d[k].to_numpy(float) for k in ("high", "low", "close"))
    n = len(d)
    ctx = (s.rsi_month > 60) & (s.rsi_week > 60)
    sig = {**sig, "GFS context, any day": ctx, "any day": ~np.isnan(s.rsi_month)}
    rows, paths = [], {}
    for name, arr in sig.items():
        idx = np.flatnonzero(arr)
        idx = idx[idx + max(HORIZONS) < n]                     # only signals with the full 60 days after them
        if not len(idx):
            continue
        r = {"group": group, "symbol": sym, "type": name, "date": d.index[idx], "close": c[idx]}
        for k in HORIZONS:
            r[f"chg_{k}d"] = c[idx + k] / c[idx] - 1
        for k in (20, 60):
            r[f"max_up_{k}d"] = np.array([h[i + 1:i + 1 + k].max() for i in idx]) / c[idx] - 1
            r[f"max_down_{k}d"] = np.array([l[i + 1:i + 1 + k].min() for i in idx]) / c[idx] - 1
        rows.append(pd.DataFrame(r))
        paths[name] = np.stack([c[i:i + PATH_DAYS + 1] / c[i] - 1 for i in idx])
    return (pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()), paths


def summarise(t: pd.DataFrame) -> pd.DataFrame:
    g = t.groupby(["group", "type"], sort=False)
    out = {"signals": g.size()}
    for k in HORIZONS:
        out[f"up after {k}d"] = g[f"chg_{k}d"].apply(lambda x: (x > 0).mean())
        out[f"median {k}d"] = g[f"chg_{k}d"].median()
    for k in (20, 60):
        out[f"median max up {k}d"] = g[f"max_up_{k}d"].median()
        out[f"median max down {k}d"] = g[f"max_down_{k}d"].median()
    s = pd.DataFrame(out).reset_index()
    s["type"] = pd.Categorical(s["type"], ORDER, ordered=True)
    return s.sort_values(["group", "type"])


def pct(s: pd.DataFrame) -> pd.DataFrame:
    o = s.copy()
    for col in o.columns[3:]:
        o[col] = (o[col] * 100).round(1).astype(str) + "%"
    return o


def figure(paths: dict) -> go.Figure:
    groups = list(paths)
    fig = make_subplots(rows=len(groups), cols=1, subplot_titles=[f"{g}: median change from the signal close"
                                                                  for g in groups], vertical_spacing=0.08)
    for row, g in enumerate(groups, 1):
        for name in ORDER:
            if name not in paths[g]:
                continue
            p = np.concatenate(paths[g][name])
            med = np.median(p, axis=0) * 100
            fig.add_trace(go.Scatter(x=list(range(PATH_DAYS + 1)), y=med, name=f"{name} ({len(p)})",
                                     legendgroup=name, showlegend=row == 1 or g != groups[0],
                                     line=dict(color=COLORS[name], width=2 if "any day" not in name else 1.5,
                                               dash="dot" if "any day" in name else "solid"),
                                     hovertemplate=f"{name}<br>day %{{x}}: %{{y:.2f}}%<extra>{g}</extra>"),
                          row=row, col=1)
        fig.update_yaxes(title_text="%", row=row, col=1, zeroline=True)
        fig.update_xaxes(title_text="trading days after the signal", row=row, col=1)
    fig.update_layout(height=380 * len(groups), template="plotly_white", hovermode="x unified",
                      title="After the GFS conditions are met: how far does price go?")
    return fig


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    stocks, other = load()
    parts, paths = [], {}
    for sym, d in other.items():
        t, p = forward(d.dropna(subset=["open", "high", "low", "close"]), sym, sym)
        parts.append(t)
        paths[sym] = {k: [v] for k, v in p.items()}
    paths["Stocks"] = {}
    for sym, d in stocks.items():
        t, p = forward(d, sym, "Stocks")
        parts.append(t)
        for k, v in p.items():
            paths["Stocks"].setdefault(k, []).append(v)
    t = pd.concat(parts, ignore_index=True)
    t[t.type != "any day"].to_csv(OUT / "signals.csv.gz", index=False, compression="gzip")
    s = summarise(t)
    s.to_csv(OUT / "summary.csv", index=False)
    fig = figure({g: paths[g] for g in ("Nifty Bank", "NSE:NIFTY1!", "Nifty 50", "Stocks") if g in paths})
    fig.write_html(OUT / "report.html", include_plotlyjs="cdn")
    cols = ["group", "type", "signals"] + [c for c in s.columns if c.startswith(("up after", "median"))]
    summary = f"""# After the GFS conditions are met: how far does price go?

{('Run note: ' + args.label + chr(10) + chr(10)) if args.label else ''}No trades. From the close of each signal day:
close-to-close change after {', '.join(map(str, HORIZONS))} trading days (share of signals that were up, and the
median), and the median highest high and lowest low within 20 and 60 days. Signals need 60 days of data after them.
Monthly and weekly RSI above 60 for every signal type; definitions in `scripts/gfs_malkan_check.py`. Reference rows:
every day with monthly and weekly above 60, and every day. Stocks: {len(stocks)} (today's list, adjusted prices).

{md_table(pct(s[cols]), index=False)}

Interactive chart: `report.html` (median path for 60 days after the signal).
"""
    headline ={f"{g}|{ty}|up after 20d": round(v, 3) for g, ty, v in zip(s.group, s.type, s["up after 20d"])}
    save_run("gfs_forward", {"summary.csv": OUT / "summary.csv", "report.html": OUT / "report.html",
                             "signals.csv.gz": OUT / "signals.csv.gz"},
             [ROOT / "scripts" / "gfs_malkan_check.py", ROOT / "docs" / "strategies" / "gfs_spec.md"],
             {"horizons": HORIZONS, "path_days": PATH_DAYS, "data": "index_daily, nse_futures_daily, "
              "yfinance_prices_daily (adjusted)"}, summary, headline=headline, label=args.label)
    print(summary)


if __name__ == "__main__":
    main()
