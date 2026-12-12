"""How has the market behaved around GFS? No trade rules: every daily RSI pullback from 60 on every stock (and Nifty
futures), split by monthly/weekly RSI and by how deep the pullback went. See src/niftyta/backtest/gfs_behaviour.py.

Usage: .venv/bin/python scripts/gfs_behaviour.py [--label "note"]
Output: reports/gfs_behaviour/ (episodes.csv, tables, report.html), saved as a run in docs/results/.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import duckdb
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from niftyta.backtest import gfs_behaviour as gb  # noqa: E402
from niftyta.data.store import DEFAULT_DB  # noqa: E402
from niftyta.pipeline.mtf_sma_run import adjusted  # noqa: E402
from niftyta.reporting.run_record import md_table, save_run  # noqa: E402

OUT = ROOT / "reports" / "gfs_behaviour"
GOOD, MID, BAD = "#089981", "#2962ff", "#9598a1"
CTX_COLOR = dict(zip(gb.CONTEXTS, (GOOD, MID, BAD)))


def pct(df: pd.DataFrame, skip=("pullbacks", "reached_45", "median_days_to_60")) -> pd.DataFrame:
    out = df.copy()
    out.index = out.index.map(lambda v: int(v) if isinstance(v, float) else v)   # years
    for c in out.columns:
        if c not in skip:
            out[c] = pd.to_numeric(out[c])
            out[c] = (out[c] * 100).round(1).astype(str) + "%"
    return out.replace("nan%", "-")


def figure(stocks: pd.DataFrame) -> go.Figure:
    depth = gb.summary(stocks, ["context", "depth"]).reset_index()
    zone = gb.zone_summary(stocks, ["context"]).reset_index()
    fig = make_subplots(rows=2, cols=2, vertical_spacing=0.16, horizontal_spacing=0.08, subplot_titles=(
        "How deep the pullback went (share of pullbacks)", "Back to 60 within 120 days, by depth",
        "From RSI 45: held 40 / back to 60 / up after 20 days", "From RSI 45: median price move"))
    for ctx in gb.CONTEXTS:
        x = depth[depth.context == ctx]
        kw = dict(name=ctx, marker_color=CTX_COLOR[ctx], legendgroup=ctx)
        fig.add_bar(x=x.depth, y=x.share * 100, row=1, col=1, hovertemplate="%{x}<br>%{y:.1f}%", **kw)
        fig.add_bar(x=x.depth, y=x.back_to_60 * 100, row=1, col=2, showlegend=False,
                    hovertemplate="%{x}<br>%{y:.1f}% back to 60", **kw)
        z = zone[zone.context == ctx]
        if len(z):
            z = z.iloc[0]
            fig.add_bar(x=["held 40", "back to 60", "held 40 and back to 60", "higher after 20 days"],
                        y=[z.held_40 * 100, z.back_to_60 * 100, z.held_40_and_back_to_60 * 100, z.up_after_20d * 100],
                        row=2, col=1, showlegend=False, hovertemplate="%{x}<br>%{y:.1f}%", **kw)
            fig.add_bar(x=["10 days", "20 days", "40 days", "best in 40 days", "worst in 40 days"],
                        y=[z.median_ret_10d * 100, z.median_ret_20d * 100, z.median_ret_40d * 100,
                           z.median_max_gain_40d * 100, z.median_max_drop_40d * 100],
                        row=2, col=2, showlegend=False, hovertemplate="%{x}<br>%{y:+.2f}%", **kw)
    fig.update_yaxes(ticksuffix="%")
    fig.update_layout(barmode="group", height=860, template="plotly_white", legend=dict(orientation="h", y=1.08),
                      title="GFS behaviour on Nifty 500 stocks: daily RSI pullbacks from 60")
    return fig


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as conn:
        px_all = conn.execute("SELECT * FROM yfinance_prices_daily ORDER BY symbol, date").df()
        nifty = conn.execute("SELECT date, open, high, low, close, volume FROM nse_futures_daily "
                             "WHERE symbol = 'NSE:NIFTY1!' ORDER BY date").df()
    px_all["date"] = pd.to_datetime(px_all["date"])
    parts = []
    for symbol, g in px_all.groupby("symbol"):
        raw = g.set_index("date").dropna(subset=["open", "high", "low", "close", "adj_close"])
        if len(raw) >= 300:
            parts.append(gb.episodes(adjusted(raw), symbol))
    stocks = pd.concat(parts, ignore_index=True)
    nf = gb.episodes(nifty.assign(date=pd.to_datetime(nifty["date"])).set_index("date"), "NSE:NIFTY1!")
    stocks.to_csv(OUT / "episodes_stocks.csv", index=False)
    nf.to_csv(OUT / "episodes_nifty1.csv", index=False)

    tables = {
        "by_context": gb.summary(stocks, ["context"]),
        "by_context_depth": gb.summary(stocks, ["context", "depth"]),
        "zone_by_context": gb.zone_summary(stocks, ["context"]),
        "zone_by_year_gfs": gb.zone_summary(stocks[stocks.context == gb.CONTEXTS[0]].assign(
            year=lambda x: pd.to_datetime(x.zone_date).dt.year), ["year"]),
        "nifty1_by_context": gb.summary(nf, ["context"]),
        "nifty1_zone_by_context": gb.zone_summary(nf, ["context"]),
    }
    for name, t in tables.items():
        t.to_csv(OUT / f"{name}.csv")
    figure(stocks).write_html(OUT / "report.html", include_plotlyjs="cdn")

    z = tables["zone_by_context"]
    gfs = z.loc[gb.CONTEXTS[0]]
    span = f"{stocks.start.min():%Y-%m-%d} to {stocks.start.max():%Y-%m-%d}"
    summary = f"""# GFS behaviour study (no trade rules)

{label_line(args.label)}Every daily RSI(14) pullback from 60 on {stocks.symbol.nunique()} stocks (Yahoo, adjusted,
`yfinance_prices_daily`, today's Nifty 500 list) and NSE:NIFTY1!, {span}. A pullback starts when daily RSI closes
below 60 and ends when it closes at or above 60 again (or after {gb.MAX_DAYS} days). Context = monthly and weekly RSI
of the last completed candles at the start. No entry, stop, target or reward-to-risk.

## Pullbacks by context (stocks)

{md_table(pct(tables['by_context']))}

## By context and depth (stocks)

{md_table(pct(tables['by_context_depth']))}

## From the day RSI reaches 45 or lower (causal, stocks)

{md_table(pct(tables['zone_by_context']))}

## Same, monthly and weekly above 60, by year (stocks)

{md_table(pct(tables['zone_by_year_gfs']))}

## NSE:NIFTY1!

{md_table(pct(tables['nifty1_by_context']))}

{md_table(pct(tables['nifty1_zone_by_context']))}

Notes: "(hindsight)" measures such as the drop to the low use the pullback's lowest point. Survivorship bias: today's
Nifty 500 list. Overlapping pullbacks of different stocks in the same weeks are not independent.
"""
    save_run("gfs_behaviour", {"report.html": OUT / "report.html", "episodes_stocks.csv": OUT / "episodes_stocks.csv",
                               "episodes_nifty1.csv": OUT / "episodes_nifty1.csv",
                               **{f"{k}.csv": OUT / f"{k}.csv" for k in tables}},
             [ROOT / "src" / "niftyta" / "backtest" / "gfs_behaviour.py", ROOT / "docs" / "strategies" / "gfs_spec.md"],
             {"rsi_period": 14, "htf": gb.HTF, "zone": gb.ZONE, "support": gb.SUPPORT, "max_days": gb.MAX_DAYS,
              "data": "yfinance_prices_daily (adjusted) + NSE:NIFTY1!"},
             summary, headline={"pullbacks": len(stocks), "gfs_reached_45": int(gfs.reached_45),
                                "gfs_held_40": round(gfs.held_40, 3), "gfs_back_to_60": round(gfs.back_to_60, 3),
                                "gfs_up_after_20d": round(gfs.up_after_20d, 3),
                                "gfs_median_ret_20d": round(gfs.median_ret_20d, 4)},
             label=args.label)
    print(summary)


def label_line(label: str) -> str:
    return f"Run note: {label}\n\n" if label else ""


if __name__ == "__main__":
    main()
