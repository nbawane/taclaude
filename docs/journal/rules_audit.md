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
| 29 | ICICIBANK, alert 18 Dec 2020, called entry 19 Dec | GFS 60 (advanced) | completed: Nov 58.9 ✗; **live: Dec forming 62.3** / 67.5 ✓ (from 2026-12-26 live counts, journal 30) | dip to 62.0, green, RSI up ✓ | 19 Dec is a Saturday: buy-stop above 497.05 from Mon 21 Dec, stop 488.33 (1.8%) | 20 Feb 2020 high 526.88 beyond the 3R line 523.24 (3.4) ✓ | **Valid under the live reading** (not valid under completed) |

## What this shows

- **P1 is in question.** It would have blocked the best trade so far (entry 8, +9.9R) and allowed a loser
  (entry 13). P1 is untested judgement; test it in the behaviour study before treating it as a hard rule.
- **The entry style was not consistent.** Entries 5, 8 and 9 were taken at the open or on an intraday break of the
  high; 13 and 14 on a close. R4 (close above the setup high) applies from entry 13 on.
