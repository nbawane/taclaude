"""Test GFS (video rules, docs/strategies/gfs_spec.md) on every stock in yfinance_prices_daily.
Each stock is its own all-in account, exactly as the Strategy tester runs one stock.

Usage: .venv/bin/python scripts/gfs_all.py [--label "what this run tries"] [--set name=value ...] [--quick]
  --set changes a setting for this run only, e.g. --set min_rr=2 --set trail_bars=5 (names: see the GFS settings in
  config/strategies.yaml under gfs_video). --quick skips the sensitivity runs.
Output: reports/gfs_video/ (latest run: trades.csv, by_symbol.csv, sensitivity.csv, report.html), and every run is
also saved with a copy of the rules and its settings in docs/results/gfs_video_<date>_<time>/ (see run_record.py).
(The parked spec's results from earlier runs stay in reports/gfs/.)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from niftyta.backtest.portfolio import PortfolioConfig  # noqa: E402
from niftyta.data.store import DEFAULT_DB  # noqa: E402
from niftyta.pipeline import tester  # noqa: E402
from niftyta.reporting.run_record import md_table, save_run  # noqa: E402
from niftyta.strategies.base import config  # noqa: E402
from niftyta.strategies import all_strategies  # noqa: E402

OUT = ROOT / "reports" / "gfs_video"
MIN_BARS = 250
CASH = 100_000.0
SPEC = ROOT / "docs" / "strategies" / "gfs_spec.md"
PERIODS = (("build", None, "2020-12-31"), ("test", "2021-01-01", None))   # niftyta.backtest.periods
SENSITIVITY = [{"min_rr": rr, "trail_bars": tb} for rr in (2.0, 2.5, 3.0, 4.0) for tb in (3, 5)]


def stats(t: pd.DataFrame) -> dict:
    if t.empty:
        return {"trades": 0}
    win, loss = t.loc[t.pnl > 0, "pnl"].sum(), -t.loc[t.pnl < 0, "pnl"].sum()
    return {"trades": len(t), "win_rate": (t.pnl > 0).mean(), "avg_R": t.R.mean(), "median_R": t.R.median(),
            "total_R": t.R.sum(), "avg_return": t["return"].mean(),
            "profit_factor": win / loss if loss else np.nan, "avg_days": t.days.mean()}


def run(prices: dict, strategy, params: dict, keep: bool = False):
    cfg = PortfolioConfig(max_positions=1, max_position_pct=1.0, initial_cash=CASH)
    trades, rows = [], []
    for symbol, raw in prices.items():
        f = tester.prepare(strategy, raw, params)
        ready = tester.first_ready({symbol: f})
        if ready is None or len(f.loc[ready:]) < MIN_BARS:
            continue
        res, m = tester.run({symbol: f}, cfg, ready, f.index[-1], strategy, params)
        if keep:
            rows.append({"symbol": symbol, "from": ready.date(), "to": f.index[-1].date(),
                         "signals_passed_1to3": int(f.loc[ready:, "entry"].sum()), "trades": m["trades"],
                         "total_return": m["total_return"], "cagr": m["cagr"], "max_drawdown": m["max_drawdown"],
                         "win_rate": m["win_rate"], "still_open": bool(res.open_positions)})
        if len(res.trades):
            trades.append(res.trades)
    t = pd.concat(trades, ignore_index=True) if trades else pd.DataFrame()
    if len(t):
        t["days"] = (pd.to_datetime(t.exit_date) - pd.to_datetime(t.entry_date)).dt.days
    return t, pd.DataFrame(rows)


def by_period(trades: pd.DataFrame) -> pd.DataFrame:
    entry = pd.to_datetime(trades.entry_date)
    rows = {}
    for name, a, b in PERIODS:
        t = trades[(entry >= pd.Timestamp(a or "1900-01-01")) & (entry <= pd.Timestamp(b or "2100-01-01"))]
        rows[name] = stats(t)
    return pd.DataFrame(rows).T


def options() -> argparse.Namespace:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="", help="what this run tries")
    ap.add_argument("--set", action="append", default=[], metavar="NAME=VALUE", help="change a setting")
    ap.add_argument("--quick", action="store_true", help="skip the sensitivity runs")
    return ap.parse_args()


def main() -> None:
    args = options()
    OUT.mkdir(parents=True, exist_ok=True)
    gfs = all_strategies()["gfs"]
    defaults = {p.name: p.default for p in gfs.params}
    defaults.update(entries="value", exit_kind="video", support=40)   # the lesson video's own rules
    for item in args.set:
        key, value = item.split("=", 1)
        if key not in defaults:
            raise SystemExit(f"unknown setting {key}; choose from {sorted(defaults)}")
        defaults[key] = type(defaults[key])(float(value)) if isinstance(defaults[key], (int, float)) else value
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as conn:
        px_all = conn.execute("SELECT * FROM yfinance_prices_daily ORDER BY symbol, date").df()
    px_all["date"] = pd.to_datetime(px_all["date"])
    prices = {s: g.set_index("date").dropna(subset=["open", "high", "low", "close", "adj_close"])
              for s, g in px_all.groupby("symbol")}
    sectors = pd.read_csv(ROOT / "data" / "reference" / "ind_nifty500list.csv").set_index("Symbol")["Industry"]

    trades, by_symbol = run(prices, gfs, defaults, keep=True)
    trades["sector"] = trades.symbol.map(sectors).fillna("Unknown")
    trades["year"] = pd.to_datetime(trades.entry_date).dt.year
    trades["exit_type"] = trades.reason.str.replace("gap ", "", regex=False)
    trades.to_csv(OUT / "trades.csv", index=False)
    by_symbol.to_csv(OUT / "by_symbol.csv", index=False)

    overall = pd.DataFrame([stats(trades)])
    by_year = trades.groupby("year").apply(lambda g: pd.Series(stats(g)), include_groups=False)
    by_sector = trades.groupby("sector").apply(lambda g: pd.Series(stats(g)), include_groups=False) \
        .sort_values("trades", ascending=False)
    by_exit = trades.groupby("exit_type").apply(lambda g: pd.Series(stats(g)), include_groups=False)

    periods = by_period(trades)
    sens = []
    for change in ([] if args.quick else SENSITIVITY):
        t, _ = run(prices, gfs, {**defaults, **change})
        sens.append({**change, **stats(t)})
    sens = pd.DataFrame(sens, columns=["min_rr", "trail_bars", *stats(trades)])
    sens.to_csv(OUT / "sensitivity.csv", index=False)

    # ---------- interactive report ----------
    t = trades.sort_values("exit_date")
    curve = go.Figure(go.Scatter(x=pd.to_datetime(t.exit_date), y=t.R.cumsum(), mode="lines",
                                 hovertemplate="%{x|%d %b %Y}<br>Cumulative R %{y:.1f}<extra></extra>"))
    curve.update_layout(title="Cumulative R: every trade with the same 1R risk, in exit order",
                        yaxis_title="R", height=420)
    hist = px.histogram(trades, x="R", nbins=60, title="Result of each trade in R (1R = the planned risk)")
    hist.update_layout(height=380, yaxis_title="Trades")
    years = px.bar(by_year.reset_index(), x="year", y="total_R", title="Total R by entry year",
                   hover_data=["trades", "win_rate", "avg_R"])
    years.update_layout(height=360)
    fmt = {"win_rate": "{:.0%}", "avg_return": "{:+.2%}", "avg_R": "{:+.2f}", "median_R": "{:+.2f}",
           "total_R": "{:+.1f}", "profit_factor": "{:.2f}", "avg_days": "{:.0f}", "trades": "{:.0f}"}

    def table(df: pd.DataFrame) -> str:
        return df.style.format({k: v for k, v in fmt.items() if k in df}, na_rep="-").to_html()

    top = by_symbol[by_symbol.trades > 0].sort_values("total_return")
    html = f"""<!doctype html><html><head><meta charset="utf-8"><title>GFS on all stocks</title>
<style>body{{font:14px -apple-system,system-ui,sans-serif;max-width:1100px;margin:24px auto;padding:0 16px}}
table{{border-collapse:collapse;margin:8px 0 24px}}td,th{{border:1px solid #ddd;padding:4px 8px;text-align:right}}
th{{background:#f4f6fa}}</style></head><body>
<h1>GFS (video rules) on all stocks{(": " + args.label) if args.label else ""}</h1>
<p>{len(by_symbol)} stocks with enough history, each on its own all-in account, from
{min(by_symbol['from'])} to {max(by_symbol['to'])}. Costs and slippage included. Settings: {", ".join(f"{k}={v}" for k, v in defaults.items())}. Rules:
docs/strategies/gfs_spec.md. Today's Nifty 500 list (survivorship bias); Yahoo prices.</p>
<h2>Overall</h2>{table(overall)}
{curve.to_html(full_html=False, include_plotlyjs="cdn")}
{hist.to_html(full_html=False, include_plotlyjs=False)}
<h2>By period (build 2011-20: tune here; test 2021-26: run once, rules frozen)</h2>{table(periods)}
<h2>By exit type</h2>{table(by_exit)}
<h2>By entry year</h2>{years.to_html(full_html=False, include_plotlyjs=False)}{table(by_year)}
<h2>By sector</h2>{table(by_sector)}
<h2>Sensitivity (same stocks, other settings)</h2>
<p>Shown to check the result is not a lucky setting. Choosing the best row here and calling it the strategy would
overfit.</p>{table(sens)}
<h2>Best and worst stocks (total return, all-in)</h2>
{top.tail(15).iloc[::-1].to_html(index=False)}{top.head(15).to_html(index=False)}
</body></html>"""
    (OUT / "report.html").write_text(html)

    pd.set_option("display.width", 200)
    print(f"{len(by_symbol)} stocks tested, {(by_symbol.trades > 0).sum()} with trades")
    print("\nOverall\n", overall.round(3).to_string(index=False))
    print("\nBy exit type\n", by_exit.round(2).to_string())
    print("\nBy entry year\n", by_year.round(2).to_string())
    print("\nBy sector\n", by_sector.round(2).to_string())
    print("\nSensitivity\n", sens.round(3).to_string(index=False))
    print("\nStocks: share with profit", round((by_symbol.loc[by_symbol.trades > 0, "total_return"] > 0).mean(), 3),
          "median total return", round(by_symbol.loc[by_symbol.trades > 0, "total_return"].median(), 4))
    o, ok = overall.iloc[0], by_symbol[by_symbol.trades > 0]
    exits = md_table(by_exit[["trades", "avg_R"]].round(2))
    se = 2 * trades.R.std() / len(trades) ** 0.5
    summary = f"""## Data and method

{len(by_symbol)} stocks from `yfinance_prices_daily` (Yahoo, adjusted), {min(by_symbol['from'])} to
{max(by_symbol['to'])}, today's Nifty 500 list. Each stock on its own all-in account of INR {CASH:,.0f}, one trade at a
time, costs and slippage included. {len(ok)} stocks had trades.

## Results

Settings: {", ".join(f"`{k}={v}`" for k, v in defaults.items())}

| | |
| --- | --- |
| Trades | {o.trades:.0f} |
| Winners | {o.win_rate:.1%} |
| Average | {o.avg_R:+.2f}R per trade (likely range {o.avg_R - se:+.2f}R to {o.avg_R + se:+.2f}R) |
| Median | {o.median_R:+.2f}R |
| Profit factor | {o.profit_factor:.2f} |
| Average holding | {o.avg_days:.0f} days |
| Stocks with a profit | {(ok.total_return > 0).mean():.0%} of those that traded; median stock {ok.total_return.median():+.1%} |
| Without the best 5 trades | {trades.R.sort_values().iloc[:-5].sum():+.1f}R in total |

### By period (build 2011-20: tune here; test 2021-26: run once, rules frozen)

{md_table(periods[["trades", "win_rate", "avg_R", "profit_factor"]].round(2))}

### By exit

{exits}

### By entry year (total R)

{md_table(by_year['total_R'].round(1).to_frame().T, index=False)}

### Sensitivity

{md_table(sens[['min_rr', 'trail_bars', 'trades', 'win_rate', 'avg_R', 'profit_factor']].round(3), index=False)
 if len(sens) else "Skipped (--quick)."}

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
"""
    rules_used = config()["gfs_video"]
    folder = save_run("gfs_video", {f: OUT / f for f in ("report.html", "trades.csv", "by_symbol.csv",
                                                         "sensitivity.csv")},
                      [SPEC], {"strategy": "gfs (video rules)", "parameters": {**rules_used, **defaults},
                               "sensitivity_runs": SENSITIVITY,
                               "data": {"table": "yfinance_prices_daily", "stocks_tested": len(by_symbol),
                                        "from": str(min(by_symbol["from"])), "to": str(max(by_symbol["to"])),
                                        "min_bars": MIN_BARS, "cash_per_stock": CASH,
                                        "account": "each stock on its own, all-in, one trade at a time"}},
                      summary, headline={
                          "stocks": len(by_symbol), "trades": int(o.trades), "win_rate": o.win_rate,
                          "avg_R": o.avg_R, "avg_R_low": o.avg_R - se, "avg_R_high": o.avg_R + se,
                          "profit_factor": o.profit_factor, "total_R": o.total_R,
                          "R_without_best_5": trades.R.sort_values().iloc[:-5].sum(),
                          **{f"{p}_trades": int(periods.loc[p, "trades"]) for p in periods.index},
                          **{f"{p}_avg_R": periods.loc[p].get("avg_R") for p in periods.index}},
                      label=args.label or "default settings")
    print("\nWritten to", OUT, "and saved with its rules in", folder.relative_to(ROOT))


if __name__ == "__main__":
    main()
