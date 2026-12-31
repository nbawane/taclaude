# Market regime: does knowing the market first make VCP, cup and GFS work better?

Studied 2026-12-31 with the user. Idea (user): VCP and cup with handle are bull-market strategies, so identify the market
first. Code: `scripts/market_regime_study.py`. Saved runs: `docs/results/market_regime_2026-12-31_1620` (3 regimes) and
`_1631` (7 regimes, the full table: `summary.csv`, `regime_by_year.csv`).

## What was tested
Entry-date regime applied to existing trades (regime known the day before entry, no look-ahead):
VCP (150-day SMA exit, `docs/results/vcp_minervini_2026-12-31_0109`) and GFS 50 / GFS 60 / GFS 40 (trend_study round 9,
8% stop, 150-day SMA exit). The "market" is built from the 499 stored stocks (equal weight, daily returns clipped to +-20%),
so survivor bias applies.

| Regime | Definition |
|---|---|
| R1 | the equal-weight index closes above its 200-day average (ON 74% of days) |
| R2 | breadth: more than 50% of the stocks close above their own 200-day average (ON 60%) |
| R3 | R1 and the index's 50-day average above its 200-day |
| F1 | breadth rising: breadth higher than 10 trading days ago |
| F2 | the index's weekly RSI(14), live (the forming week counts), above 60 |
| F3 | the index's weekly RSI above 50 |
| F4 | breadth above 50% **or** up 5+ points in 10 days (meant to catch recoveries) |

## Results (average R per trade, regime ON / OFF)

| Trades | R1 | R2 breadth > 50% | F1 breadth rising | F2 weekly RSI > 60 | F4 |
|---|---|---|---|---|---|
| VCP (841) | 2.04 / **2.79** | 2.14 / 2.14 | **3.21 / 0.85** | 2.35 / 1.79 | 2.56 / 0.56 |
| GFS 50 (1,580) | 1.50 / 1.21 | 1.60 / 0.99 | 2.05 / 1.00 | 1.63 / 1.08 | 1.61 / 0.77 |
| GFS 60 every candle (2,012) | 1.45 / 1.41 | 1.64 / 0.85 | 1.61 / 1.20 | **1.79 / 0.77** | 1.61 / 0.62 |
| GFS 40 (325) | 1.34 / 0.07 | 1.51 / -0.26 | too few trades | 1.36 / 0.86 | 1.50 / -0.25 |

- **VCP:** the usual trend filter (R1, R2, R3) does nothing, and trades with the index below its 200-day average did better
  (+2.79R). Reason: the trend template already selects leaders, and the big winners start early in a recovery (2020), when a
  lagging filter is still off. "Breadth rising" (F1) separates strongly: +3.21R against +0.85R, and it is the only split
  where VCP stays positive without its top 10% of trades (+0.14R against -0.51R).
- **GFS:** breadth above 50% (R2), the weekly RSI of the index above 60 (F2) and F4 all help; GFS 40 is rescued from a loss.
  GFS 50 and 60 are still positive when the regime is OFF, just weaker.
- **By year:** VCP lost in 2011, 2015 and 2018 and was flat in 2024-26 although the market was up; 2015 looked fine on
  R1 (92% of days ON), so the simple trend filters do not catch the bad years.

## Caveats
- In-sample, 7 regimes x 4 trade sets looked at, thresholds fixed before the run but never tested on unseen data.
- Without the top 10% of trades most rows are slightly negative whether the regime is on or off: profit sits in a few big winners.
- Survivor bias in the index and breadth (today's stocks).
- **Not adopted.** Next step proposed: fix the rule on 2011-2021, test on 2022-2026.

## Reading on 2026-12-31 (as of the 28-29 Dec data; live breadth from Chartink on 31 Dec)
Bias **cautious**: Nifty 50 25,391 is +5.7% above a rising 200-day average but RSI month/week/day is 56/59/49;
Nifty Bank is the strongest (RSI 62.5/63.3); Midcap 150 +0.3% above its 200-day average with weekly RSI 49.7.
Chartink breadth of the Nifty 500: 41% above the 200-day average, 18% with weekly RSI above 60, 2 new 52-week highs, 33% with
daily RSI below 40; 70% advanced that day. Proxy breadth 52% (20 days ago), 49% (10 days ago), 41% (now): falling.
Regime flags: R1 on; R2, F1, F2, F4 off.
