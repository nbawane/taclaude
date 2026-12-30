# Minervini VCP (volatility contraction pattern): his rules only

From **Mark Minervini** (*Trade Like a Stock Market Wizard*, *Think & Trade Like a Champion*). Before a strong stock
breaks out, its pullbacks get **smaller and quieter** as sellers run out, and the price coils tighter until it breaks
out. **Agreed 2026-12-31: we use only Minervini's rules; where he gives no clear rule, we leave it out.** Strategy
Tester: **Minervini VCP**. Scanner and backtest: `scripts/vcp_scan.py`. Code: `niftyta.patterns.minervini.vcp_setup`.

## 1. The trend template (only leaders)

| # | Condition |
|---|---|
| 1 | close above the 150-day and 200-day SMA |
| 2 | 150-day SMA above the 200-day |
| 3 | 200-day SMA rising for at least a month |
| 4 | 50-day SMA above the 150- and 200-day |
| 5 | close above the 50-day SMA |
| 6 | at least 30% above the 52-week low |
| 7 | within 25% of the 52-week high |
| 8 | relative strength rank >= 70 (12-month return beats 70% of all stored stocks) |

## 2. The pattern

The base starts at the highest high of the last ~6 months. Each pullback from a swing high to the next swing low is a
**contraction** (a "T").

| # | Rule | Check |
|---|---|---|
| 1 | at least **2 contractions** | count |
| 2 | each **smaller than the one before** (e.g. 22% -> 11% -> 5%) | depth |
| 3 | the **highs flat or lower**: no contraction starts above the base top, none more than 2% above the previous high. Rising highs = **not a VCP** | highs |
| 4 | first contraction at most **35%**, last (tightest) at most **10%** | depth |
| 5 | **volume dries up**: average volume in the last contraction below the 50-day average | volume |
| 6 | price still at or below the **pivot** = the high of the last contraction | price |

```
 base top ●                ●             ●        ● pivot ─ ─ ─ buy-stop here
           \   -22%       / \   -11%    / \ -5%  /
            \            /   \         /   \____/  ← tightest, volume dried up
             \          /     \_______/      ↑ stop: the last contraction's low
              \________/
   highs flat or lower ──────────────►   lows rising ──────────►
```

## 3. The trade

| Step | Rule |
|---|---|
| Entry | **buy-stop at the pivot**; filled at the pivot, or at the open if it gaps above |
| Stop | below the **last contraction's low** |
| Max risk | **10%** from the buy price; a setup (or a gap) with more risk is skipped |
| Exit | Minervini gives **no fixed rule** (he sells into strength or on weakness by judgement). The backtest tests a close below the 50-day SMA and the 150-day SMA as choices |

Not used (no clear number from Minervini): breakout volume thresholds, base length limits, "each about half".

## 4. Backtest

See section 5 (filled by `scripts/vcp_scan.py --backtest`; runs in `docs/results/vcp_minervini_*`).
