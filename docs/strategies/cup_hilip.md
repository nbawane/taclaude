# Our cup mix (higher lip, handle optional)

**Not an author's strategy.** We built this one by testing changes to O'Neil's cup with handle and keeping what
backtested best (`docs/research/cup_variations.md`, recommendation). It mixes **O'Neil's cup shape**, a **pivot at
the higher of the two lips with no handle needed**, a **stop at the breakout candle's low** and an **exit on a close
below the 150-day SMA**. Kept as a reference to compare the authors' strategies against; the project follows one
author's rules, so it is not the default. Code: `cup_hilip` in `scripts/trend_study.py` (`cup_signals`), cup shape
in `src/niftyta/patterns/cup.py`.

## The idea behind it

| Phase | What happens | Our change from O'Neil |
|---|---|---|
| **Prior rise** | the stock climbs 30% or more | same |
| **Cup** | a rounded U, 12-35% deep, the low in the middle half | same |
| **Right lip** | price climbs back near the old high | same (90-105% of the left lip) |
| **Handle** | a small, quiet dip near the old high | **optional**: we don't wait for it |
| **Breakout** | the first close above the old high | **pivot = the higher of the two lips**, so the stock must clear every seller from the cup |

Why it worked better in our tests: many strong cups never form a proper handle. They go straight through the old
high. Waiting for a handle missed them, and buying above the higher lip (not just the handle's high) means there is
no seller left anywhere inside the cup.

## The rules (as the scanner checks them)

| Part | Rule |
|---|---|
| Prior rise | at least **30%** in the ~6 months before the left lip |
| Left lip | a clear swing high (highest of 10 days each side) |
| Cup width | **7 to 65 weeks** from the left lip to the right lip |
| Cup depth | **12-35%** below the left lip |
| Inside the cup | no high more than 2% above the left lip |
| Shape | the low in the middle half of the cup; at least 15% of the days close in the bottom third |
| Right lip | back within **10%** of the left lip (at most 5% above it) |
| Handle | **optional**. If there is one: up to **30 days**, a dip of at most **15%** and at most half the cup's depth, in the **upper half** of the cup |
| Pivot | **the higher of the left lip's high and the right lip's high** |

## The trade

| Step | Rule |
|---|---|
| **Signal** | the **breakout candle**: the **first** close above the pivot (the day before closed at or below it) |
| **Entry** | buy-stop just above the breakout candle's high, live 2 days |
| **Stop** | just below the **breakout candle's low** (typically 5-6% below the entry) |
| **Exit** | the next open after a **close below the 150-day SMA** |
| **Size** | risk a small fixed share of the account per trade (e.g. 0.5%) |

## Stages

| Stage | What to do |
|---|---|
| **Cup forming** | the right side rising (80-90% of the left lip): watchlist only |
| **Right lip in** | note the pivot: the higher of the two lips |
| **Handle (if any)** | fine; it must stay in the upper half of the cup, at most 15% deep |
| **Breakout** | first close above the pivot: buy above the breakout candle, stop at its low |

## What our backtest showed (costs included)

Stop at the breakout candle's low, exit on a close below the 150-day SMA. ₹10 lakh, 0.5% risk a trade, at most 8% of
the account in one stock.

| | Today's 499 stocks (survivors only) | NSE top 1000 by value traded (point in time) |
|---|---|---|
| Trades | 2,096 | 3,517 |
| Win rate | 25%: **3 in 4 trades lose**, typically about -6% | 23% |
| Average gain per trade | **+11.7%** | +6.9% |
| Typical stop distance | 5.6% | 6.6% |
| Gains / losses | 3.55 | 2.25 |
| ₹10 lakh, 2011-2026 | ₹1.92 Cr, **19.9% a year**, worst drawdown -31.6% | ₹34 L, **7.8% a year**, DD -38.5% |
| Last 5 years | 20.7% a year, DD -20.4% | 9.1% a year, DD -28% |

The point-in-time top 1000 is the fair test: most of the 499-stock edge came from stocks that survived and grew.
On the same top 1000, Weinstein Stage 2 made 16.4% a year and O'Neil's own cup 2-3% a year
(`docs/research/author_strategies.md`).

The year matters a lot. Average trade by entry year (499 stocks): 2023 **+42%**, 2013 +24%, 2020 +17%, 2017 +16%,
but 2018 -5%, 2011 -3%, 2024 -1%, 2025 0%. Best trades: HEGAM 2017 (+1,416%), BBOX 2019 (+729%), ZENTEC 2023 (+619%),
KALYANKJIL 2023 (+344%), TRENT 2023 (+302% from a 2.7% stop).

## Checklist and common mistakes

1. Prior rise of 30% or more?
2. A rounded U, 12-35% deep, 7-65 weeks wide, right lip back near the old high?
3. Which lip is higher? That is the pivot.
4. Is today the **first** close above it (yesterday closed at or below)?
5. Stop under the breakout candle's low: more than ~7% away means a big candle; consider skipping.
6. Then hold until a close below the 150-day SMA, however long it takes.

Mistakes: buying above the right lip when the left lip is higher (sellers from the left side are still there);
buying a second or third close above the pivot (late, the stop is far); taking a V; selling the winner early.
TRENT shows the pattern: stopped out in May 2023 (-3%), then the next breakout in June 2023 ran +302%.
