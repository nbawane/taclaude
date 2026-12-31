# Other authors' strategies (researched 2026-12-31)

Rule: each strategy is **one author's published rules** (entry, stop, exit), nothing mixed in; where the author gives
no clear rule, it is left out or marked. Strategies we already have: **Minervini VCP** (`docs/strategies/vcp.md`),
**O'Neil cup with handle** and **Bulkowski cup with handle** (`docs/research/cup_variations.md`).

## Candidates

| Author, source | Idea | Entry | Stop | Exit | Rules complete? |
|---|---|---|---|---|---|
| **Nicolas Darvas**, *How I Made $2,000,000 in the Stock Market* (1960) | stocks making new highs climb in a series of "boxes" | stock at a new high; box top = a high not exceeded for 3 days, box bottom = the lowest low after it, not broken for 3 days; buy-stop just above the box top (he wanted rising volume) | just below the box bottom | stop raised to each new, higher box's bottom (never lowered); out when it breaks | **yes** (sources differ: intraday break or close; the 3-day count) |
| **Stan Weinstein**, *Secrets for Profiting in Bull and Bear Markets* (1988) | buy only in **Stage 2**: breakout from a base above a rising 30-week average | weekly breakout above the base's resistance, 30-week SMA flat-to-rising, price above it, volume well above average (book: about **2x**; some sources 1.5x), relative strength improving | below the base / the last significant low (to check in the book) | weekly close below the 30-week SMA (Stage 3/4) | mostly (volume number and stop to confirm from the book) |
| **Richard Dennis / Curtis Faith**, *The Original Turtle Trading Rules* (free PDF), *Way of the Turtle* (2007) | trend following on breakouts | System 1: 20-day high (skip if the last 20-day signal was a winner); System 2: 55-day high | 2N below the entry (N = 20-day ATR) | System 1: 10-day low; System 2: 20-day low | **yes, fully published** (also position sizing: 1% of equity per N) |
| **Larry Connors & Cesar Alvarez**, *Short Term Trading Strategies That Work* (2008) | buy short pullbacks in an uptrend | close above the 200-day SMA and 2-period RSI below 10 (or 5): buy at the close | **none** (they found stops hurt) | close above the 5-day SMA | **yes**, but no stop (conflicts with our stop rule) |
| **Gil Morales & Chris Kacher**, *Trade Like an O'Neil Disciple* (2010) | **pocket pivot**: an early buy inside a base | up day whose volume beats every down day's volume of the last 10 days, near the 10- or 50-day average, stock in an uptrend | to confirm | sell rules (10-day / 50-day average violations) not found in sources | no (exit and stop need the book) |

Not picked: Livermore (pivotal points, not precise), Elder's triple screen (several free choices), Qullamaggie
(not published as fixed rules), Raschke's Holy Grail (index/futures day trading).

## Recommendation
Test the three with complete published rules first, on the same universe as the cups (NSE top 1000 by value traded,
point in time, 2011-2026, and the last 5 years):
1. **Darvas box**: a breakout-at-new-highs method like VCP, with its own trailing stop and exit.
2. **Turtle (Faith)**: the most completely published; daily breakouts with ATR stop and channel exit.
3. **Weinstein Stage 2**: weekly; confirm the volume figure and the stop from the book first, or test with the
   30-week SMA exit only and mark the stop as unconfirmed.
Connors RSI(2) works without a stop, which breaks our stop rule: test only if the user accepts that. Pocket pivots
need the book's sell rules.

## Sources
- Darvas: https://thepatternsite.com/Darvas.html, https://www.angelone.in/knowledge-center/share-market/darvas-box-strategy,
  https://medium.com/@netpicks/darvas-box-trading-strategy-trading-secrets-from-a-dancer-4c0e3ff56996,
  https://www.tradingview.com/script/SeHcB4CF-Nicolas-Darvas-Box-Breakout-Jayadev-Rana/
- Weinstein: https://www.thepatternsite.com/Stages.html, https://www.gate.com/learn/articles/what-is-stan-weinstein-stage-analysis,
  https://cn.tradingview.com/script/2krBBJnt-Weinstein-Triple-Confirmation/
- Pocket pivots: https://www.oreilly.com/library/view/trade-like-an/9780470616536/9780470616536_pocket_pivots_and_standard_breakout_buy.html,
  https://www.luxalgo.com/library/concept/pocket-pivot.md
- Turtle and Connors: from the authors' books (Faith's rules PDF is public); not re-checked online in this session.

## Test (2026-12-31): Darvas, Turtle, Weinstein; NSE top 1000 (point in time)
Run `docs/results/trend_study_2026-12-31_1633` (`scripts/trend_study.py --universe nse --top-n 1000 --entries
darvas,turtle_s1,turtle_s2,weinstein`), code `src/niftyta/patterns/authors.py`. Same universe and costs as the cup
tests; each with its author's own stop and exit. Money: ₹10 L, 0.5% risk a trade, max 8% of the account per stock.

| Author | Exit | Trades | Win | Avg / trade | Typical risk | PF | 2017-21 / 2022-26 | 2011-2026 money | Last 5 years |
|---|---|---|---|---|---|---|---|---|---|
| Darvas box | box trail | 7,533 | 38% | +1.6% | 11.4% | 1.38 | 2.3 / 1.2 | ₹21 L, 4.6%/yr, DD -31% | -2.6%/yr |
| Turtle System 1 (20-day) | 10-day low | 35,767 | 35% | +0.6% | 7.0% | 1.16 | 1.5 / 0.4 | ₹6 L, -3.2%/yr, DD -74% | +0.4%/yr |
| Turtle System 2 (55-day) | 20-day low | 25,986 | 31% | +1.8% | 6.8% | 1.41 | 2.8 / 1.8 | ₹19 L, 4.0%/yr, DD -58% | +3.7%/yr |
| **Weinstein Stage 2** | **weekly close < 30-week SMA** | 5,962 | 43% | **+16.7%** | **26.1%** | 3.00 | 19.6 / 17.0 | **₹1.20 Cr, 16.4%/yr, DD -24%** | **14.0%/yr, DD -17%** |

Weinstein last 5 years: 2,275 trades, +17.0% a trade, every year positive. **But its first stop (lowest low of the
previous 8 weeks, our reading) is far: 26% typical risk.** Its stop and base/volume numbers must be confirmed from
the book before trusting this. Darvas and Turtle as published did not work on Indian stocks: too many small losses
for the trend they catch (Turtle was built for futures, with pyramiding not modelled here).

### Compared with our own cup mix (`cup_hilip`, not an author's): same universe
Run `docs/results/trend_study_2026-12-31_1644`. Higher lip, handle optional, buy above the breakout candle, candle-low
stop, 150-day SMA exit. 2011-2026: 3,517 trades, 23% win, +6.9% a trade, risk 6.6%, PF 2.25, 37% of stocks positive,
₹34 L (7.8%/yr, DD -38.5%; 2,489 signals found no cash). Last 5 years: 1,493 trades, +9.0% a trade, 9.1%/yr, DD -28%.
Average trade by year: 2023 +29.2%, 2024 -2.7%, 2025 -0.6%, 2026 +0.3%. On today's 499 stocks it had made 19.9%/yr:
most of that edge was survivorship. Weinstein beats it on this universe (16.4%/yr vs 7.8%; last 5 years 14.0% vs 9.1%).

### Weinstein vs our cup mix on today's 499 stocks (survivorship: stocks still listed today)
Run `docs/results/trend_study_2026-12-31_1647` (`--universe all`). ₹10 L, 0.5% risk, max 8%.

| | Trades | Win | Avg / trade | Risk | PF | Stocks + | 2011-2026 | Last 5 years |
|---|---|---|---|---|---|---|---|---|
| Weinstein Stage 2 | 2,852 | 49% | +27.1% | 23.5% | 5.06 | 81% | ₹3.31 Cr, 23.8%/yr, DD -17.5% | 22.6%/yr, DD -12.7% |
| Our cup mix (cup_hilip) | 2,096 | 25% | +11.7% | 5.6% | 3.55 | 56% | ₹1.92 Cr, 19.9%/yr, DD -31.6% | 20.7%/yr, DD -20.4% |

Both look far better on today's 499 stocks than on the point-in-time top 1000 (Weinstein 16.4%/yr, cup mix 7.8%/yr):
the 499 list only holds stocks that survived and grew. Weinstein loses less of its edge (-7 points vs -12).
