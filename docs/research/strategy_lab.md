# Strategy lab: better entry, stop and exit for GFS

GFS only (2026-12-29: other methods are parked for another day; the old all-methods log and script are kept
locally in `reports/later/`, git-ignored). Goal: the GFS rules that give the most **consistent** result, not the
biggest. Every test runs Malkan literal and ours side by side.

Tool: `scripts/trend_study.py` (one position per stock, costs, R from the first stop, 205-stock backtest bucket,
2017-21 vs 2022-26). Money: `scripts/portfolio_sim.py` (one ₹10 lakh account). Per stock: `scripts/gfs_stock.py`.
Consistency = positive in both halves, share of positive years, share of positive stocks, profit factor, worst year.

Earlier GFS findings (before the bucket): GFS 60 + exit RSI < 40 ~+0.9R/trade; trend exits (RSI 40, 150-day SMA)
beat short trails; GFS 40 and GFS 60 are rare per stock, so one stock's result says little.

## Round 5 (2026-12-29): GFS entries x exits x initial stops, bucket (205 stocks)
Runs: `docs/results/trend_study_2026-12-29_*` labelled "round 5a" and "round 5b".
Entries: gfs40 (ours 38-43, re-alerts, 1:2.5), gfs40_lit (Malkan 40-45, 1:3), gfs60 (ours, 1:2.5), gfs60_any (every
GFS 60 confirmation, no reward check), gfs60_lit (1:3), gfs60_s60 (dip holds 60), each also with `_mkt` (Nifty 500
weekly RSI > 60). Exits: 18 incl. `malkan` (book at the swing high, trail 3 candles after RSI 60). Stops: candle low,
5/10-day swing low, 2/3 ATR, 8%.

| Entry | Exit | Stop | Trades | Win | Avg R | PF | Stocks + | Years + | Worst year | 17-21 / 22-26 |
|---|---|---|---|---|---|---|---|---|---|---|
| gfs60_any | close < 150-day SMA | 8% | 1227 | 32% | +1.09 | 2.75 | **68%** | 6/9 | -58R | +0.82 / +1.30 |
| gfs60_any | weekly RSI < 50 | 8% | 1288 | 32% | +0.91 | 2.53 | 65% | 6/9 | -46R | +0.76 / +1.03 |
| gfs60_any_mkt | weekly RSI < 50 | 8% | 940 | 33% | +1.13 | **2.89** | 63% | 6/9 | -51R | +0.81 / +1.42 |
| gfs60_any | daily RSI < 40 | candle | 1763 | 21% | +0.66 | 1.78 | 58% | 4/9 | -125R | +0.53 / +0.75 |
| gfs40_mkt | close < 150-day SMA | 8% | 136 | 38% | +0.98 | 2.73 | 41% | **7/8** | **-2.5R** | +0.62 / +1.39 |
| gfs40 | close < 20-day SMA | candle | 234 | 44% | +0.23 | 1.85 | 47% | 7/9 | -1.9R | +0.05 / +0.40 |
| gfs40 (now: trail 3 from +1R) | trail3_1R | candle | 234 | 39% | +0.26 | 1.46 | 44% | 5/9 | -12.5R | -0.17 / +0.68 |
| gfs40_lit (Malkan) | malkan | candle | 98 | 35% | +0.27 | 1.37 | 37% | 6/9 | -6.6R | -0.09 / +0.52 |
| gfs60_lit (Malkan) | malkan | candle | 185 | 30% | -0.05 | 0.91 | 37% | 1/9 | -13.9R | -0.31 / +0.10 |

Money (₹10 L, 2018-2026, 1% risk / 25% cap; 0.5% / 15% in brackets):
gfs60_any + weekly RSI < 50 + 8%: ₹26.0 L, 11.2% CAGR, DD -23% (₹21.4 L, 8.8%) ·
gfs60_any + 150-SMA + 8%: ₹20.9 L, 8.6%, DD -20% (₹22.6 L, 9.5%) ·
gfs40_mkt + 150-SMA + 8%: ₹18.4 L, 8.1%, **DD -8%** (₹17.8 L, 7.6%) · gfs40 + 20-SMA: ₹13.7 L, 3.6%, DD -5.5%.

**Findings**
1. **GFS 60: drop the reward check.** With 1:2.5 or 1:3 it keeps ~200 trades and loses in 2017-21; every
   confirmation candle (gfs60_any) gives 1200-1800 trades, positive in both halves, 2/3 of stocks positive.
2. **Initial stop: 8% below the entry beats the confirmation-candle low** for consistency (win rate 21% -> 32%,
   PF 1.8 -> 2.75, worst year halved). The candle low is too tight: normal noise stops it out.
3. **Exit: hold the trend.** Close below the 150-day SMA or weekly RSI < 50. Short trails and Malkan's swing-high
   target cut the winners (GFS 60 + `malkan` is negative).
4. **GFS 40 is rare** (1 trade per stock in 9 years). Most consistent: with the Nifty 500 filter, 8% stop and the
   150-SMA exit: 7 of 8 years positive, worst year -2.5R, drawdown -8%. Our current trail from +1R is weaker (lost
   in 2017-21).
5. **Nifty 500 weekly RSI > 60 filter** raises R per trade and PF but removes trades; in money it did not help GFS 60.
6. Bad years for every GFS 60 version: 2018, 2019 (mid/small-cap bear) and 2026 so far. No version is positive
   every year.

Not yet adopted. To decide with the user: GFS 60 without the reward check, 8% initial stop, trend exit (150-day
SMA or weekly RSI < 50) for both GFS 40 and GFS 60.
Next: a stop between candle and 8% (e.g. 5%, or the pullback low), and ranking GFS 60 signals on busy days.

## Round 6 (2026-12-29): 5% stop, position sizing and "most probable stock first"
Run: `docs/results/trend_study_2026-12-29_*` "round 6"; money with `scripts/portfolio_sim.py --grid` and `--rank`.
- **5% stop vs 8%:** 5% gives a little more R per trade (GFS 60 +1.17R vs +1.09R) but fewer winners (23% vs 32%),
  fewer positive stocks (62% vs 68%) and a worse bad year (-84R vs -58R). 8% stays the steadier stop.
- **Ranking same-day signals** by the stock's earlier GFS record (walk-forward) or by 6-month strength: no steady
  gain (±2% CAGR either way, looks like luck).
- **Sizing** (₹10 L, GFS 60 every signal, 8% stop): fixed 0.25-2% risk, equal slices 4-10%, drawdown brake,
  track-record size: all land at **7-11% CAGR, drawdown -16% to -31%**. Best balance: risk 0.5% per trade, max 8%
  of the account per stock (~12-15 positions): ₹23.4 L, 9.9% CAGR, DD -19% (150-SMA exit); risk 0.6% / max 10%:
  8.7%, DD **-16%**. Risking 2% raises the drawdown to -31% without more profit.
- Why sizing cannot fix it: holds are ~100 days, so the account is full and 500-1000 of ~1300 signals are skipped
  whatever the sizing. GFS 40 (+ Nifty 500 filter) is too rare to fill an account (8% CAGR, DD -8%).
**Conclusion:** sizing is not the lever. Use 0.5% risk, max 8% per stock. More return has to come from the rules
(a shorter hold that keeps the R, or better signals), not from sizing.
