"""Test GFS rule changes side by side on the same data: the 38 floor for the value buy, the 40-cross value buy, the
Friday fix (a week or month counts from its own last close), the user's breakout entry, and profit-lock exits.
Every signal is traded on its own with each exit (no reward-to-risk filter), on all stocks, Nifty 50, Nifty Bank and
NSE:NIFTY1!. Rules: src/niftyta/backtest/gfs_advanced.py.

Usage: .venv/bin/python scripts/gfs_variants.py [--label "note"]
Output: reports/gfs_variants/ and a saved run in docs/results/.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from gfs_exits import load  # noqa: E402
from niftyta.backtest import gfs_advanced as ga  # noqa: E402
from niftyta.reporting.run_record import md_table, save_run  # noqa: E402

OUT = ROOT / "reports" / "gfs_variants"
VARIANTS = {
    "A_baseline": {"support": 40, "cross": False, "on_close": False},
    "B_floor_38": {"support": 38, "cross": False, "on_close": False},
    "C_cross_40": {"support": 40, "cross": True, "on_close": False},
    "D_friday": {"support": 40, "cross": False, "on_close": True},
    "E_all_three": {"support": 38, "cross": True, "on_close": True},
}
EXITS = tuple(ga.EXITS) + tuple(ga.LOCKS)
PERIODS = [pd.Timestamp("1900-01-01"), pd.Timestamp("2022-12-31"), pd.Timestamp("2024-12-31"),
           pd.Timestamp("2100-01-01")]


def stats(t: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    x = t[t.status == "closed"]
    g = x.groupby(by, observed=True)

    def pf(r):
        loss = -r[r < 0].sum()
        return r[r > 0].sum() / loss if loss else float("nan")
    return pd.DataFrame({"trades": g.size(), "win_rate": g["return"].apply(lambda r: (r > 0).mean()),
                         "avg_return": g["return"].mean(), "median_return": g["return"].median(),
                         "profit_factor": g["return"].apply(pf), "avg_days": g["days"].mean()})


def pct(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for c in out.columns:
        if c in ("win_rate", "avg_return", "median_return"):
            out[c] = (out[c] * 100).round(2).astype(str) + "%"
        elif c in ("profit_factor", "avg_days"):
            out[c] = out[c].round(2)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--label", default="")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    stocks, other = load()
    parts = []
    for name, v in VARIANTS.items():
        for group, data in (("stocks", stocks), ("indices", other)):
            for sym, d in data.items():
                t = ga.variant_trades(d, sym, v, EXITS)
                if len(t):
                    parts.append(t.assign(variant=name, group=group))
        print("done", name, flush=True)
    t = pd.concat(parts, ignore_index=True)
    closed = t[t.status == "closed"]
    t.loc[closed.index, "period"] = pd.cut(pd.to_datetime(closed.entry_date), PERIODS,
                                           labels=["build", "confirm", "final"]).astype(str)
    t.to_csv(OUT / "trades.csv.gz", index=False, compression="gzip")
    s = t[t.group == "stocks"]
    sig = s.drop_duplicates(["variant", "symbol", "entry_type", "signal_date"]) \
           .groupby(["entry_type", "variant"]).size().unstack()
    main_tab = stats(s, ["entry_type", "exit_kind", "variant"])
    final = stats(s[s.period == "final"], ["entry_type", "exit_kind", "variant"])
    idx = stats(t[t.group == "indices"], ["entry_type", "exit_kind", "variant"])
    tables = {"signals": sig, "stocks": main_tab, "stocks_final_2025_on": final, "indices": idx}
    for k, v in tables.items():
        v.to_csv(OUT / f"{k}.csv")

    def pivot(df, col):
        p = df[col].unstack("variant")
        return p.round(3) if col == "profit_factor" else (p * 100).round(2)
    sections = []
    for e in ("value_40", "advanced_60", "breakout"):
        sections.append(f"### {e}: average return per trade (%), stocks\n\n"
                        f"{md_table(pivot(main_tab.loc[e], 'avg_return'))}\n\n"
                        f"### {e}: profit factor, stocks\n\n{md_table(pivot(main_tab.loc[e], 'profit_factor'))}\n\n"
                        f"### {e}: profit factor from 2025 on, stocks\n\n"
                        f"{md_table(pivot(final.loc[e], 'profit_factor'))}\n")
    summary = f"""# GFS rule variants compared

{('Run note: ' + args.label + chr(10) + chr(10)) if args.label else ''}Variants: A = baseline (value buy holds 40);
B = value-buy floor 38; C = also the 40-cross value buy (dip under 40, not below 38, close back above 40 on a green
candle); D = Friday fix (a week or month counts from its own last close); E = B + C + D. Entries: value (40),
advanced (daily RSI holds 57-63), breakout (monthly, weekly and daily RSI all turn above 60 on a green candle). All
need monthly and weekly RSI above 60; buy stop above the signal candle (2 days), first stop below it. Exits:
{'; '.join(f'`{k}` = {v}' for k, v in {**ga.EXITS, **ga.LOCKS}.items())}. Each signal traded on its own, costs
included. {s.symbol.nunique()} stocks plus Nifty 50, Nifty Bank, NSE:NIFTY1!.

## Signals per variant (stocks)

{md_table(sig)}

{chr(10).join(sections)}
Full tables (win rate, median, days, indices): `stocks.csv`, `stocks_final_2025_on.csv`, `indices.csv`.
Notes: signals overlap in time; today's Nifty 500 list (survivorship bias).
"""
    best = main_tab["avg_return"]
    headline = {f"{e}|{x}|{v}": round(r, 4) for (e, x, v), r in best.items()
                if x in ("weekly_60", "rsi_55", "lock2R_rsi_55", "trail3_after_1R")}
    save_run("gfs_variants", {"trades.csv.gz": OUT / "trades.csv.gz", **{f"{k}.csv": OUT / f"{k}.csv" for k in tables}},
             [ROOT / "src" / "niftyta" / "backtest" / "gfs_advanced.py", ROOT / "docs" / "strategies" / "gfs_spec.md"],
             {"variants": VARIANTS, "exits": list(EXITS), "data": "yfinance_prices_daily (adjusted), index_daily, "
              "nse_futures_daily"}, summary, headline=headline, label=args.label)
    print(summary)


if __name__ == "__main__":
    main()
