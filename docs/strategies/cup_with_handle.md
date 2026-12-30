# Cup with handle

A chart pattern made popular by **William O'Neil** (*How to Make Money in Stocks*, 1988), who found it before many
of the biggest stock moves he studied. The idea: **a strong stock rests, shakes out the weak holders, then breaks to
new highs.** Rules in code: `src/niftyta/patterns/cup.py`; scan: `scripts/cup_scan.py`.

## The idea behind it

| Phase | What happens | What it means |
|---|---|---|
| **Prior rise** | the stock climbs 30% or more | real demand: big buyers are collecting the stock |
| **Left side of the cup** | it falls 12-35% from the high | profit-taking or a weak market; nervous holders sell |
| **Rounded bottom** | it moves sideways near the low for weeks | selling dries up; patient buyers take what is left |
| **Right side** | it climbs back towards the old high | demand returns |
| **Handle** | a small, quiet dip near the old high | the last shake-out: people who bought at the old high sell at break-even |
| **Breakout** | it closes above the handle's high | nobody left to sell overhead, so the price can run |

A rounded **U**, not a **V**: a V is a sharp drop and a sharp bounce, the sellers are not worn out. A U means time
passed at the bottom and the supply was used up.

## The rules (as the scanner checks them)

| Part | Rule |
|---|---|
| Prior rise | at least **30%** in the ~6 months before the left lip |
| Left lip | a clear swing high (highest of 10 days each side) |
| Cup width | **7 to 65 weeks** from the left lip to the right lip |
| Cup depth | **12-35%** below the left lip |
| Inside the cup | no high above the left lip |
| Shape | the low in the middle half of the cup; at least 15% of the days close in the bottom third |
| Right lip | back within **10%** of the left lip (at most 5% above it) |
| Handle | **5-30 days**; a dip of at most **15%** (and at most half the cup's depth); stays in the **upper half** |
| Pivot | the right lip's high: the price to beat |

## The trade

| Step | Rule |
|---|---|
| **Signal** | the **breakout candle**: the day the stock **closes above the pivot** |
| **Entry** | buy-stop just above the breakout candle's high, live 2 days |
| **Stop** | just below the **breakout candle's low** (typically ~5% below the entry) |
| **Exit** | the next open after a **close below the 150-day SMA** |
| **Size** | risk a small fixed share of the account per trade (e.g. 0.5%) |

The winners are long trends (TRENT ran 19 months), so short exits turn the cup into break-even:

| Exit (candle-low stop) | Average gain per trade | Win rate |
|---|---|---|
| **Close below the 150-day SMA** | **+8.4%** | 24% |
| Daily RSI < 40 | +4.2% | 28% |
| Close below the 20-day SMA | +0.9% | 32% |
| 3-candle trailing stop | +0.2% | 43% |

## Stages

| Stage | What to do |
|---|---|
| **Cup forming** | right side rising (80-90% of the left lip): watchlist only |
| **Cup ready** | right lip in, handle under 5 days: wait for the handle |
| **Handle** | valid handle: note the pivot, watch for a close above it |
| **Breakout** | closed above the pivot: buy above the breakout candle, stop at its low |

## What our backtest showed (499 stocks, 2011-2026, costs included)

| | |
|---|---|
| Trades | 730 (about 45 a year across all stocks) |
| Win rate | 24%: **3 in 4 trades lose**, typically about -4% |
| Average gain per trade | **+8.4%** (+1.39R) |
| Gains / losses | 2.76 |
| ₹10 lakh, 0.5% risk per trade | ₹34 lakh, 8.2% a year, worst drawdown -28% |

Many small losses and a few huge winners: the best, TRENT 2023, made +321% from a 2.6% stop. The market matters a
lot: in strong years (2014, 2023) up to 62% of breakouts reached +20%, in weak years (2018, 2019) 13-18%.

**Volume** (O'Neil's extra checks): a handle with drying volume did not help in our data; breakout volume of 1.4x
the 50-day average or more helped a little (36% reached +20% vs 30%). TRENT broke out on 0.9x and still became the
best trade: a hint, not a rule.

## Checklist and common mistakes

1. Prior rise of 30% or more?
2. A rounded U, 12-35% deep, 7-65 weeks wide?
3. A short, shallow handle in the upper half?
4. Closed above the pivot today (the breakout candle)?
5. Stop under the breakout candle's low: more than ~7% away means a big candle; consider skipping.
6. Breakout volume above average is a plus.

Mistakes: buying inside the cup or handle before the breakout (many cups never break out); taking a V; a handle
that drops into the lower half (the pattern failed); selling the winner early.
