# Minervini VCP (volatility contraction pattern): his rules only

From **Mark Minervini** (*Trade Like a Stock Market Wizard*, *Think & Trade Like a Champion*). Before a strong stock
breaks out, its pullbacks get **smaller and quieter** as sellers run out, and the price coils tighter until it breaks
out.

**Agreed 2026-12-31:** we use only Minervini's rules. Where he gives no clear rule, we leave it out.

| Where | What |
|---|---|
| Rules (code) | `niftyta.patterns.minervini.vcp_checks` (each rule pass/fail), `vcp_setup`, `vcp_setups` |
| Scanner | `scripts/vcp_scan.py` (today's setups and breakouts) |
| One day, every rule | `scripts/vcp_scan.py --explain SYMBOL:YYYY-MM-DD [--png file.png]` |
| Real examples | `scripts/vcp_scan.py --examples [--bucket] [--per 3]` (passes and one-rule near misses) |
| Backtest | `scripts/vcp_scan.py --backtest` (also rewrites the occurrence list below) |
| **Every VCP ever found** | **`docs/strategies/vcp_occurrences.csv`** (section 7): look here first, no need to rescan |
| Strategy Tester | "Minervini VCP" (same code, the next day's price is never used for the signal) |

## 1. Words used

| Word | Meaning |
|---|---|
| **Base** | the sideways area the stock builds after a run up. It starts at the **base top** = the highest high of the last 130 trading days (~6 months) |
| **Swing high / low** | a high (low) higher (lower) than the 3 days before and the 3 days after. A swing is only known 3 days later, so on any day only swings at least 3 days old are used |
| **Contraction (C1, C2, ...)** | one pullback: from a swing high down to the next swing low, in %. Several highs in a row (no low between) count as one: the highest. Several lows in a row: the lowest |
| **Pivot** | the high where the last contraction started (if the price has gone above it since, that higher high): the **buy-stop** level |
| **Stop** | the lowest low since the last contraction started |
| **Setup day** | the day whose close is checked; the order is for the **next** day |
| **Breakout day** | the next day, if its high goes above the pivot (the order fills) |

## 2. The rules (all must pass on the setup day's close)

| # | Rule | Exact test | Why (Minervini) |
|---|---|---|---|
| 1 | **Trend template** | all 8 conditions of section 3 | only leaders in a stage 2 uptrend |
| 2 | **At least 2 contractions** | count >= 2 | one pullback is not a contraction pattern |
| 3 | **Each contraction smaller than the one before** | C1 > C2 > C3 ... (strictly) | volatility contracts from left to right |
| 4 | **Highs flat or lower** | every contraction's high (and the pivot) at most 2% above the previous high | the pattern coils under the same ceiling; rising highs are a staircase, **not a VCP** |
| 5 | **First contraction at most 35%** | C1 <= 35% | deeper bases are damaged |
| 6 | **Last contraction at most 10%** | last C <= 10% | the tightest area, the "line of least resistance" |
| 7 | **Volume dries up** | average volume since the last contraction started < 50-day average volume | sellers are gone |
| 8 | **Price still inside the base** | last contraction's low < close <= pivot | not yet broken out, not broken down |
| 9 | **Risk at most 10%** | (pivot - stop) / pivot <= 10% | he never risks more than 10% |

Not used, because Minervini gives no single clear number: a breakout-volume threshold, base length limits, "each
contraction about half the one before", a fixed exit.

## 3. The trend template (rule 1)

| # | Condition |
|---|---|
| 1 | close above the 150-day and 200-day SMA |
| 2 | 150-day SMA above the 200-day |
| 3 | 200-day SMA rising (above its value 21 trading days ago) |
| 4 | 50-day SMA above the 150- and 200-day |
| 5 | close above the 50-day SMA |
| 6 | close at least 30% above the 52-week low |
| 7 | close within 25% of the 52-week high |
| 8 | relative strength rank >= 70: the 12-month return beats 70% of all stored stocks that day |

## 4. The trade

| Step | Rule |
|---|---|
| Order | after a setup day's close, a **buy-stop at the pivot** for the next day only (re-checked every day) |
| Fill | at the pivot, or at the open if the stock gaps above it |
| Skip | if the fill price makes the risk to the stop more than 10% (a big gap up) |
| Stop | the last contraction's low; out at the stop (or the open if it gaps below) |
| Exit | Minervini gives no fixed rule. Tested: a close below the **150-day SMA** (default) or the 50-day SMA, sold at the next open |

```
 base top ●                ●             ●        ● pivot ─ ─ ─ buy-stop here
           \   -22%       / \   -11%    / \ -5%  /
            \            /   \         /   \____/  ← tightest, volume dried up
             \          /     \_______/      ↑ stop: the last contraction's low
              \________/
   highs flat or lower ──────────────►   lows rising ──────────►
```

## 5. Pass examples (real, from our data)

Each picture: red lines = contractions with their depth, blue dotted = pivot (buy-stop), red dotted = stop, grey
dashed = setup day; the box lists every rule (green ✓ pass, red ✗ fail). Redraw any of them with `--explain`.

### APARINDS, setup 7 Jul 2022: passes, a big winner
`--explain APARINDS:2022-07-07`

![APARINDS pass](images/vcp_pass_APARINDS.png)

| Rule | Value | |
|---|---|---|
| Contractions | 15.0% > 9.7% (2) | ✓ smaller |
| Highs | 1,008.9 > 965.7 | ✓ lower |
| First / last | 15.0% / 9.7% | ✓ <= 35% / <= 10% |
| Volume | 0.53x the 50-day average | ✓ dried up |
| Pivot / stop / risk | 965.7 / 871.6 / 9.7% | ✓ |

Next day the high reached 1,019.1: bought at 965.7. With the 150-day SMA exit the trade made **+852%**.

### PVRINOX, setup 16 Dec 2026: passes, but stopped out
`--explain PVRINOX:2026-12-16`

![PVRINOX pass](images/vcp_pass_PVRINOX.png)

Contractions 6.9% > 4.9%, highs 1,747.0 > 1,718.7 > 1,725.1 (the pivot, within 2%), volume 0.64x, risk 5.3%.
Bought at 1,725.1 on 17 Dec; the stop (1,633.8) was hit within days. **Passing every rule is no guarantee**: about
70% of VCP trades lose, a few big winners pay for them (section 6).

## 6. Fail examples (real near misses: the next day crossed the pivot, but one rule failed)

| Rule failed | Stock, setup day | What failed | Picture |
|---|---|---|---|
| 1 Trend template | WHIRLPOOL, 14 Dec 2026 | a perfect-looking 17.4% > 12.8% > 9.9% > 3.7% with volume 0.22x, but not a leader: 150-day below the 200-day, 200-day falling, only 15% above the 52-week low, RS rank 27 | `images/vcp_fail_template_WHIRLPOOL.png` |
| 3 Each smaller | LENSKART, 29 Dec 2026 | 8.0% > 5.6% > **6.9%** > 5.5%: the third pullback was bigger than the second | `images/vcp_fail_smaller_LENSKART.png` |
| 4 Highs flat or lower | ACMESOLAR, 30 Nov 2026 | highs 476.9 > 432.0 > 424.4, then **435.8**: a new high 2.7% above the last one after the last contraction | `images/vcp_fail_highs_ACMESOLAR.png` |
| 5 First <= 35% | AVANTIFEED, 16 May 2025 | first pullback **37.6%** (also the last 10.9% and risk 10.9%) | `images/vcp_fail_first_AVANTIFEED.png` |
| 6 Last <= 10% | ADANIPOWER, 31 Jul 2024 | 28.6% > 14.5% > **13.2%**: never got tight (so the risk was 13.7% too) | `images/vcp_fail_last_ADANIPOWER.png` |
| 7 Volume dries up | PHOENIXLTD, 29 Dec 2026 | shape fine (15.1% > 7.8%, highs 2,564.7 > 2,348.1 > 2,385.0), but volume **1.26x** the average: no dry-up | `images/vcp_fail_volume_PHOENIXLTD.png` |
| 9 Risk <= 10% | ABDL, 29 Dec 2026 | 13.8% > 9.5%, volume 0.62x, but the stop is **10.6%** below the pivot | `images/vcp_fail_risk_ABDL.png` |

Rules 5 and 6 almost never fail alone: a deep last pullback also makes the risk above 10%. Rule 2 (one contraction
only) and rule 8 (price already above the pivot, or below the stop) are simply "no pattern yet".

### WHIRLPOOL: looks like a textbook VCP, fails the trend template
![WHIRLPOOL](images/vcp_fail_template_WHIRLPOOL.png)

### LENSKART: a pullback bigger than the one before
![LENSKART](images/vcp_fail_smaller_LENSKART.png)

### ACMESOLAR: a higher high after the last contraction
![ACMESOLAR](images/vcp_fail_highs_ACMESOLAR.png)

### AVANTIFEED: first pullback deeper than 35%
![AVANTIFEED](images/vcp_fail_first_AVANTIFEED.png)

### ADANIPOWER: the last pullback never got tight
![ADANIPOWER](images/vcp_fail_last_ADANIPOWER.png)

### PHOENIXLTD: right shape, but no volume dry-up
![PHOENIXLTD](images/vcp_fail_volume_PHOENIXLTD.png)

The weekly "staircase" we first drew for PHOENIXLTD (highs 2,059 > 1,990 > 2,167 > 2,348) fails rule 4; the daily
reading measured from the 2,564.7 base top has flat-or-lower highs but fails rule 7.

### ABDL: stop too far (10.6%)
![ABDL](images/vcp_fail_risk_ABDL.png)

## 7. Every VCP occurrence: `docs/strategies/vcp_occurrences.csv`

All **1,523 VCP breakouts** on the 499 stored stocks, 2011 to 30 Dec 2026 (356 stocks), written by
`scripts/vcp_scan.py --backtest`. Rerun only after new prices or a rule change.

| Column | Meaning |
|---|---|
| symbol, setup_day, breakout_day | the stock, the day the rules passed, the day the high crossed the pivot |
| pivot, bought, stop, risk_% | buy-stop, actual fill (gap = open), stop, risk from the fill |
| skipped_gap_over_10% | True: the gap made the risk above 10%, so no trade (29 cases) |
| contractions, n_contractions | depths, e.g. `15.0% > 9.7%`; count (2: 1,217, 3: 273, 4: 28, 5: 5) |
| last_vol_x | the last contraction's volume vs the 50-day average |
| stopped_on | the first day after the breakout the low touched the stop (empty: never) |
| max_gain_before_stop_% | the highest high before that day, % above the fill |
| sma150_close_exit_day, sma150_close_return_%, sma150_close_R | the trade with the 150-day exit, if it was taken (one position per stock: a breakout during an open trade is not taken) |
| sma50_close_... | the same with the 50-day exit |

Quick lookups (no rescan):
```
grep "^TRENT," docs/strategies/vcp_occurrences.csv
.venv/bin/python -c "import pandas as pd; o=pd.read_csv('docs/strategies/vcp_occurrences.csv'); print(o[o.breakout_day>='2026-12-01'])"
```

Breakouts per year (and the average trade with the 150-day exit):

| Year | 2011 | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 | 2026 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Breakouts | 41 | 105 | 78 | 68 | 75 | 85 | 134 | 51 | 80 | 82 | 99 | 93 | 153 | 121 | 132 | 126 |
| Avg trade % | -5.8 | 8.6 | 13.8 | 39.6 | -2.0 | 2.2 | 13.8 | -3.9 | 16.5 | 62.1 | 12.7 | 23.4 | 46.6 | 0.1 | -0.2 | 0.8 |

## 8. Backtest (499 stocks, 2011-2026, one position per stock, costs)

Run `docs/results/vcp_minervini_2026-12-31_0109` (strict rules: rising highs fail). Money:
`scripts/portfolio_sim.py --trades reports/vcp_backtest/trades.csv --combo vcp_m,<exit>,contraction --risk 0.005 --cap 0.08`.

| Exit | Trades | Win | Avg gain / trade | Avg R | Typical risk | PF | 2011-21 / 2022-26 | ₹10 L at 0.5% risk |
|---|---|---|---|---|---|---|---|---|
| **Close below 150-day SMA** | 841 | 29% | **+15.4%** | +2.14 | 6.9% | 4.34 | +15.1% / +15.8% | **₹2.35 Cr, 21.8% a year, drawdown -18.3%** |
| Close below 50-day SMA | 975 | 31% | +4.8% | +0.69 | 6.8% | 2.40 | +4.7% / +4.8% | ₹80 L, 13.9% a year, drawdown -13.7% |

- 75% of years positive with the 150-day exit (worst: 2011, -5.7% a trade). 2024-2026 were flat (~0% a trade).
- Only 43% of stocks were profitable; a few huge winners carry the total (BBOX 2019 +886%, APARINDS 2022 +852%,
  GVT&D 2023 +656%, TRIDENT 2020, LAURUSLABS 2020).
- Earlier run (`vcp_minervini_2026-12-31_0010`, rising highs skipped instead of failing): 1,002 trades, +15.9% a
  trade, ₹2.96 Cr. The older loose reading (close above the pivot, candle-low stop, no volume rule): +11.3%, ₹1.71 Cr.
- Caveat: today's stock list (survivorship): stocks that fell out of the list are missing.
