# Cup with handle: published variations (researched 2026-12-30)

Our rules: `docs/strategies/cup_with_handle.md`, code `src/niftyta/patterns/cup.py`. Sources are mostly secondary
(guides quoting O'Neil, IBD, Bulkowski, Minervini); Bulkowski's own page refused automated reading, and numbers
differ between sources. Check the books before treating any number as exact.

## Rules: ours vs published

| Rule | Ours | Published |
|---|---|---|
| Handle length | 5-30 days | Bulkowski: handles **shorter than the median 22 days** did better; guides: 1-4 weeks |
| Handle depth | <= 15% and <= half the cup depth | about **1/3 of the cup depth**, or 12-15% of the cup height; upper half of the cup (Minervini: upper third) |
| Handle shape | any | O'Neil: **drifts down** (lower highs) on drying volume |
| Breakout volume | reported only | O'Neil: **>= 50% above** the 50-day average (1.5x); others 1.4-1.5x |
| Pivot | right lip high | IBD: handle high; Fidelity: old resistance on the right side; some: the higher of the two lips |
| Stop | breakout candle low (user's rule) | IBD: 7-8% below the buy point (rejected by the user: too much risk) |
| Relative strength | not used | O'Neil requires improving relative strength; no published backtest found |
| Market | not used | not a formal rule; our data: 13-18% of breakouts reached +20% in bad years vs up to 62% in good |

## Other entries

| Variation | Idea |
|---|---|
| Cup without handle | buy when the price clears the left lip, no handle |
| Minervini cheat (3C) | early buy inside the cup, lower or middle third of the base, on the breakout of a small tight pause on the right side, before the handle; tighter stop |
| VCP (volatility contraction pattern) | each pullback in the base smaller than the last (e.g. 25%, 12%, 6%), volume drying; buy the breakout of the last, tightest contraction; very tight stop |
| Minervini trend template (filter) | price above the 150- and 200-day averages, 150 above 200, 200 rising, 50 above 150 and 200, price above 50, >= 30% above the 52-week low, within 25% of the 52-week high, relative strength rank >= 70 |

## Published statistics
- Bulkowski (bull markets, via secondary sources): 5% of breakouts failed to gain 5%; 61% reached the price target;
  62% threw back to the breakout price, and throwbacks hurt performance; ranked 3rd of 39 patterns. A later review:
  47% dropped substantially within two months of the breakout.
- Ours (`scripts/cup_scan.py --history`, 927 breakouts 2011-2026): 49% reached +10%, 35% +20% before the handle-low
  stop; 61% were stopped within 120 days.

## Test plan
1. Shorter, shallower handle (<= 22 days, <= 1/3 of the cup depth). 2. Handle drifting down. 3. Breakout volume
>= 1.5x as a rule. 4. Pivot = the higher lip. 5. Cup without handle. 6. Minervini trend template filter.
7. Market filter. 8. Minervini cheat entry and VCP (new entries, tighter stops).

## Sources
- Bulkowski, The Pattern Site: https://www.thepatternsite.com/cup.html (not readable automatically)
- LuxAlgo: https://www.luxalgo.com/blog/cup-and-handle-pattern-success-rates-explained/ and
  https://www.luxalgo.com/library/concept/cup-with-handle-base/
- O'Neil's criteria (PDF): https://www.sponser.co.il/forumfiles/6910Cup%20With%20Handle.pdf
- AAII: https://www.aaii.com/journal/article/the-cup-with-handle-pattern
- Fidelity: https://www.fidelity.com/learning-center/trading-investing/technical-analysis/technical-indicator-guide/cup-with-handle
- Tastytrade: https://tastytrade.com/learn/platforms-and-tools/charts/cup-and-handle/
- Capital.com: https://capital.com/en-ae/learn/technical-analysis/cup-and-handle-pattern
- Wikipedia: https://www.wikipedia.org/wiki/Cup_and_handle
- StockCharts: https://chartschool.stockcharts.com/table-of-contents/chart-analysis/chart-patterns/cup-with-handle
- Forextester: https://wp.forextester.com/cup-and-handle-pattern
- Roboforex: https://roboforex.com/blog/education/cup-and-handle-pattern/
- Minervini cheat (IBD Live notes): https://lilys.ai/en/notes/notebooklm-20251211/minervini-favorite-chart-cheat
- Recapio: https://recapio.com/digest/mark-minervinis-favorite-chart-setup-the-cheat-ibd-live-by-investor-s-business-daily
- The Setup Factory: https://thesetupfactory.substack.com/p/mastering-the-minervini-low-cheat
- ChartMill: https://chartmill.com/documentation/stock-screener/fundamental-analysis-investing-strategies/465-Mark-Minervini-Strategy-Think-and-Trade-Like-a-Champion-Trading-Strategy
- Minervini entries (notes): https://lilys.ai/ru/notes/notebooklm-20251211/mark-minervini-3-entry-secrets
- SEPA script: https://in.tradingview.com/script/kcihs4Hp-Minervini-SEPA-System

## Test 1 (2026-12-30): Minervini trend template and VCP, all 499 stocks, 2011-2026
Run: `docs/results/trend_study_2026-12-30_*` "Minervini test". Code: `src/niftyta/patterns/minervini.py`; entries
`cup_tt`, `vcp`, `vcp_cl` in `scripts/trend_study.py`. Exit: close below the 150-day SMA unless noted.

| Entry | Stop | Trades | Win | Avg gain / trade | Typical risk | PF | Stocks + | Money (0.5% risk, max 8%) |
|---|---|---|---|---|---|---|---|---|
| Cup (ours) | breakout candle low | 730 | 24% | +8.4% | 5.2% | 2.76 | 37% | ₹34 L, 8.2%/yr, DD -28% |
| Cup + trend template | breakout candle low | 171 | 27% | +10.0% | 5.5% | 2.60 | 31% | ₹23 L, 5.7%/yr, **DD -10%** |
| **VCP + trend template** | **breakout candle low** | 895 | 22% | **+11.3%** | **5.1%** | 3.04 | 39% | **₹1.71 Cr, 19.5%/yr, DD -24%** |
| VCP + trend template | last contraction low | 784 | 36% | +18.1% | 11.4% | 3.42 | 51% | ₹1.13 Cr, 16.4%/yr, DD -27% |
| VCP, exit daily RSI < 40 | breakout candle low | 945 | 27% | +4.3% | 5.1% | 1.91 | 41% | ₹66 L, 12.6%/yr, DD -19% |

**Conclusion:** Minervini's VCP holds up: positive in both halves (+1.99R / +1.14R per trade), about 2.4x the money of
our cup with the same tight stop. The trend template on cups removes 3 in 4 trades: smoother (DD -10%) but less
money. His own stop (last contraction low) wins more often but risks ~11%: too wide for the candle-low rule. The
3-candle trail is break-even for every entry again. Caveat: today's 499 stocks (survivorship); VCP detection is our
reading of his rules.

## Rule tests (background research, 2026-12-30/31)
Fixed for every test: stop = the breakout candle's low, exit = a close below the 150-day SMA, costs included,
2011-2026, all 499 stocks. "Avg" = average % gain per trade; "years +" = share of years with a positive sum; halves =
average % per trade for entries in 2017-21 / 2022-26. Money: ₹10 L, risk 0.5% a trade, max 8% in one stock; "equal" =
1% of the account per trade. Runs: `docs/results/trend_study_2026-12-30_2358` (round 1), `..._2026-12-31_0001`,
`_0003`, `_0005` (rounds 2-4). Code: `cup.stage()` options, `CUP_RULES` and `cup_signals` in `scripts/trend_study.py`;
table: `scripts/portfolio_sim.py --stats`.

### Round 1: each rule alone
| Entry | Rule changed | Trades | Win | Avg | PF | Stocks + | Years + | Halves | Money (0.5% risk) | Equal 1% |
|---|---|---|---|---|---|---|---|---|---|---|
| `cup` | today's rules | 730 | 24% | +8.4% | 3.01 | 37% | 69% | 3.2 / 13.7 | 8.2%/yr, DD -28% | 3.4%/yr |
| `cup_h22` | handle <= 22 days | 700 | 24% | +8.7% | 3.10 | 38% | 62% | 3.4 / 14.3 | 8.0%/yr, DD -27% | 3.4%/yr |
| `cup_d3` | handle dip <= 1/3 of the cup depth | 504 | 24% | +10.0% | 3.66 | 36% | 62% | 2.9 / 17.9 | 7.2%/yr, DD -22% | 2.8%/yr |
| `cup_drift` | handle's last 5 days' high below the right lip | 709 | 23% | +8.4% | 2.99 | 36% | 69% | 3.0 / 13.8 | 8.7%/yr, DD -25% | 3.3%/yr |
| `cup_vol` | breakout volume >= 1.5x the 50-day average | 522 | 27% | +10.3% | 3.29 | 37% | 56% | 5.2 / 15.5 | 9.6%/yr, DD -21% | 3.0%/yr |
| **`cup_hilip`** | **pivot = the higher lip, handle optional** | **2093** | 25% | **+11.7%** | 3.57 | **56%** | **76%** | **10.2 / 14.5** | **19.9%/yr, DD -31%** | **11.2%/yr** |
| `cup_nohandle` | first close above the left lip | 1786 | 26% | +12.6% | 3.66 | 54% | 65% | 10.6 / 15.8 | 18.4%/yr, DD -29% | 10.5%/yr |
| `cup_tt` | Minervini trend template | 171 | 27% | +10.0% | 3.14 | 31% | 50% | 8.1 / 14.6 | 5.7%/yr, DD -10% | 1.1%/yr |
| `cup_m200` | Nifty 500 above its 200-day SMA (from 2017) | 412 | 23% | +9.4% | 3.18 | 32% | 50% | 0.2 / 13.9 | 6.5%/yr, DD -21% | 3.6%/yr |
| `cup_mkt` | Nifty 500 weekly RSI > 60 (from 2017) | 327 | 24% | +10.0% | 3.42 | 32% | 40% | 1.3 / 17.4 | 6.9%/yr, DD -17% | 2.9%/yr |
| `cup_loose` | handle up to 50 days, to 20% / 0.6 x depth, low in the upper 60% | 1016 | 24% | +9.0% | 3.15 | 42% | 69% | 5.6 / 14.1 | 10.8%/yr, DD -28% | 5.0%/yr |

The handle rules (length, depth, drift) barely matter. What matters is **not waiting for a handle**: buying the first
close above the higher of the two lips takes 3x the trades, and they are better trades (positive in both halves,
56% of stocks positive vs 37%). Market filters cut trades without improving consistency.

### Round 2-3: the higher-lip entry combined with the others
| Entry | Trades | Win | Avg | PF | Stocks + | Years + | Worst year | Halves | Money (0.5% risk) | Equal 1% |
|---|---|---|---|---|---|---|---|---|---|---|
| `cup_hilip` | 2096 | 25% | +11.7% | 3.55 | 56% | 76% | -284% | 10.1 / 14.5 | 19.9%/yr, DD -32% | 11.2%/yr |
| + handle <= 22 days (`cup_h22_hi`) | 2075 | 25% | +11.8% | 3.58 | 55% | 76% | -291% | 10.2 / 14.6 | 20.0%/yr, DD -31% | 11.2%/yr |
| + handle <= 1/3 depth (`cup_d3_hi`) | 1901 | 26% | +12.6% | 3.79 | 54% | 71% | -263% | 10.9 / 15.6 | 20.6%/yr, DD -31% | 11.0%/yr |
| + breakout volume 1.5x (`cup_hilip_vol`) | 1689 | 27% | +12.7% | 3.56 | 54% | 65% | -271% | 9.2 / 16.7 | 19.0%/yr, DD -33% | 10.0%/yr |
| + Nifty 500 > 200 SMA (`cup_hilip_m200`) | 1202 | 25% | +11.7% | 3.50 | 46% | 70% | -269% | 8.7 / 13.9 | 12.5%/yr, DD -38% | 10.6%/yr |
| + Nifty 500 weekly RSI > 60 (`cup_hilip_mkt`) | 972 | 26% | +13.9% | 4.08 | 48% | 60% | -203% | 11.3 / 17.0 | 17.7%/yr, DD -28% | 11.0%/yr |
| + trend template (`cup_hilip_tt`) | 633 | 24% | +15.6% | 4.30 | 37% | 81% | -228% | 17.9 / 15.2 | 21.5%/yr, DD -18% | 5.6%/yr |
| + 1/3 depth + trend template (`cup_d3_hi_tt`) | 558 | 25% | +17.1% | 4.68 | 37% | 75% | -134% | 20.0 / 16.9 | 22.1%/yr, DD -16% | 5.4%/yr |
| + volume + trend template (`cup_hilip_vol_tt`) | 487 | 27% | +17.7% | 4.46 | 37% | 75% | -204% | 16.7 / 19.0 | 17.7%/yr, DD -16% | 5.0%/yr |

Exit on daily RSI < 40 instead (best 3): `cup_hilip` +4.8%/trade, 10.5%/yr DD -24%; `cup_hilip_tt` +5.2%, 10.6%/yr
DD -16%; `cup_d3_hi_tt` +5.3%, 9.3%/yr DD -14%. About half the gain of the 150-day SMA exit, as before.

### Round 4: check on the 205-stock bucket
| Entry | Trades | Avg | PF | Stocks + | Years + | Halves | Money (0.5% risk) | Equal 1% |
|---|---|---|---|---|---|---|---|---|
| `cup` (today) | 458 | +6.1% | 2.55 | 38% | 44% | 3.7 / 7.8 | 6.7%/yr, DD -25% | 1.7%/yr |
| **`cup_hilip`** | 1234 | **+8.9%** | **3.09** | **61%** | **65%** | 7.4 / 9.0 | **13.9%/yr, DD -23%** | **5.8%/yr** |
| `cup_hilip_tt` | 401 | +7.8% | 2.79 | 35% | 62% | 6.8 / 5.8 | 8.7%/yr, DD -17% | 1.9%/yr |
| `cup_d3_hi_tt` | 353 | +8.1% | 2.90 | 33% | 62% | 7.9 / 6.4 | 9.2%/yr, DD -16% | 1.7%/yr |

The trend-template versions lead on all 499 stocks but lose that lead on the bucket; `cup_hilip` holds up on both.

### Recommendation: one rule set (`cup_hilip`)
1. **Cup**: as today. Prior rise >= 30%; depth 12-35%; 35-325 days wide; low in the middle half of the cup; no high
   inside the cup above the left lip +2%; right lip between 90% and 105% of the left lip.
2. **Handle: optional.** If there is one (up to 30 days), it must stay within 15%, within half the cup depth and in
   the upper half of the cup, as today. No need to wait for it.
3. **Pivot = the higher of the two lips** (left lip high or right lip high).
4. **Signal**: the first daily close above the pivot (the day before closed at or below it). Buy above that breakout
   candle's high.
5. **Stop**: the breakout candle's low. **Exit**: a close below the 150-day SMA.

Why: it is the only rule set that beats today's rules on every measure in both universes. It has positive halves
(10 / 15% a trade, vs 3 / 14% today), 56-61% of stocks positive (vs 37%), 65-76% of years positive, and 2-3x the
money (19.9%/yr vs 8.2% on all stocks; 13.9% vs 6.7% on the bucket).

What it gives up:
- **More trades.** About 130 a year on all stocks, so at 0.5% risk many signals find no cash (1,224 skipped).
- **Deeper drawdown on all stocks:** -32% vs -28%.
- **Some quality.** It buys cups whose handle has not formed, so some are early or fail at the lip.

Runner-up if a smoother ride matters more than money: add the Minervini trend template (`cup_hilip_tt`). It gave
21.5%/yr with drawdown -18% on all stocks, but it fell to 8.7%/yr on the bucket and has only 37% of stocks positive.

Caveats:
- Today's stock list (survivorship bias).
- Sums in R are inflated by tight stops on a few 2023 winners (TRENT, BEL), so judge by % per trade and money.
