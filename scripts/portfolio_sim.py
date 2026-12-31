"""Money result of a set of trades in ONE shared account (several stocks at once).

Reads a trades.csv written by scripts/trend_study.py (symbol, entry, exit, stop, entry_date, exit_date, return,
risk_pct), keeps one entry/exit/stop combination, and replays the trades in date order: each new trade is sized to
risk --risk of current equity (position = risk / stop distance, capped at --cap of equity); skipped if the cash is
not there. Drawdown is on closed trades.
Same-day signals are taken in --rank order (most probable first):
  symbol   alphabetical (old default)
  history  the stock's average R in its earlier GFS trades of the same combo, closed before this entry (walk-forward,
           no hindsight); stocks with no history yet score 0
  rs       the stock's 6-month return at the signal (rs126 column from trend_study.py)
Sizing (--sizing):
  risk     each trade risks --risk of equity (position = risk / stop distance, capped at --cap)
  equal    each trade gets --cap of equity, whatever the stop
  brake    like risk, but half the risk while equity is more than 10% below its peak (back to full at a new high)
  score    like risk x (0.5 if the stock has no or negative GFS history, 1 if positive, 1.5 if > +1R per trade)
--examples N shows N real trades of each combo (spread from tight to wide stops) sized two ways on --capital:
  spend 1% of the account (fixed amount) vs risk 1% of the account (amount = risk / stop distance, max --cap).
--grid runs a fixed table of sizing x rank choices for each combo (risk 0.5/1/2%, equal 10%, brake, score).
--stats prints, instead, per-trade consistency by % return per combo: trades, win %, average % a trade, median stop
  distance, profit factor, share of stocks and years positive, worst year, average % a trade build 2011-20 / test 2021-26.
--min-history X skips signals whose history score is below X (stocks with no history are kept).

Usage: .venv/bin/python scripts/portfolio_sim.py [--trades reports/trend_study/trades.csv]
       --combo gfs60_any,sma150_close,pct8 [--combo gfs40,sma20_close,candle ...] [--capital 1000000] [--risk 0.01]
       [--cap 0.25] [--rank symbol|history|rs] [--min-history -0.5] [--sizing risk|equal|brake|score] [--grid]
       [--stats]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


GRID = [("risk", 0.005, 0.15, "symbol"), ("risk", 0.01, 0.25, "symbol"), ("risk", 0.02, 0.25, "symbol"),
        ("risk", 0.01, 0.25, "history"), ("risk", 0.01, 0.25, "rs"), ("equal", 0.0, 0.10, "history"),
        ("brake", 0.01, 0.25, "history"), ("score", 0.01, 0.25, "history"), ("score", 0.01, 0.25, "rs")]


def history_score(t: pd.DataFrame) -> pd.Series:
    """Per trade: mean R of the same stock's trades that closed before this trade's entry (0 if none)."""
    out = pd.Series(0.0, index=t.index)
    for _, g in t.groupby("symbol"):
        for i, row in g.iterrows():
            past = g[g.exit_date < row.entry_date]
            out[i] = past.R.mean() if len(past) else 0.0
    return out


def simulate(t: pd.DataFrame, capital: float, risk: float, cap: float, rank: str = "symbol",
             min_history: float | None = None, sizing: str = "risk") -> dict:
    t = t.copy()
    need = rank == "history" or min_history is not None or sizing == "score"
    t["score"] = history_score(t) if need else 0.0
    if min_history is not None:
        t = t[(t.score >= min_history)]
    key = {"symbol": "symbol", "history": "score", "rs": "rs126"}[rank]
    t = t.sort_values(["entry_date", key], ascending=[True, rank == "symbol"]).reset_index(drop=True)
    cash, open_, taken, skipped, peak, dd = capital, [], 0, 0, capital, 0.0
    days = sorted(set(t.entry_date) | set(t.exit_date))
    i = 0
    for day in days:
        keep = []
        for p in open_:
            if p[0] <= day:
                cash += p[1] * (1 + p[2])
            else:
                keep.append(p)
        open_ = keep
        eq = cash + sum(p[1] for p in open_)
        peak, dd = max(peak, eq), min(dd, eq / peak - 1)
        while i < len(t) and t.entry_date[i] == day:
            r_ = risk
            if sizing == "brake" and eq < peak * 0.9:
                r_ = risk / 2
            elif sizing == "score":
                sc = t.score[i]
                r_ = risk * (1.5 if sc > 1 else 1.0 if sc > 0 else 0.5)
            amt = eq * cap if sizing == "equal" else min(eq * r_ / max(t.risk_pct[i], 1e-4), eq * cap)
            if cash >= amt:
                cash -= amt
                open_.append((t.exit_date[i], amt, t["return"][i]))
                taken += 1
            else:
                skipped += 1
            i += 1
    end = cash + sum(p[1] * (1 + p[2]) for p in open_)
    yrs = (t.exit_date.max() - t.entry_date.min()).days / 365.25
    return {"trades_taken": taken, "skipped": skipped, "end_capital": round(end),
            "cagr_pct": round(((end / capital) ** (1 / yrs) - 1) * 100, 1), "max_dd_pct": round(dd * 100, 1)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--trades", default=str(ROOT / "reports" / "trend_study" / "trades.csv"))
    ap.add_argument("--combo", action="append", required=True, help="entry,exit,stop")
    ap.add_argument("--capital", type=float, default=1_000_000)
    ap.add_argument("--risk", type=float, default=0.01)
    ap.add_argument("--cap", type=float, default=0.25)
    ap.add_argument("--rank", default="symbol", choices=["symbol", "history", "rs"])
    ap.add_argument("--min-history", type=float, default=None)
    ap.add_argument("--sizing", default="risk", choices=["risk", "equal", "brake", "score"])
    ap.add_argument("--examples", type=int, default=0, help="show N example trades sized both ways")
    ap.add_argument("--grid", action="store_true", help="compare the standard sizing x rank table")
    ap.add_argument("--by-stock", type=int, default=0, metavar="N",
                    help="instead: the N best stocks per combo by total R (trades, win %%, avg R, total R)")
    ap.add_argument("--stats", action="store_true", help="instead: per-trade consistency by %% return")
    a = ap.parse_args()
    t = pd.read_csv(a.trades, parse_dates=["entry_date", "exit_date"])
    if a.stats:
        rows = []
        for combo in a.combo:
            e, x, s = combo.split(",")
            g = t[(t.entry == e) & (t.exit == x) & (t.stop == s)]
            r, yr = g["return"], g.groupby(g.entry_date.dt.year)["return"].sum()
            h1, h2 = r[g.entry_date.dt.year.between(2011, 2020)], r[g.entry_date.dt.year >= 2021]   # build / test
            rows.append({"combo": e if len({c.split(",")[1] for c in a.combo}) == 1 else combo, "trades": len(g),
                         "win_%": round((r > 0).mean() * 100), "avg_%": round(r.mean() * 100, 1),
                         "risk_%": round(g.risk_pct.median() * 100, 1),
                         "PF": round(r[r > 0].sum() / -r[r < 0].sum(), 2),
                         "stocks+_%": round((g.groupby("symbol")["return"].sum() > 0).mean() * 100),
                         "years+_%": round((yr > 0).mean() * 100), "worst_yr_%": round(yr.min() * 100),
                         "build_11-20_%": round(h1.mean() * 100, 1), "test_21-26_%": round(h2.mean() * 100, 1)})
        print(pd.DataFrame(rows).to_string(index=False))
        return
    if a.by_stock:
        for combo in a.combo:
            e, x, s = combo.split(",")
            g = t[(t.entry == e) & (t.exit == x) & (t.stop == s)].copy()
            g["R"] = g["return"] / g.risk_pct
            top = g.groupby("symbol").agg(trades=("R", "size"), win_pct=("R", lambda r: round((r > 0).mean() * 100)),
                                          avg_R=("R", "mean"), total_R=("R", "sum"),
                                          total_pct=("return", lambda r: (r + 1).prod() * 100 - 100))
            print(f"\n{combo}: best {a.by_stock} of {len(top)} stocks")
            print(top.sort_values("total_R", ascending=False).head(a.by_stock).round(1).to_string())
        return
    if a.examples:
        for combo in a.combo:
            e, x, s = combo.split(",")
            g = t[(t.entry == e) & (t.exit == x) & (t.stop == s)].sort_values("risk_pct").reset_index(drop=True)
            pick = g.iloc[[round(i * (len(g) - 1) / (a.examples - 1)) for i in range(a.examples)]]
            spend = a.capital * 0.01
            rows = [{"symbol": r.symbol, "entry_date": r.entry_date.date(), "stop_dist_%": round(r.risk_pct * 100, 1),
                     "result_%": round(r.ret * 100, 1), "R": round(r.R, 1),
                     "fixed: spent": round(spend), "fixed: P&L": round(spend * r.ret),
                     "risk 1%: spent": round(min(a.capital * 0.01 / r.risk_pct, a.capital * a.cap)),
                     "risk 1%: P&L": round(min(a.capital * 0.01 / r.risk_pct, a.capital * a.cap) * r.ret)}
                    for r in pick.rename(columns={"return": "ret"}).itertuples()]
            print(f"\n{combo}: {a.examples} trades from tightest to widest stop, account {a.capital:,.0f}")
            print(pd.DataFrame(rows).to_string(index=False))
        return
    rows = []
    for combo in a.combo:
        e, x, s = combo.split(",")
        g = t[(t.entry == e) & (t.exit == x) & (t.stop == s)]
        runs = GRID if a.grid else [(a.sizing, a.risk, a.cap, a.rank)]
        for sizing, risk, cap, rank in runs:
            rows.append({"combo": f"{e},{x},{s}", "sizing": sizing, "risk": risk, "cap": cap, "rank": rank,
                         **simulate(g, a.capital, risk, cap, rank, a.min_history, sizing)})
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
