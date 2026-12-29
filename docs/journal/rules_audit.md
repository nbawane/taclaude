# Replay trades checked against the rules

Every trade call in [`journal.csv`](journal.csv) is checked against the rules agreed so far. Update this when a rule
changes or a new trade is called. Checked 2026-12-24.

## The rules as they stand

| # | Rule | Source |
|---|---|---|
| R1 | Monthly RSI of the last completed month > 60 | GFS spec |
| R2 | Weekly RSI of the last completed week > 60, and **not hugging 60**: two weekly closes in a row above 60, or one at 63 or more | GFS spec + precaution P1 |
| R3 | Daily trigger, one of: value buy (pullback to 40, floor 38, or the 40 cross), GFS 60 (dip held 57–63, green candle with RSI up), breakout (daily RSI ≥ 60 on a green candle) | GFS spec, user |
| R4 | Setup candle = the first close where R1–R3 all pass. Enter on a later **close above the setup candle's high** | user, 2026-12-24 |
| R5 | First stop = the setup candle's low | user |
| R6 | Exit = daily RSI closes below 55 | user, entry 8 |

Open: how many days the setup stays valid; whether a swing-high break is also required; whether "close below the
starting candle" means its close or its low.

## Audit

| Entry | Trade | R1 monthly | R2 weekly (P1) | R3 daily | R4 entry style | Verdict | Result |
|---|---|---|---|---|---|---|---|
| 5 | Nifty Bank, 27 Jul 2018 | 70 ✓ | 61.42, 60.66 ✓ (two in a row, but inside the P1 hugging period) | breakout, swing high broken ✓ | at the open, not on a close | **Valid, borderline** | +1.05R by RSI < 55 |
| 8 | Nifty Bank, 11 Mar 2019 | 62.75 ✓ | **61.00 after 54.20 ✗** (one week, below 63) | breakout, range high broken ✓ | buy stop above the 8 Mar high (filled at the open), not on a close | **Not valid by P1** | +9.9R |
| 9 | Nifty Bank, 15 Apr 2019 | 71.4 ✓ | 70.05 ✓ | GFS 60, dip to 57.89 ✓ | buy stop above the 12 Apr high, not on a close | **Valid** | −1R |
| 13 | NIFTY1!, 27 May 2019 | 68.18 ✓ | 63.40 after 54.81 ✓ (one at 63+) | breakout ✓ (below the 23 May high 12,070) | close above the 24 May high ✓ | **Valid** | −0.33R |
| 14 | NIFTY1!, 4 Nov 2019 | 64.03 ✓ | **61.47 after 56.16 ✗** | breakout, RSI 71.9 stretched ✓ | close above the 1 Nov high ✓ | **Not valid by P1** | open |

## From 2026-12-25: checked against the playbook (Malkan's rules)

Rules: [`../strategies/gfs_playbook.md`](../strategies/gfs_playbook.md) section 2.

| Entry | Trade | Setup type | Monthly / weekly | Daily | Entry and stop | R:R ≥ 3 | Verdict |
|---|---|---|---|---|---|---|---|
| 15 | ICICIBANK, 6 Nov 2018 | GFS 60 (advanced), borderline: daily had crossed 60 straight from 48.6 a week earlier | 64.4 / 64.4 ✓ (both just turned on) | dip to 62.0, green with RSI up ✓ | called 336 / 331; should be buy-stop above 342.81, stop 332.62 ✗ | 0.54 to the Jan 2018 high 348.33 ✗ | **Not valid: skip (R:R)** |
| 16 | ICICIBANK, alert 13 Nov 2018, entry 14 Nov | GFS 60 (advanced), **new high** | 64.4 / 65.0 ✓ | dip to 61.4, green, RSI up ✓ | entry day ✓; fill 349.22 at the gap open (called 347); stop 332.76 ✓ | no high above (new-high rule) | **Valid**; −1R held to stop (trail rule: −0.22R) |
| 17 | ICICIBANK, alert 12 Dec 2018, called 17 Dec | GFS 40 (value) | 64.4 / 60.3 ✓ | pullback to 43.5, held 40, green, RSI up ✓ | called 17 Dec 338 / 334; should be 13 Dec fill 337.64 at the open, stop 324.73 ✗ | 1.92 to the 16 Nov high 359.07 ✗ | **Not valid: skip (R:R)**; near high above = skip, not trail |
| 19 | ICICIBANK, called 8 Mar (confirm) / 11 Mar (entry) 2019 | GFS 60 (advanced), alert 11 Mar | 61.8 / 61.0 ✓ only from 11 Mar (on 8 Mar weekly 54.8 ✗) | dip to 62.8, green, RSI up ✓ | called 358 on 11 Mar / 348; should be buy-stop above 362.04 on 12–13 Mar, stop 354.00 ✗ | 0.61 to the 9 Jan high 366.97 ✗ | **Not valid: skip (R:R)** |
| 21 | ICICIBANK, 11 Mar 2019 (again) | same as 19 | same | same | called 357 / 352 on the alert day ✗ | trail-only used with a high above ✗; 0.61 (2.0 even on the called prices) | **Not valid: skip (R:R)** |
| 23 | ICICIBANK, alert 30 May 2019, entry 31 May | GFS 60 (advanced) | 69.7 / 69.3 ✓ (weekly just crossed from 57.8) | dip to 61.3, green, RSI up ✓ | buy-stop 409.50, stop 401.46 ✓ **(first fully correct execution)** | 1.33 to the 28 May high 420.21 ✗ | **Skip (R:R)**; if taken −1R the same day |
| 24 | ICICIBANK, alert 25 Jun 2019, entry 26 Jun | GFS 60 (advanced) | 71.6 / 66.2 ✓ | dip to 59.8, green, RSI up ✓ | buy-stop 416.00, stop 406.24 ✓ | 3R line 445.28; 28 May high 420.21 in the way (0.43) ✗ | **Skip (R:R)** |
| 25 | ICICIBANK, alert 4 Nov 2019, entry 5 Nov | GFS 60 (advanced) | 72.2 / 61.7 ✓ | dip to 60.0, green, RSI up ✓ | 453 / 443 ✓ | target 483 = 3R, not a chart level ✗; 29 Oct high 462.29 inside the 3R line 479.74 (1.04) | **Skip (R:R)**; taken as called with the 3-candle trail from +1R: **closed 3 Dec 486.50, +3.76R** (journal 26). Breakout entry 6 Nov 462.30: +1.33R |
| 27 | ICICIBANK, alert 2 Jan 2020 | GFS 60 (advanced) | 78.9 / 75.2 ✓ | dip to 58.2, green, RSI up ✓ | plan: buy-stop 519.74, stop 513.93 ✓ | 30 Dec high 529.62 inside the 3R line (1.70) | high in the way; not filled 3 Jan |
| 28 | ICICIBANK, alert 23 Jan 2020, entry 24 Jan | **GFS 40** (value) | 78.9 / 67.4 ✓ | pullback to 42.9, held 40, green, RSI up ✓ | buy-stop 508.56 (filled 24 Jan), stop 495.90 ✓ | 9 Jan swing high 525.01 inside the 3R line 546.54 (1.30) ✗ | **Skip (R:R)** |
| 29 | ICICIBANK, alert 18 Dec 2020, called entry 19 Dec | GFS 60 (advanced) | completed: Nov 58.9 ✗; **live: Dec forming 62.3** / 67.5 ✓ (from 2026-12-26 live counts, journal 30) | dip to 62.0, green, RSI up ✓ | 19 Dec is a Saturday: buy-stop above 497.05 from Mon 21 Dec, stop 488.33 (1.8%) | 20 Feb 2020 high 526.88 beyond the 3R line 523.24 (3.4) ✓ | **Valid under the live reading** (not valid under completed); **not filled 21 Dec**: high 493.65 never reached 497.05, low 468.23 broke the stop level → cancelled, 0R |
| 32 | ICICIBANK, alert 5 Jan 2021 (called, then refrained) | GFS 60 (advanced); strictly no tool signal (4 Jan RSI 63.9 ended the dip) | live 63.7 / 69.7 ✓ | dip to 62.3 on 1 Jan; 4 Jan red; 5 Jan green, RSI up ✓ | buy-stop 517.87, stop 501.61 (3.1%) | 20 Feb 2020 high 526.88 inside the 3R line 566.65 (0.55) ✗ | **Skip (R:R)**, user refrained ✓. 525 re-entry is under the 526.88–529.62 cluster; breakout above 529.62 = risk 5.3% > 5% ✗ |
| 33 | ICICIBANK, called 2 Feb 2021 (then ditched) | none: straight cross 52.8 → 71.7 on the 1 Feb Budget gap | live 69.0 / 77.2 ✓ | no rest at 60, no pullback to 40 (low 45.7 on 27 Jan) ✗ | called 602 / 575: not rule levels | new high, no target (675 invented) | **Not a setup**; user ditched ✓ |
| 34 | ICICIBANK, alert 19 Mar 2021, entry from 22 Mar | **GFS 40** (value) | live 66.4 / 62.1 ✓ (weekly at the edge of weaker) | pullback to 40.1, held 40, green, RSI up ✓ | buy-stop 564.82, stop 546.69 (3.2%) ✓; called 564 / 546 ✓; 20 Mar is a Saturday | 12 Mar high 611.91 inside the 3R line 619.21 (2.6) ⚠; 3.15 to the pullback start 621.88 ✓ | **Take with the warning (rule from 2026-12-27)**: trailing stop from +1R, no fixed target; **not filled 22 Mar** (low broke first), 0R |
| 37 | ICICIBANK, alert 25 Mar 2021 (called entry 566 / 534 / 632) | GFS 40 re-alert ⚠ | live 64.4 / 58.6 at the close of 25 Mar (weekly forming below 60!) | held the 38 floor (39.44), green, RSI up ✓ | should be buy-stop 555.32 (called 566 ✗), stop 534.32 ✓; filled 26 Mar at the 560.60 open | 611.91 inside the 3R line 618.32 (2.7); pullback top 621.88 (3.2) | **Not valid: weekly 58.6 < 60 (live)**; would be a warning trade under the completed reading; resistance zone 602–612 |
| 39 | ICICIBANK, alert 31 May 2021 (dip 28 May) | GFS 60 (advanced) | live 71.0 / 69.9 ✓ | dip to 60.6, green, RSI up ✓ | buy-stop 637.80, stop 617.42 (3.2%) ✓ (called 638 / 616) | top 651.61 inside the 3R line 698.94 (0.68) ✗; 705 not a level | **Skip (R:R)**, user skipped ✓; breakout version risk 5.2% > 5% |
| 35 | ICICIBANK, called 30 Mar 2021 at 565 / 550 / 600 | GFS 40 re-alert (same pullback; 19 Mar order already cancelled) | live 67.0 / 62.1 ✓ | lows 39.57 / 39.44 held the 38 floor; 30 Mar green, RSI up to 48.5 ✓ | called on the alert day at 565 ✗; should be buy-stop 568.84 from 31 Mar, stop 558.20 (1.9%) | 611.91 beyond the 3R line 600.76: 4.0 ✓ (called 600 / 550: 2.3) | **Not valid as called**; correct re-alert is valid (re-alerts not yet in the playbook) |
| 40 | ICICIBANK, alert 24 Jun 2021 (dip 23 Jun; called 611 / 586 / 3R) | GFS 40 (value) | live 67.0 / 64.1 ✓ (screen showed completed 71.0 / 63.4) | low 44.99, right at the 45 limit (not near 40 under Malkan's 39–42); green, RSI up ✓ | buy-stop 610.28 ✓ (called 611), stop 598.91 (1.9%); called 586 ✗ (not the alert low) | 16 Jun high 622.65 inside the 3R line 644.39 (1.09); pullback top 628.12 (4 Jun) gives 1.57 ✗, so not even a warning trade | **Skip (R:R)**, user skipped ✓; with stop 586 the 3R line 686 still has 622.65 / 628.12 / 637.80 / 651.61 inside |
| 41 | ICICIBANK, 2 Aug 2021 (called: buy 3 Aug on a close above 661.84) | none yet: GFS 60 dip still forming | live 69.8 / 70.6 ✓ | 67.2 → 63.01, RSI still falling, 2 Aug red ✗ (no alert); 63.01 just outside 57–63 | conditional plan: buy on the 3 Aug close if above 661.84. That close would make 3 Aug the alert; the playbook buys above the alert's high from the next day ✗ | 29 Jul top 666.12 (new ATH) 4 points above the entry (R:R ~0.4) ✗ | **Not a setup yet**; tradeable only as a new-high breakout: buy-stop above 666.12, stop at the alert low (~2%), trail from +1R |
| 43 | ICICIBANK, alert 3 Aug 2021 (condition from 2 Aug met: close 664.10 > 661.84) | GFS 60 at the edge: dip low 63.01 vs band 57–63 (tool: ✗) | live 70.5 / 72.3 ✓ | green, RSI up 63.01 → 66.53 ✓ | normal: buy-stop 665.55, stop 650.88 (2.2%) | 29 Jul top 666.12 0.57 above the entry (R:R 0.04) ✗ | **Only as the new-high breakout variant**: buy-stop above 666.12, stop 650.88 (2.3% < 5%), no target, trail from +1R; edge case, weaker. **Outcome (entry 44):** filled 4 Aug at the 667.57 gap open, +1R hit the same day; the 3-candle trail exits 11 Aug at 667.90 (+0.02R); the user kept the first stop and was stopped 20 Aug: −1.0R |
| 47 | ICICIBANK, alert 4 Oct 2021 (called 677 / 667 / 707) | **GFS 40** (value) | live 69.4 / 61.7 ✓ but weekly **weaker** (60.05 on 1 Oct, P2) | pullback 61.25 → 41.37, held 40; green, RSI up to 45.8 ✓ | buy-stop 676.56, stop 667.61 (1.3%) ✓ as called | target 707.39 (28 Sep top / ATH): 3.45 ✓; 703.88 and 706.43 just beyond the 3R line 703.41 | **Valid, take it** (weaker); exit at the target, a triple-high zone |
| 49 | ICICIBANK, re-alert 7 Oct 2021 (logged afterwards: "a good place to take a trade") | GFS 40 re-alert in the same pullback (no tool signal) | live 69.6 / 62.1 ✓ weaker | low 41.0 on 6 Oct; 7 Oct green, RSI up to 48.1 ✓ | buy-stop 678.10, stop 667.04 (1.6%) | pullback top 707.39: 2.65R; 703.9/706.4/707.4 inside the 3R line 711.28 ⚠ | **Not taken by the playbook** (re-alerts not a rule). Hindsight: filled 8 Oct 679.11; target +2.63R, 3-candle trail +7.36R (out 28 Oct). Evidence for the re-alert rule |

## What this shows

- **P1 is in question.** It would have blocked the best trade so far (entry 8, +9.9R) and allowed a loser
  (entry 13). P1 is untested judgement; test it in the behaviour study before treating it as a hard rule.
- **The entry style was not consistent.** Entries 5, 8 and 9 were taken at the open or on an intraday break of the
  high; 13 and 14 on a close. R4 (close above the setup high) applies from entry 13 on.
