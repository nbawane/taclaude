"""Compare exits for GFS entries: value buy (daily RSI pullback to 40) and advanced (daily RSI holds 57-63), with no
reward-to-risk filter. Every signal is traded on its own with each exit, on all stocks, Nifty 50, Nifty Bank and
NSE:NIFTY1!. Rules: src/niftyta/backtest/gfs_advanced.py.

Usage: .venv/bin/python scripts/gfs_exits.py [--label "note"]
Output: reports/gfs_exits/ and a saved run in docs/results/.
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

from niftyta.backtest import gfs_advanced as ga  # noqa: E402
from niftyta.data.store import DEFAULT_DB  # noqa: E402
from niftyta.pipeline.mtf_sma_run import adjusted  # noqa: E402
from niftyta.reporting.run_record import md_table, save_run  # noqa: E402

OUT = ROOT / "reports" / "gfs_exits"
PERIODS = (("build", None, "2022-12-31"), ("confirm", "2023-01-01", "2024-12-31"), ("final", "2025-01-01", None))
COLORS = {"value_40": "#2962ff", "advanced_60": "#089981"}


def load() -> tuple[dict, dict]:
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as c:
        px = c.execute("SELECT * FROM yfinance_prices_daily ORDER BY symbol, date").df()
        idx = c.execute("SELECT index_name AS symbol, date, open, high, low, close, volume FROM index_daily "
                        "WHERE index_name IN ('Nifty 50', 'Nifty Bank') ORDER BY date").df()
        fut = c.execute("SELECT symbol, date, open, high, low, close, volume FROM nse_futures_daily "
                        "WHERE symbol = 'NSE:NIFTY1!' ORDER BY date").df()
    px["date"] = pd.to_datetime(px["date"])
    stocks = {s: adjusted(g.set_index("date").dropna(subset=["open", "high", "low", "close", "adj_close"]))
              for s, g in px.groupby("symbol") if len(g) >= 300}
    other = {s: g.assign(date=pd.to_datetime(g["date"])).set_index("date").drop(columns="symbol")
             for s, g in pd.concat([idx, fut]).groupby("symbol")}
    return stocks, other


def pct(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy().round({"avg_R": 2, "median_R": 2, "profit_factor": 2, "avg_days": 1, "best_R": 1})
    for c in ("win_rate", "avg_return", "median_return"):
        if c in out:
            out[c] = (out[c] * 100).round(2).astype(str) + "%"
    return out


def figure(t: pd.DataFrame) -> go.Figure:
    s = ga.summary(t, ["entry_type", "exit_kind"]).reset_index()
    fig = make_subplots(rows=1, cols=3, subplot_titles=("Average R per trade", "Winners (after costs)",
                                                        "Average days held"))
    for e, col in COLORS.items():
        x = s[s.entry_type == e]
        kw = dict(name="advanced (60)" if e == "advanced_60" else "value (40)", marker_color=col, legendgroup=e)
        fig.add_bar(x=x.exit_kind, y=x.avg_R, row=1, col=1, hovertemplate="%{x}<br>%{y:+.2f}R", **kw)
        fig.add_bar(x=x.exit_kind, y=x.win_rate * 100, row=1, col=2, showlegend=False,
                    hovertemplate="%{x}<br>%{y:.1f}%", **kw)
        fig.add_bar(x=x.exit_kind, y=x.avg_days, row=1, col=3, showlegend=False,
                    hovertemplate="%{x}<br>%{y:.1f} days", **kw)
    fig.update_yaxes(ticksuffix="%", row=1, col=2)
    fig.update_layout(barmode="group", height=520, template="plotly_white", legend=dict(orientation="h", y=1.15),
                      title="GFS exits compared: value (40) and advanced (60) entries, Nifty 500 stocks")
    return fig


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    stocks, other = load()
    t = pd.concat([ga.trades(d, s) for s, d in stocks.items()], ignore_index=True)
    o = pd.concat([ga.trades(d, s) for s, d in other.items()], ignore_index=True)
    t.to_csv(OUT / "trades_stocks.csv", index=False)
    o.to_csv(OUT / "trades_indices.csv", index=False)
    closed = t[t.status == "closed"]
    when = pd.to_datetime(closed.entry_date)
    closed = closed.assign(period=pd.cut(when, [pd.Timestamp("1900-01-01"), pd.Timestamp("2022-12-31"),
                                                pd.Timestamp("2024-12-31"), pd.Timestamp("2100-01-01")],
                                         labels=["build", "confirm", "final"]))
    signals = t.drop_duplicates(["symbol", "entry_type", "signal_date"])
    tables = {
        "stocks_by_exit": ga.summary(t, ["entry_type", "exit_kind"]),
        "stocks_by_exit_period": ga.summary(closed, ["entry_type", "exit_kind", "period"]),
        "indices_by_exit": ga.summary(o, ["symbol", "entry_type", "exit_kind"]),
        "signals": signals.assign(filled=signals.exit_kind != "").groupby("entry_type")
                          .agg(signals=("signal_date", "size"), filled=("filled", "mean")),
    }
    for k, v in tables.items():
        v.to_csv(OUT / f"{k}.csv")
    figure(t).write_html(OUT / "report.html", include_plotlyjs="cdn")
    best = tables["stocks_by_exit"]["avg_R"]
    summary = f"""# GFS exits compared (value 40 and advanced 60 entries, no reward-to-risk filter)

{('Run note: ' + args.label + chr(10) + chr(10)) if args.label else ''}Entries: **value** = daily RSI pullback to about 40
that holds (basic GFS); **advanced** = daily RSI was at or above 63, dips to a low between 57 and 63 without closing
below 57. Both need monthly and weekly RSI above 60 (last completed candles) and a green candle with RSI turning up;
buy stop above it (2 days), first stop below it. Every signal traded on its own with each exit; costs and slippage
included in returns (R is before costs). {t.symbol.nunique()} stocks (Yahoo, adjusted) plus Nifty 50, Nifty Bank and
NSE:NIFTY1!.

Exits: {'; '.join(f'`{k}` = {v}' for k, v in ga.EXITS.items())}. The first stop is always active.

## Signals

{md_table(tables['signals'].round(3))}

## Stocks, by entry and exit

{md_table(pct(tables['stocks_by_exit']))}

## Stocks, by period (build up to 2022, confirm 2023-24, final 2025 on)

{md_table(pct(tables['stocks_by_exit_period']))}

## Indices and NIFTY1!

{md_table(pct(tables['indices_by_exit']))}

Notes: signals overlap in time across stocks and within a stock (each is traded on its own), so the numbers describe
the setups and exits, not an account. Survivorship bias: today's Nifty 500 list.
"""
    headline = {f"{e}_{x}_avg_R": round(v, 3) for (e, x), v in best.items()}
    save_run("gfs_exits", {"report.html": OUT / "report.html", "trades_stocks.csv": OUT / "trades_stocks.csv",
                           "trades_indices.csv": OUT / "trades_indices.csv",
                           **{f"{k}.csv": OUT / f"{k}.csv" for k in tables}},
             [ROOT / "src" / "niftyta" / "backtest" / "gfs_advanced.py", ROOT / "docs" / "strategies" / "gfs_spec.md",
              ROOT / "docs" / "research" / "gfs_related_videos.md"],
             {**ga.ADV, "exits": ga.EXITS, "data": "yfinance_prices_daily (adjusted), index_daily, nse_futures_daily"},
             summary, headline=headline, label=args.label)
    print(summary)


if __name__ == "__main__":
    main()
