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

## Bulkowski's own page (read 2026-12-31 from a copy the user saved; thepatternsite.com/cup.html)
Summary in our words (his page and book: *Encyclopedia of Chart Patterns*, 3rd ed.). Bull market, 913 trades.

| Item | Bulkowski | Ours |
|---|---|---|
| Rank / results | 3rd of 39 patterns; break-even failure 5%; average rise 54%; throwback 62%; 61% meet the target | - |
| Prior trend | price rises into the cup, but he gives it little weight | prior rise >= 30% required |
| Shape | U-shaped, not V (variations allowed) | low in the middle half, >= 15% of days in the bottom third |
| Cup length | 7 to 65 weeks (variations allowed) | 7-65 weeks |
| Handle | required; at least 1 week, **no maximum**, in the upper half of the cup | 5-30 days, upper half, dip <= 15% and <= half the cup |
| Rims | near the same price, flexible | right lip within 10% below / 5% above the left |
| Buy | close above the **right cup rim**; early buy: close above a down-sloping trendline along the handle peaks | first close above the right lip high |
| Stop | the **handle low**, raised as price rises | breakout candle low (user's rule); handle low tested: +12.9% a trade |
| Target | (right rim - cup low) x 61%, added to the breakout price | none (150-day SMA exit) |
| Handle length | handles **shorter than the median 22 days** did better after the breakout | tested in "Rule tests": not a clear gain on our data |
| After the breakout | 47% of 300 cups (1990-2024) dropped substantially within two months; 23% rose no more than 15% before dropping | 61% stopped within 120 days |
| Depth, volume | not given on the page (may be in the book) | depth 12-35%; volume reported only |

## Test (2026-12-31): Bulkowski's cup with handle, all 499 stocks, 2011-2026
Run `docs/results/trend_study_2026-12-31_1546`; entries `cup_bk*` in `scripts/trend_study.py` (BULKOWSKI). His rules
from the page above: no prior-rise rule, cup 7-65 weeks, U-shape and rims as ours, handle at least 1 week with **no
maximum**, in the upper half of the cup (no other depth limit), signal = first close above the right rim, **buy at
that close** (buy-stop at the breakout close), **stop at the handle low**, target = rim + 61% of the cup height (exit
`target`). Not on his page, kept from ours: cup depth 12-35% (`cup_bk_deep`: up to 50%). `_h22` = handle <= 22 days
(his short-handle finding). `_cl` = stop at the breakout candle low instead (the user's rule). Money: ₹10 L, 0.5%
risk a trade, max 8% of the account per stock.

| Entry | Exit | Trades | Win | Avg / trade | Typical risk | PF | Stocks + | 2017-21 / 2022-26 | Money |
|---|---|---|---|---|---|---|---|---|---|
| Our cup | 150-day SMA | 730 | 24% | +8.4% | 5.2% | 3.01 | 37% | 3.2 / 13.7 | ₹34 L, 8.2%/yr, DD -28% |
| **Bulkowski, as written** | **his target** | 1,565 | 49% | **+0.8%** | 8.8% | 1.17 | 54% | 0.5 / 1.0 | ₹13 L, 1.7%/yr, DD -25% |
| Bulkowski | 150-day SMA | 1,523 | 32% | +10.0% | 8.8% | 2.88 | 56% | 4.1 / 12.4 | ₹54 L, 10.9%/yr, DD -34% |
| Bulkowski, cup to 50% | his target | 1,937 | 49% | +1.4% | 9.4% | 1.29 | 60% | 1.7 / 0.9 | ₹19 L, 4.1%/yr, DD -22% |
| **Bulkowski, cup to 50%** | **150-day SMA** | 1,855 | 33% | **+13.7%** | 9.3% | 3.47 | 60% | 8.3 / 12.5 | **₹1.23 Cr, 16.7%/yr, DD -33%** |
| Bulkowski, handle <= 22 days | 150-day SMA | 1,384 | 31% | +9.8% | 8.5% | 2.83 | 53% | 4.4 / 11.5 | ₹51 L, 10.6%/yr, DD -34% |
| Bulkowski, candle-low stop | 150-day SMA | 1,597 | 20% | +6.0% | 4.3% | 2.59 | 44% | 1.8 / 9.2 | ₹29 L, 6.7%/yr, DD -38% |
| Bulkowski to 50%, candle-low stop | 150-day SMA | 1,984 | 21% | +8.4% | 4.5% | 3.12 | 49% | 3.4 / 8.9 | ₹80 L, 13.6%/yr, DD -38% |

**Conclusion:** Bulkowski's rules **as written** (exit at his measure-rule target) barely make money: about half the
trades reach the target, but the winners are capped at ~+20-30% while losers lose the ~9% to the handle low, and
costs eat the rest (+0.8% a trade). His **pattern** with his handle-low stop is good when winners are let run (150-day
SMA exit): +10.0% a trade, and +13.7% with cups up to 50% deep. The short-handle rule (<= 22 days) did not help here.
His handle-low stop beats the breakout candle low on every line (wider stop, but far fewer stop-outs). Compare: the
background research's best, `cup_hilip` (no handle needed, higher lip, candle-low stop): +11.7% a trade, 19.9%/yr,
DD -31%. Caveat: today's 499 stocks (survivorship).

## Test (2026-12-31): one author at a time, NSE top 1000 (point in time), 2011-2026
Run `docs/results/trend_study_2026-12-31_1621`: `scripts/trend_study.py --universe nse --top-n 1000`. Every NSE
stock in `prices_daily` (incl. delisted, so far less survivorship), adjusted for known corporate actions, history cut
at unexplained >40% one-day jumps; a signal counts only if the stock was in that year's top 1000 by average daily
value traded in the year before (stand-in for market cap: no share data stored) and trades >= ₹1 Cr a day (50-day
average). O'Neil numbers from secondary sources (not checked against his book). Money: ₹10 L, 0.5% risk, max 8%.

| Author, rules as published | Exit | Trades | Win | Avg / trade | Typical risk | PF | 2017-21 / 2022-26 | Money |
|---|---|---|---|---|---|---|---|---|
| **O'Neil** (handle drifting down, volume >= 1.4x, within 5%, 8% stop) | **+20%, 8-week rule** | 949 | 34% | +1.4% | 8.6% | 1.23 | 0.4 / 1.8 | ₹14 L, 2.3%/yr, DD -29% |
| O'Neil | +25%, 8-week rule | 949 | 32% | +1.9% | 8.6% | 1.31 | 1.0 / 2.5 | ₹16 L, 2.9%/yr, DD -30% |
| O'Neil, handle drift not required | +20%, 8-week rule | 968 | 34% | +1.3% | 8.6% | 1.22 | 0.3 / 1.8 | ₹14 L, 2.2%/yr, DD -29% |
| **Bulkowski** (handle low stop) | **his target** | 2,286 | 48% | +0.2% | 9.4% | 1.04 | -0.4 / 0.7 | ₹10 L, -0.2%/yr, DD -33% |
| Bulkowski, cup to 50% | his target | 2,982 | 48% | +0.7% | 10.2% | 1.13 | 0.8 / 1.0 | ₹15 L, 2.5%/yr, DD -30% |
| *Reference, not an author's exit:* O'Neil entry + stop | 150-day SMA | 946 | 28% | +7.6% | 8.6% | 2.32 | 2.6 / 11.3 | ₹36 L, 8.4%/yr, DD -29% |
| *Reference:* Bulkowski, cup to 50% | 150-day SMA | 2,893 | 30% | +8.4% | 10.1% | 2.34 | 7.4 / 9.7 | ₹52 L, 10.7%/yr, DD -34% |
| *Reference:* our cup (candle stop) | 150-day SMA | 1,051 | 23% | +6.9% | 5.8% | 2.44 | 2.6 / 11.0 | ₹28 L, 6.6%/yr, DD -33% |

**Conclusion:** followed exactly as published, **neither O'Neil nor Bulkowski's cup with handle made useful money on
Indian stocks 2011-2026** (about 2-3% a year at best, below a fixed deposit). Their patterns do find stocks that
then trend: with a 150-day SMA exit (not their rule) they make 8-11% a year. The published profit-taking rules
(+20-25%, 61% target) cut the few big winners that pay for the many small losses. On the wider, less survivorship-
biased universe every cup result is lower than on today's 499 stocks (Bulkowski 50% + 150-day: +8.4% vs +13.7% a
trade).

### Same run, last 5 years only (trades entered 2022-01-01 to 2026-12-30)
Trades of `trend_study_2026-12-31_1621` filtered to entry >= 2022 (no rerun). ₹10 L, 0.5% risk, max 8%.

| Author, as published | Exit | Trades | Win | Avg / trade | PF | Money | Worst fall |
|---|---|---|---|---|---|---|---|
| O'Neil | +20%, 8-week rule | 471 | 36% | +1.8% | 1.32 | 4.7%/yr | -21% |
| O'Neil | +25%, 8-week rule | 471 | 34% | +2.5% | 1.43 | 5.8%/yr | -20% |
| Bulkowski | his target | 1,168 | 50% | +0.7% | 1.15 | 1.6%/yr | -17% |
| Bulkowski, cup to 50% | his target | 1,497 | 49% | +1.0% | 1.21 | 5.8%/yr | -17% |
| *Ref:* O'Neil entry + stop | 150-day SMA | 470 | 31% | +11.3% | 3.04 | 12.4%/yr | -11% |
| *Ref:* Bulkowski, cup to 50% | 150-day SMA | 1,439 | 32% | +9.7% | 2.65 | 14.4%/yr | -20% |
| *Ref:* our cup | 150-day SMA | 507 | 26% | +11.0% | 3.48 | 13.8%/yr | -16% |

Average trade by entry year: O'Neil +25%: 2022 +1.4, 2023 +8.5, 2024 -1.3, 2025 -2.3, 2026 -0.9; Bulkowski target:
0.0, +3.8, -1.7, -1.6, -0.3; Bulkowski 50% + 150-day: +4.0, +32.2, -1.5, -1.1, -0.6. Nearly all the gain is 2023 (a
strong bull year); 2024-26 lost a little in every version: cups need a bull market (market filter still to test).
