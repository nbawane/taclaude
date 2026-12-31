# Weinstein Stage 2

From **Stan Weinstein**, *Secrets for Profiting in Bull and Bear Markets* (1988). Every stock moves through four
stages; you buy only when it **breaks out of a base into Stage 2**, above a rising 30-week average, and you hold until
it **drops back below that average**. Everything is read on **weekly candles**. Rules in code:
`src/niftyta/patterns/authors.py` (`weinstein`); backtest: `scripts/trend_study.py --entries weinstein --exits w30`.

## The idea behind it

| Stage | What the chart shows | What it means | What to do |
|---|---|---|---|
| **1. Base** | price moves sideways; the 30-week SMA flattens | the fall is over; sellers and buyers are even | watch, don't buy |
| **2. Advance** | weekly close above the base on big volume; price above a rising 30-week SMA | buyers win; a new uptrend starts | **buy the breakout, hold** |
| **3. Top** | price swings sideways, crosses the flattening 30-week SMA | buyers and sellers even again, near the high | sell (the exit rule does it) |
| **4. Decline** | price below a falling 30-week SMA | sellers win | never hold, never buy |

The 30-week SMA is the line that separates the stages: above it and rising is Stage 2, below it and falling is
Stage 4. The breakout volume shows that big buyers are behind the move, not a quiet drift.

## The rules (as the scanner checks them)

All four on the same **weekly** candle (Monday to Friday); only the first such week counts, the next week in a row is
not a new signal.

| Part | Rule | Source |
|---|---|---|
| Breakout | the week **closes above the highest high of the previous 26 weeks** (the base) | Weinstein (breakout above the base's resistance); **26 weeks is our choice**: he judges the base on the chart |
| Above the average | the close is **above the 30-week SMA** | Weinstein |
| Average not falling | this week's 30-week SMA **is at least as high as last week's** | Weinstein (flat or rising) |
| Volume | the week's volume is **at least 2x the average of the previous 4 weeks** | Weinstein (about 2x, as sources quote him; some say 1.5x); **the 4-week average is our choice** |

What the book also asks and the test leaves out: relative strength against the market improving, little overhead
resistance just above the breakout, and the market and the stock's industry group also in Stage 2.

## The trade

| Step | Rule |
|---|---|
| **Signal** | the **breakout week** (its last trading day) |
| **Entry** | buy-stop at the breakout week's **close**, live the next 2 days (cancelled if the stop breaks first) |
| **Stop** | the **lowest low of the previous 8 weeks**, not raised later (**our choice**; Weinstein: below the base or the last significant low) |
| **Exit** | the next open after a **weekly close below the 30-week SMA** (Weinstein) |
| **Size** | risk a small fixed share of the account per trade (e.g. 0.5%) |

**Warning: the stop is far.** The typical stop is 23-26% below the buy price (the cup's candle-low stop is about 5%).
With 0.5% risk a trade this means small positions, and it breaks the project's candle-low stop rule. Confirm the
stop from the book before trading it.

## Stages

| What you see now | What to do |
|---|---|
| Stage 1 base, 30-week SMA flattening | watchlist: note the base high |
| Weekly close above the base high, volume 2x, SMA flat or up | buy-stop at that close for the next 2 days, stop at the 8-week low |
| In the trade, price above the 30-week SMA | hold; ignore daily noise |
| A weekly close below the 30-week SMA | sell at the next open |

## What our backtest showed (costs included)

Exit: weekly close below the 30-week SMA; ₹10 lakh, 0.5% risk a trade, at most 8% of the account in one stock.

| | NSE top 1000 by value traded (point in time) | Today's 499 stocks (survivors only) |
|---|---|---|
| Trades | 5,962 | 2,852 |
| Win rate | 43% | 49% |
| Average gain per trade | **+16.7%** | +27.1% |
| Typical stop distance | 26% | 23.5% |
| Gains / losses | 3.00 | 5.06 |
| ₹10 lakh, 2011-2026 | **₹1.20 Cr, 16.4% a year, worst drawdown -24%** | ₹3.31 Cr, 23.8% a year, DD -17.5% |
| Last 5 years | 14.0% a year, DD -17%, every year positive | 22.6% a year, DD -12.7% |

The point-in-time top 1000 is the fair test: the 499 list holds only stocks that survived and grew. On the same top
1000, Darvas made 4.6% a year, Turtle System 2 4.0%, O'Neil's cup 2-3% and our cup mix 7.8%. Details:
`docs/research/author_strategies.md`.

Best trades: APARINDS 2022 (+877%), EICHERMOT 2013 (+418%), CDSL 2020 (+306%), TRENT 2023 (+242%). Losers are
large in % because the stop is far: ICICIBANK Dec 2019 gapped through its stop in the COVID fall (-22%).

## Checklist and common mistakes

1. Weekly chart: did the week **close** above the 26-week high (not just trade above it)?
2. Is the close above the 30-week SMA, and is the SMA flat or rising (not falling)?
3. Is the week's volume at least 2x the average of the 4 weeks before?
4. Where is the 8-week low? That is your stop: size the position from it.
5. Then check only the weekly close against the 30-week SMA, once a week.

Mistakes: buying in Stage 1 before the breakout; buying a breakout under a falling 30-week SMA (a Stage 4 bounce);
selling on a daily dip while the weekly close is still above the SMA; taking a full-size position with a 25% stop.
