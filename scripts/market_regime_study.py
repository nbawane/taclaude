"""Does a market-regime filter help? Tests three simple regimes against the stored VCP and GFS trades.

Regimes (known the day before the entry, built from the 499 stored stocks; survivor bias applies):
  R1_above200   equal-weight index of the stocks (daily returns clipped to +-20%) closes above its 200-day average
  R2_breadth50  more than 50% of the stocks close above their own 200-day average
  R3_stage2     R1 and the index's 50-day average above its 200-day average
Trades tested: VCP (docs/results/vcp_minervini_2026-12-31_0109, 150-SMA exit) and GFS 50 / 60 / 40 (trend_study round 9:
8% stop, 150-SMA exit). Output: reports/market_regime/summary.csv and a saved run.
Usage: .venv/bin/python scripts/market_regime_study.py
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import duckdb,pandas as pd,numpy as np
c=duckdb.connect(str(ROOT/"data"/"niftyta.duckdb"),read_only=True)
px=c.execute("select symbol,date,close from yfinance_prices_daily where date<='2026-12-29' order by symbol,date").df(); px["date"]=pd.to_datetime(px.date)
w=px.pivot(index="date",columns="symbol",values="close")
ret=w.pct_change(fill_method=None).clip(-0.2,0.2)
idx=(1+ret.mean(axis=1).fillna(0)).cumprod()
sma200=idx.rolling(200).mean(); sma50=idx.rolling(50).mean()
cnt=w.rolling(200).count(); above=(w>w.rolling(200).mean()).where(cnt==200)
breadth=above.sum(axis=1)/above.notna().sum(axis=1).replace(0,np.nan)
# weekly RSI(14) of the index, live: the week still forming counts, using only closes up to each day
def live_weekly_rsi(x, n=14):
    wk = x.groupby(x.index.to_period("W-FRI"))
    last_close = wk.last(); prev_close = last_close.shift()
    out = pd.Series(np.nan, index=x.index)
    ag = al = None
    closes = last_close.to_numpy(); periods = list(last_close.index)
    # Wilder state after each completed week
    gains, losses = [], []
    state = {}
    for i, per in enumerate(periods):
        if i > 0:
            d = closes[i] - closes[i - 1]; gains.append(max(d, 0)); losses.append(max(-d, 0))
        k = len(gains)
        if k >= n:
            if k == n:
                ag, al = np.mean(gains[:n]), np.mean(losses[:n])
            elif k > n:
                ag, al = (ag * (n - 1) + gains[-1]) / n, (al * (n - 1) + losses[-1]) / n
        state[per] = (ag, al, k, closes[i - 1] if i > 0 else np.nan)
    return state
st = live_weekly_rsi(idx)
wk_state = st
wr = np.full(len(idx), np.nan)
pers = idx.index.to_period("W-FRI")
per_list = list(wk_state.keys())
pos_of = {p: i for i, p in enumerate(per_list)}
for j, (d, per) in enumerate(zip(idx.index, pers)):
    i = pos_of[per]
    if i == 0: continue
    prev_ag, prev_al, prev_k, _ = wk_state[per_list[i - 1]]      # state after the previous completed week
    if prev_ag is None or prev_k < 14: continue
    prev_close = idx[idx.index.to_period("W-FRI") == per_list[i - 1]].iloc[-1]
    delta = idx.iloc[j] - prev_close
    ag = (prev_ag * 13 + max(delta, 0)) / 14; al = (prev_al * 13 + max(-delta, 0)) / 14
    wr[j] = 100.0 if al == 0 else 100 - 100 / (1 + ag / al)
wrsi = pd.Series(wr, index=idx.index)
reg=pd.DataFrame({"idx":idx,"R1_above200":idx>sma200,"R2_breadth50":breadth>0.5,"R3_stage2":(idx>sma200)&(sma50>sma200),
                  "F1_breadth_rising":breadth>breadth.shift(10),"F2_idx_wrsi60":wrsi>60,"F3_wrsi50":wrsi>50,
                  "F4_breadth50_or_rising5":(breadth>0.5)|(breadth-breadth.shift(10)>=0.05),"breadth":breadth,"wrsi":wrsi})
reg=reg[sma200.notna()&breadth.notna()&wrsi.notna()]
REGS=["R1_above200","R2_breadth50","R3_stage2","F1_breadth_rising","F2_idx_wrsi60","F3_wrsi50","F4_breadth50_or_rising5"]
print("regime days share ON:",reg[REGS].mean().round(2).to_dict(), "from",reg.index[0].date())
yr=reg.groupby(reg.index.year).agg(R1=("R1_above200","mean"),R2=("R2_breadth50","mean"),R3=("R3_stage2","mean"),F1=("F1_breadth_rising","mean"),F2=("F2_idx_wrsi60","mean"),F3=("F3_wrsi50","mean"),F4=("F4_breadth50_or_rising5","mean"),breadth=("breadth","mean")).round(2)
idxy=idx.groupby(idx.index.year).agg(["first","last"]); yr["eq_wt_idx_%"]=((idxy["last"]/idxy["first"]-1)*100).round(0)
print(yr.to_string())
RESULTS = []


def test(name,t,dc="entry_date"):
    t=t.copy(); t[dc]=pd.to_datetime(t[dc])
    pos=reg.index.searchsorted(t[dc])-1   # the regime known the day before the entry
    ok=pos>=0; t=t[ok]; pos=pos[ok]
    rows=[]
    f=lambda g:(len(g),round((g.R>0).mean()*100),round(g.R.mean(),2),round(g.R.sum()),round(g.R.sort_values().iloc[:int(len(g)*.9)].mean(),2) if len(g)>10 else np.nan)
    for r in REGS:
        m=reg[r].to_numpy()[pos]
        rows.append((r,)+f(t[m])+f(t[~m]))
    print(f"\n== {name}  all: n={len(t)} win={(t.R>0).mean()*100:.0f}% avgR={t.R.mean():.2f} totR={t.R.sum():.0f}")
    out = pd.DataFrame(rows,columns=["regime","ON n","ON win%","ON avgR","ON totR","ON avgR w/o top10%","OFF n","OFF win%","OFF avgR","OFF totR","OFF avgR w/o top10%"])
    print(out.to_string(index=False))
    RESULTS.append(out.assign(trades=name))
v=pd.read_csv(ROOT/"docs"/"results/vcp_minervini_2026-12-31_0109/trades.csv"); test("VCP (150-SMA exit)",v[v.exit=="sma150_close"])
s=pd.read_csv(ROOT/"docs"/"results/trend_study_2026-12-30_0141/trades.csv")
for e in ("gfs50","gfs60_any","gfs40"): test(e+" (8% stop, 150-SMA exit)",s[s.entry==e])

from niftyta.reporting.run_record import md_table, save_run  # noqa: E402

OUT = ROOT / "reports" / "market_regime"
OUT.mkdir(parents=True, exist_ok=True)
table = pd.concat(RESULTS)[["trades"] + [c for c in RESULTS[0].columns if c != "trades"]]
table.to_csv(OUT / "summary.csv", index=False)
yr.to_csv(OUT / "regime_by_year.csv")
summary = ("Market-regime filters on the VCP and GFS trades (regime known the day before entry; survivor bias).\n\n"
           + md_table(table, index=False) + "\n")
(OUT / "README.md").write_text(summary)
g60 = table[(table.trades.str.startswith("gfs60")) & (table.regime == "R2_breadth50")].iloc[0]
save_run("market_regime", {f: OUT / f for f in ("summary.csv", "regime_by_year.csv")}, [ROOT / "docs" / "strategies" / "vcp.md"],
         {"parameters": {"regimes": ["R1_above200", "R2_breadth50", "R3_stage2"], "clip_daily_return": 0.2}}, summary,
         headline={"trades": int(g60["ON n"]), "win_rate": g60["ON win%"] / 100, "avg_R": g60["ON avgR"],
                   "total_R": g60["ON totR"], "profit_factor": float("nan")},
         label="market regime filter on VCP and GFS trades (headline = GFS 60 with breadth above 50%)")
