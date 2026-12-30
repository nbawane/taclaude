# GFS playbook: how to apply it (Vishal Malkan's rules)

Written 2026-12-25 with the user: the aim is to master GFS as Malkan teaches it, not to invent variants. Sources:
`gfs_spec.md` (lesson video), `docs/research/malkan_gfs_entry_exit.md`, `docs/research/malkan_advanced_gfs.md`.
Anything not from Malkan is marked **(ours)**.

## 1. The setups

| Setup | Monthly RSI | Weekly RSI | Daily RSI | Alert candle |
|---|---|---|---|---|
| **GFS** (basic) | above 60 | above 60 | pulls back to 38–43 and holds | first green candle at the turn |
| **Advanced GFS** | above 60 | above 60 | pulls back to about 60 and holds | first green candle at the turn |
| **Add-on / re-entry** | above 60 | above 60 | rested at 60 (a red candle there), then crosses 60 again | the candle that crosses back |

Not a GFS setup: daily RSI crossing 60 straight from the 40–60 range; daily below 40 (closing under it); monthly
or weekly below 60.

**Words we use:** the **alert candle** is the first green candle with daily RSI turning up (close above the previous
close) once all conditions are met. The **confirmation** is a later day that trades above the alert candle's high:
that is the entry. Example (journal 19–21): alert 11 Mar 2019 (H 362.04), confirmation and entry 12 Mar.

## 2. Every evening (after the close): the checklist

1. **Monthly RSI above 60?** Read it **live**: the month still forming, as at today's close (Malkan reads live
   charts; decided 2026-12-26, journal 30). No → stop. Only just above (60–62) → **weaker**: a forming month can slip
   back under 60 by its close, so be stricter on everything else.
2. **Weekly RSI above 60?** Live too: the week still forming (on a Friday that is the completed week). No → stop.
   60–62 → weaker, as above.
3. **Daily RSI near 40 or near 60, holding?** It touched the level and did not close below it. **GFS 40: the lowest close is 38–43** (decided by the user
   2026-12-28; run `gfs_video_2026-12-28_2350`: 463 trades, +0.32R, PF 1.54, against 702 trades, +0.29R, PF 1.45 for
   38–45). **GFS 60 under the GFS 40 rules (trail from +1R, 1:2.5, re-alerts) does not work:** 340 trades, +0.02R,
   PF 1.08, −54R without the best 5 (run `_2353`/`_2352`); it stays on its own rules (1:3, "High in the way") and is
   not part of the tested system.
4. **Today a green candle with RSI turning up?** That is the alert candle.
5. **Mark three prices:**
   - Entry = alert candle high (a little above it)
   - Stop = alert candle low
   - Target = RSI 60 point = the recent swing high (for advanced GFS: the recent high). The grey **Highs** lines on
     the daily chart mark them. **GFS 40 (decided 2026-12-28):** this "target" is only used for the reward check in
     step 6; the trade itself has **no target**: 3-candle trail from +1R (see "Managing the trade").
   - **No high above at all (a new high)?** → no target: follow "New-high trades" below instead of steps 6 and 3.
6. **Reward ÷ risk = (target − entry) ÷ (entry − stop). At least 3 (GFS 40: at least 2.5)?** No → skip, however
   good it looks. **GFS 40 lowered to 1:2.5 on 2026-12-28** with the trail-from-+1R exit (453 stocks, re-alerts on,
   costs, one position at a time):

   | Exit, minimum reward | Trades | Win rate | Avg R | Total R | Without best 5 | PF |
   |---|---|---|---|---|---|---|
   | Book at the swing high, 1:3 (old) | 373 | 32% | +0.23 | +85 | +23 | 1.29 |
   | Trail from +1R, 1:3 | 373 | 36% | +0.29 | +108 | +35 | 1.44 |
   | **Trail from +1R, 1:2.5 (now)** | 535 | 38% | **+0.31** | +164 | +85 | 1.39 |
   | Trail from +1R, 1:2 | 752 | 38% | +0.24 | +181 | +102 | 1.33 |
   | Trail from +1R, 1:1.5 | 1021 | 39% | +0.23 | +232 | +152 | 1.36 |
   | Trail from +1R, no check | 1672 | 43% | +0.20 | +334 | +253 | 1.31 |

   Lower checks add trades and total R but each trade earns less; 2.5 gives the best average. Advanced GFS (60)
   keeps 1:3 until it is tested the same way.
   Quick way, the **3R line**: 3R line = entry + 3 × (entry − stop). Any earlier high between the entry and the 3R line
   → skip (advanced GFS: see "High in the way", tracked both ways). Clear space up to it → take. With the 📐 Position
   tool: click the alert candle (its target starts at 3R) and look inside the green box for a grey Highs line.
   **GFS 40 exception (decided 2026-12-27, journal 34):** if the high where the pullback started gives at least 1:3
   but a lower high sits inside the 3R line, **take it with a warning**: stop at the alert low, no fixed target,
   3-candle trail from +1R (as new-high trades). The tool marks these signals orange "GFS 40 ⚠" and names the high.
7. **Size:** shares = (capital × risk %) ÷ (entry − stop). Risk per trade **1% (ours)**, so ten losses in a row
   cost about 10%.
8. **Check events:** results, budget, election, RBI or Fed in the next days? Smaller size or skip.
9. Place a **buy-stop order at the entry**, with the stop-loss attached. Valid 2 days; cancel if the alert candle's
   low breaks first **(ours: 2 days)**.
10. **Re-alert (GFS 40, decided 2026-12-28, journals 35 and 49):** if that order dies (cancelled because the alert
    low broke first, expired unfilled, or stopped out) and the pullback is still alive (daily RSI never closed below
    38 and has not gone back above 60), the **next green candle with RSI up** is a new alert. Monthly and weekly must
    be above 60 that day. New levels from the new candle (entry its high, stop its low), and steps 5–9 again,
    including the 1:3 / warning check. The tool marks it "GFS 40 re-alert" (setting *Value buy: re-alerts in the
    same pullback*, on). Backtest of 453 stocks (run `gfs_video_2026-12-28_2330` against `_2026-12-26_1808`): 373
    trades instead of 197, average +0.23R instead of +0.18R, total +85R instead of +34R, profit factor 1.29
    instead of 1.33.

## 3. Managing the trade

| Situation | Action |
|---|---|
| Price hits the stop | Exit. No widening, no averaging down. A new GFS signal later = new trade. |
| New-high trade (no high above) | Stop, no target, trailing stop from +1R: see "New-high trades" below. |
| 5–6 daily candles and nothing happens | Time stop: exit. |
| Price reaches the target (RSI 60, swing high) | **GFS 40: no booking**: the 3-candle trail from +1R manages it (2026-12-28). Advanced GFS: book at least half there **(half: ours; Malkan books 35–50% in his divergence lesson)**. |
| GFS 40: price reaches +1R (entry + risk) | From that close, stop under the lowest low of the last 3 candles; raise only. |
| RSI goes past 60 | Trail the rest under the lowest low of the last 3 candles (3–5 allowed; pick one and keep it). |
| Trade +5% in profit (stocks) | Switch to a 2- or 3-day-low trailing stop even before RSI 60. |
| RSI rests at 60 with a red candle, then crosses 60 again | Re-entry / add-on (advanced). |
| Big event ahead with a large open position | Reduce or exit. |

Pick one trailing rule (3-candle low) and use only that until you have 30 trades with it. Changing rules
trade by trade is the most common way to never learn a strategy.

## New-high trades: stop, no target, trailing stop (decided 2026-12-26 with the user)

A **new-high trade** is one where there is no earlier high above the entry (the alert candle is at or above the
highest high so far, or price has just broken above it). No target can be set, so:

1. **Entry:** buy-stop above the alert candle's high, as usual.
2. **First stop:** the alert candle's low. Hit before +1R → exit, −1R.
3. **Once the trade has reached +1R** (a high at or above entry + risk), the stop becomes a **trailing stop under the
   lowest low of the last 3 completed candles**, only ever raised.
4. **No target, no 1:3 check.** Instead: **risk ≤ 5% of the price** (ours). Stay in until the trailing stop is hit.

Why the trail starts at +1R and not on the entry day (replaces the journal-16 version): on the 8 practice stocks
(2018–2026, entry above the previous year's high, 87 trades, costs not included), trailing from +1R made 52% winners
and +0.24R per trade; trailing from the entry day 31% and +0.11R. Today's Nifty 50 names, so flattered by
survivorship.

Also applies to the **breakout entry** in "High in the way" once it fills (it is then at a new high).

## 4. Practice plan

| Stage | What | Done when |
|---|---|---|
| A. Recognise | Bar replay on NIFTY1!, Nifty Bank and 5 liquid stocks. Each evening of the replay run the checklist and say "GFS / advanced / none, and why". I check every call against this playbook. | 50 calls, 90% match the rules |
| B. Execute | Same replay, but write entry, stop, target (or the +1R level for a new-high trade), R:R and size before moving forward; manage exits by section 3. | 30 replay trades, every one with all prices written before the entry |
| C. Paper | Live market, scanner each evening, orders on paper. | 2–3 months, 20+ trades |
| D. Small real | Real money at 0.25–0.5% risk per trade. Raise only after 30 real trades. | — |

Measure yourself on **rule-following**, not profit: a stopped-out trade that followed the rules is a good trade.
Keep the journal (`docs/journal/`) and compare your average R with what Malkan says to expect (about 1 win in 2 at
1:3, or even 1 in 3).

## Setups at a new high: how the rule came about

The current rule is "New-high trades" above; this is the record of the first version.

When the alert candle is at or above the old high, there is no chart high above to use as the target, so the 1:3
check cannot be done as written (first case: journal 16, ICICIBANK 13 Nov 2018).

**Rule (B, the user's decision after journal 16): take it, with no fixed target, and trail the stop under the lowest
low of the last 3 candles from the entry day.** The trail, not the first stop, limits the loss. Instead of 1:3: no
resistance within 3× the risk above the entry, and risk ≤ 5% of the price (provisional, ours).

Still tracked against A (skip such setups), to confirm with success rates: tag every such call "new high" in the
journal and add a row here.

| Journal | Stock, alert | A | B |
|---|---|---|---|
| 16 | ICICIBANK, 13 Nov 2018 | skip (0R) | out 19 Nov, −0.22R (held to the first stop: −1R) |
| 25 | ICICIBANK, 6 Nov 2019 (entry 8 Nov 464.11) | skip (0R) | open on 18 Nov, trail 463.53, +0.75R so far |

## High in the way (advanced GFS): both cases tracked (decided 2026-12-26 with the user)

Advanced GFS has a shallow pullback, so an earlier high almost always sits inside the 3R line and the 1:3 rule skips
nearly every setup (journals 15, 19, 21, 23, 24, 25). Malkan gives no target rule for advanced GFS. Until the numbers
decide, every such call is logged with both outcomes:

- **Skip:** the 1:3 rule as written (0R).
- **Breakout entry (ours):** buy-stop just above the high that is in the way; stop stays at the alert low; risk
  ≤ 5% of the price; the order lives 5 trading days and is cancelled if the alert low breaks first. Once filled it is
  a new-high trade: no fixed target, 3-candle trail from +1R (the table below was worked out with the earlier
  trail-from-entry version).

GFS 40 checks 1:2.5 to the swing high where the pullback started (its deep pullback leaves room) and always uses
the trail from +1R (2026-12-28); a lower high inside the line is only a warning (step 6).

| Journal | Alert | High in the way | Skip | Breakout entry |
|---|---|---|---|---|
| 15 | ICICIBANK 6 Nov 2018 | 348.33 | 0R | in 14 Nov 349.22 (risk 4.8%), out 19 Nov 345.68: −0.21R |
| 19, 21 | ICICIBANK 11 Mar 2019 | 366.97 | 0R | in 12 Mar 366.98 (3.5%), out 22 Mar 375.24: +0.64R |
| 23 | ICICIBANK 30 May 2019 | 420.21 | 0R (taken as called: −1R) | cancelled: alert low broke 31 May, 0R |
| 24 | ICICIBANK 25 Jun 2019 | 420.21 | 0R | in 26 Jun 420.22 (3.3%), out 2 Jul 414.85: −0.38R |
| 25 | ICICIBANK 4 Nov 2019 | 462.29 | 0R (taken as called 5 Nov 452.98 with the trail from +1R: +3.76R) | in 6 Nov 462.30 (3.9%), out 3 Dec 486.50 by the trail from +1R: +1.33R |
| 32 | ICICIBANK 5 Jan 2021 (dip to 62.3 on 1 Jan; 4 Jan red) | 526.88 / 528.18 / 529.62 (the top) | 0R (R:R 0.55) | not allowed: buy-stop above the top 529.62 with stop 501.61 = risk 5.3% > 5%. The user's 525 is below the cluster |
| 39 | ICICIBANK 31 May 2021 (dip to 60.6 on 28 May) | 651.61 (the top, 16 Feb) | 0R (R:R 0.68) | not allowed: buy-stop above 651.61 with stop 617.42 = risk 5.2% > 5% |

## 5. What changes from how we have been replaying

| Before | From now (Malkan) |
|---|---|
| Entry on a **close** above the setup high | **Buy-stop** above the alert candle high (fills during the day) |
| Breakout when RSI crosses 60 from below | Not a setup. Only a re-cross after resting at 60 |
| Exit when daily RSI closes below 55 | Target at RSI 60 / swing high, then 3-candle trail; new-high trades: no target, trail from +1R |
| No R:R check | Skip below 1:3 (new-high trades: risk ≤ 5% instead) |
| Weekly hugging 60 (precaution P1) | Not Malkan's; keep it only as a note in the journal |
| Monthly and weekly RSI from the last **completed** candles | **Live**: the candles still forming, as at the day's close (60–62 = weaker). Both tracked: all stocks, video rules, completed 299 trades +0.04R PF 1.16 vs live 197 trades +0.18R PF 1.33 (runs gfs_video_2026-12-26_1807 / _1808) |

## 6. RSI divergence: what it is worth (tested 2026-12-30; not a GFS rule)
Contra setups are for later; this records what the data says, so a divergence on the chart is read correctly.
Rules = the chart's Divergence button: RSI 14, swings with 5 candles each side (weekly: 3), the two swings at most
10 candles apart, bearish needs the first RSI high >= 60, bullish the first RSI low <= 40. Counted from the day the
divergence first becomes visible (5 candles after the second swing; weekly 3). "Worked" = price moved 5% or 10% the
other way before breaking the divergence's own top/bottom, within 60 days (weekly: 12 weeks).
Script: `scripts/divergence_study.py` (list of every signal: `--list`).

205 bucket stocks, 2010-2026:

| Chart | Divergence | Signals | Reached 5% | Reached 10% | Top/bottom broken later | Median move from visible day |
|---|---|---|---|---|---|---|
| daily | bearish | 2227 | 46% | 29% | 75% | 4.2% |
| daily | bullish | 1432 | 57% | 41% | 66% | 7.1% |
| weekly | bearish | 1383 | 56% | 35% | 60% | 6.2% |
| **weekly** | **bullish** | 559 | **65%** | **50%** | **44%** | **10.1%** |

Indices, 2016-2026 (too few to trust): Nifty 50 daily 8 divergences, none reached 10% (bullish: none reached 5%);
Nifty Bank daily 13, 6 reached 5%, 1 reached 10%; weekly divergences on Nifty 50 / Bank / 500: 9 of 16 reached 5%,
6 reached 10%.

**How to read a divergence**
- Weekly beats daily; bullish beats bearish. A weekly bullish divergence led to a 10% rise half the time.
- A daily bearish divergence in an uptrend is mostly a pause: 3 in 4 tops were exceeded within 60 days. Do not exit a
  GFS trade on it alone; the trade's own stop and exit decide.
- By the time a divergence is visible, much of the move from the swing is gone (median 15-30% from the swing, 4-10%
  from the visible day).
- Not yet compared with random days (stocks often move 5-10% in 60 days anyway), so part of the rate may be normal
  movement.

## 7. All GFS variants (added 2026-12-30; in the Strategy tester under Entries)
Every variant: monthly and weekly condition true, daily RSI pulls back from 60, holds its level, then the
**confirmation candle** (green, daily RSI up); buy above its high for 2 days, cancelled if its low breaks first.
Rules in code: `src/niftyta/backtest/gfs_video.py` (`VARIANTS`, `variant_signals`), shared by the tester and
`scripts/trend_study.py`. In the tester pick the variant under **Entries**, then **Exit** (the stop is always the confirmation candle's low).

| Variant | Monthly | Weekly | Daily pullback holds | Reward check | Trades* | Avg R* | Stocks +* |
|---|---|---|---|---|---|---|---|
| GFS 40 (ours) | > 60 | > 60 | 38, low 38-43 | >= 2.5 | 325 | +1.24 | 49% |
| GFS 40 (Malkan) | > 60 | > 60 | 40, low 40-45 | >= 1:3 | - | - | - |
| **GFS 50** | > 60 | > 60 | 50, low 50-55 | none | 1580 | **+1.47** | 75% |
| GFS 50 wide | > 60 | > 60 | 50, low 50-60 | none | 2286 | +1.45 | 84% |
| GFS 60 (ours) | > 60 | > 60 | 57, low 57-63 | >= 2.5 | - | - | - |
| GFS 60 every signal | > 60 | > 60 | 57, low 57-63 | none | 2012 | +1.45 | 80% |
| GFS 60 (Malkan numbers) | > 60 | > 60 | 57, low 57-63 | >= 1:3 | - | - | - |
| GFS 40-60 one rule | > 60 | > 60 | 40, low 40-60 | none | 2540 | +1.37 | 86% |
| Monthly GFS | >= 60 | > 40 | 40, low 40-45 | none | 1671 | +0.93 | 69% |
| Monthly GFS wide | >= 60 | > 40 | 40, low 40-60 | none | 3878 | +0.96 | **88%** |

\* Research setting, to be rerun with the candle-low stop: 205 bucket stocks, 2010-2026, 8% stop, exit on a close below the 150-day SMA (round 9).
Best in money (₹10 L, 0.5% risk, max 8% per stock): GFS 50, 19.3% a year, drawdown -13%.
Why: the gaps between the old rules (43-57) left out pullbacks like LT 2 May 2014 (low 45.9), caught only by the
40-60 and monthly variants. **Stop (decided 2026-12-30 with the user): always just below the confirmation candle's low**, for every
variant. No 8% / 5% stops (too much risk). Exit candidates: close below
the 150-day SMA or daily RSI < 40; the 3-candle trail was weakest for every variant. The table above used the 8%
stop only as a research setting.
