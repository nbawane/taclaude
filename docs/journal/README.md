# Replay journal

Every doubt, assumption and trade decision made while replaying the charts, with a picture of the charts at that
moment. Pictures are redrawn from the stored data by `scripts/journal.py`, so they show the same replay day.
Precautions that come out of these entries go to `docs/strategies/gfs_scenarios.md`.

| id | logged | kind | symbol | strategy | replay_day | outcome |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-13 | doubt | NSE:NIFTY1! | gfs | 2019-03-26 |  |
| 2 | 2026-12-13 | doubt | Nifty Bank | gfs | 2018-08-31 |  |
| 3 | 2026-12-13 | doubt | Nifty Bank | gfs | 2018-06-28 |  |
| 4 | 2026-12-13 | assumption | Nifty Bank | gfs | 2018-07-24 |  |
| 5 | 2026-12-13 | trade | Nifty Bank | gfs | 2018-07-26 | Closed. Entry 27 Jul at the open 27,497.8, first stop 27,045. Peak 28,388.65 on 28 Aug (+3.2%, about +2R), then the September fall. Hold until weekly RSI < 60: sold 11 Sep at 27,295.2 (-0.74%, -0.45R). Daily RSI < 40: same. Daily RSI < 55: sold 27 Aug at 27,971.2 (+1.72%, +1.05R), the best here. 3/5-candle trail: out on 2 Aug near cost (-0.1%). Fixed 2R target: never reached, stopped 11 Sep at 27,045 (-1R). |
| 6 | 2026-12-13 | assumption | Nifty Bank | gfs | 2018-08-13 |  |
| 7 | 2026-12-13 | assumption | Nifty Bank | gfs | 2018-09-18 |  |
| 8 | 2026-12-13 | trade | Nifty Bank | gfs | 2019-03-11 | Exit plan: daily RSI < 55. Result: sold 23 Apr 2019 at 29,762.0, +9.9R (+6.90%), 28 days; the stop (27,645.40) was never touched. Other exits for comparison: 5-candle trail +10.9R (4 Apr), 3-candle trail +7.7R (25 Mar), weekly RSI < 60 or daily RSI < 40 +4.5R (14 May), 2R target +2R (12 Mar). Peak 31,783.6 on 31 May (+20R) came after every exit. |
| 9 | 2026-12-13 | trade | Nifty Bank | gfs | 2019-04-18 | Stopped out on 22 Apr 2019 at 29,707.00: -1R (-0.98%). 22 Apr gapped from 30,223 to open 30,282, then fell to 29,647.55, through the stop, as daily RSI dropped from 61.1 to 51.5. The trade had reached +2.3R (30,669.80 on 18 Apr). Other exits: 3- or 5-candle trail sold 22 Apr at 29,919.10 (-0.28R); a 2R target would have sold 16 Apr at 30,588.85 (+2R). After the stop, price chopped between 29,435 and 30,120 into early May. |
| 10 | 2026-12-13 | doubt | Nifty Bank | gfs | 2019-04-22 |  |
| 11 | 2026-12-13 | assumption | Nifty Bank | gfs | 2019-05-17 |  |
| 12 | 2026-12-24 | doubt | Nifty Bank | gfs | 2019-05-24 |  |
| 13 | 2026-12-24 | trade | NSE:NIFTY1! | gfs | 2019-06-03 | CLOSED 14 Jun 2019 at 11,838.05, -0.33R (-0.7%), by the plan (daily RSI close below 55, RSI 51.54). Best close +0.77R on 3 Jun; 6 Jun (55.25) and 12 Jun (55.53) came close to 55 but held. Other exits for the same trade: close below the setup candle's close 11,869.40 -> 29 May at 11,862.25, -0.23R; weekly RSI below 60 -> 28 Jun close 11,841.50, -0.32R; 3-candle trail (intraday, lowest low of last 3) -> 31 May at 11,836.30, -0.34R; 5-candle trail (intraday) -> 31 May at 11,833.15, -0.36R; 3- or 5-candle trail on a close below the trail low -> 17 Jun at 11,697.55, -0.92R; stop only at the 24 May low 11,678.10 -> 18 Jun, -1R (on a closing basis the first close below it is 8 Jul at 11,566.30, -1.46R). Afterwards July fell to about 11,030. Lesson: the trade never got going; a profit lock after about +0.5-0.75R is the only rule that would have kept a gain. Open question: 'close below the starting candle' = setup candle's close or its low? |
| 14 | 2026-12-24 | trade | NSE:NIFTY1! | gfs | 2019-11-04 |  |
| 15 | 2026-12-26 | trade | ICICIBANK | gfs | 2018-11-06 |  |
| 16 | 2026-12-26 | trade | ICICIBANK | gfs | 2018-11-14 | CLOSED 6 Dec 2018, stop hit: -1R (stop 332.76 or 331; 6 Dec low 328.51). Best point 16 Nov high 359.07 (+2.8%, never reached the +5% trail switch). Other exits: 3- or 5-candle trail from entry (option B) -> out 19 Nov at 345.68 = -0.22R; time stop 5 days (21 Nov close 341.33) -0.48R, 6 days -0.75R. Lesson: with no target, the trail is what limits the loss; holding to the first stop cost a full 1R. DECISION (user, 2026-12-26): for setups at a new high, follow the trailing stop instead of the full 1R: take the trade, no fixed target, 3-candle-low trail from the entry day (playbook, 'Setups at a new high'). Tagged: new high. |
| 17 | 2026-12-26 | trade | ICICIBANK | gfs | 2018-12-17 |  |
| 18 | 2026-12-26 | doubt | ICICIBANK | gfs | 2018-12-17 |  |
| 19 | 2026-12-26 | trade | ICICIBANK | gfs | 2019-03-11 | Skipped by the rules (R:R 0.61). What happened if taken (entry 12 Mar 362.04, stop 354.00): the stop was NOT hit; lowest low after entry 365.96 (25 Mar); 12 Mar high 372.18 already passed the Jan high 366.97 (target, +0.61R) and broke to a new high; then sideways 366-393 to end April. 3-candle trail: out 22 Mar 375.24 (+1.64R); 5-candle trail: out 25 Mar 371.18 (+1.14R); RSI<55: out 9 Apr 370.65 (+1.07R). Lesson: the 1:3 filter skips some winners; that is the price of avoiding many losers. |
| 20 | 2026-12-26 | doubt | ICICIBANK | gfs | 2019-03-11 |  |
| 21 | 2026-12-26 | trade | ICICIBANK | gfs | 2019-03-11 | Skipped by the rules (R:R 0.61). What happened if taken (entry 12 Mar 362.04, stop 354.00): the stop was NOT hit; lowest low after entry 365.96 (25 Mar); 12 Mar high 372.18 already passed the Jan high 366.97 (target, +0.61R) and broke to a new high; then sideways 366-393 to end April. 3-candle trail: out 22 Mar 375.24 (+1.64R); 5-candle trail: out 25 Mar 371.18 (+1.14R); RSI<55: out 9 Apr 370.65 (+1.07R). Lesson: the 1:3 filter skips some winners; that is the price of avoiding many losers. |
| 22 | 2026-12-26 | doubt | ICICIBANK | gfs | 2019-03-12 |  |
| 23 | 2026-12-26 | trade | ICICIBANK | gfs | 2019-05-31 | If taken: filled 31 May at 409.50, and 31 May itself fell to 396.39, through the stop 401.46: -1R the same day. The R:R filter would have kept you out. |
| 24 | 2026-12-26 | trade | ICICIBANK | gfs | 2019-06-25 |  |
| 25 | 2026-12-26 | trade | ICICIBANK | gfs | 2019-11-05 | As of 18 Nov 2019: the called trade (453/443/483) would have hit the 483 target on 15 Nov (high 488.85): +3R. The 1:3 skip missed it. The 3-candle trail from the 5 Nov entry would have exited 6 Nov at 447.80 (-0.52R): trail from entry is only for new-high trades. New-high trade from the 6 Nov alert: in at 464.11 on 8 Nov, trail at 463.53 on 18 Nov, still open (close 477.97, +0.75R). Tagged: new high. RULE (user, 2026-12-26): stop, no target, trailing stop from +1R applies ONLY to new-high trades. The 5 Nov entry was below the 29 Oct high 462.29, so it stays a normal trade -> skip by 1:3. The new-high trade is the breakout entry: in 6 Nov 462.30, stop 444.06 (risk 18.24), +1R 480.54 reached 15 Nov (high 488.85), trail from 18 Nov at 463.53 (above entry); close 18 Nov 477.97 = +0.86R open. CLOSED 3 Dec 2019 by the 3-candle trail (from +1R) at 486.50: 5 Nov entry 452.98 -> +3.76R in 19 days (max high 498.73 on 28 Nov); 6 Nov breakout entry 462.30 -> +1.33R in 18 days. Same exit, the lower entry earned 2.8x the R. |
| 26 | 2026-12-26 | trade | ICICIBANK | gfs | 2019-12-03 | CLOSED 3 Dec 2019 at 486.50, +3.76R (3-candle trail from +1R) |
| 27 | 2026-12-26 | trade | ICICIBANK | gfs | 2020-01-02 |  |
| 28 | 2026-12-26 | trade | ICICIBANK | gfs | 2020-01-24 | Skipped (correct). If taken: 27 Jan high 522.71 stopped just under the 9 Jan high 525.01 (resistance held), then 3 Feb gapped down to 483.39 (Budget day), below the stop 495.90: exit at the open 483.39 = -1.99R. The 1:3 check saved about 2R. |
| 29 | 2026-12-26 | trade | ICICIBANK | gfs | 2020-12-18 | Not filled, 0R. 21 Dec 2020 opened 493.55, high 493.65 (never above the 497.05 buy-stop), fell to 468.23 through the 488.33 alert low: order cancelled. A close-entry or entry at the open would have lost about -1R or more (the low gapped 2.3R below the stop). The buy-stop kept us out. |
| 30 | 2026-12-26 | doubt | ICICIBANK | gfs | 2020-12-18 |  |
| 31 | 2026-12-26 | doubt | ICICIBANK | gfs | 2020-12-29 |  |
| 32 | 2026-12-27 | trade | ICICIBANK | gfs | 2021-01-05 |  |
| 33 | 2026-12-27 | trade | ICICIBANK | gfs | 2021-02-02 |  |
| 34 | 2026-12-27 | trade | ICICIBANK | gfs | 2021-03-19 | Not filled, 0R. 22 Mar 2021: high 562.85 (below the 564.82 buy-stop), low 546.21 broke the 546.69 alert low first: order cancelled. |
| 35 | 2026-12-27 | trade | ICICIBANK | gfs | 2021-03-30 |  |
| 36 | 2026-12-27 | trade | ICICIBANK | gfs | 2021-03-23 | No entry, 0R (order cancelled 22 Mar). |
| 37 | 2026-12-27 | trade | ICICIBANK | gfs | 2021-03-25 |  |
| 38 | 2026-12-27 | precaution | ICICIBANK | gfs | 2021-03-30 |  |
| 39 | 2026-12-27 | trade | ICICIBANK | gfs | 2021-05-31 |  |
| 40 | 2026-12-28 | trade | ICICIBANK | gfs | 2021-06-24 |  |
| 41 | 2026-12-28 | trade | ICICIBANK | gfs | 2021-08-02 |  |
| 42 | 2026-12-28 | trade | ICICIBANK | gfs | 2021-08-02 |  |
| 43 | 2026-12-28 | trade | ICICIBANK | gfs | 2021-08-03 |  |
| 44 | 2026-12-28 | trade | ICICIBANK | gfs | 2021-08-03 | Filled 4 Aug at the 667.57 open (gap above 666.12), risk 16.69 (stop 650.88), +1R = 684.26 reached the same day (high 690.07, 1.35R). Playbook trail (stop under the lowest low of the last 3 candles, raised only, from +1R): 650.88 -> 666.80 (after 6 Aug) -> 667.90 (after 9 Aug); 11 Aug low 663.72 hits it: exit 667.90, +0.02R (breakeven). User held the original stop and was stopped 20 Aug (low 649.63 < 650.88): -1.0R. Lesson: once +1R is hit, start trailing; the trail turned a -1R loss into breakeven. |
| 45 | 2026-12-28 | trade | ICICIBANK | gfs | 2021-09-07 |  |
| 46 | 2026-12-28 | trade | ICICIBANK | gfs | 2021-09-08 | User skipped: '700 is very near' (the 2-6 Sep highs 700-704 and the 706.81 top inside the 3R line). Matches the playbook for the normal entry; the breakout variant above 706.81 was not taken. |
| 47 | 2026-12-28 | trade | ICICIBANK | gfs | 2021-10-04 | Not filled: 5 Oct high 672.38 < 676.56 and low 665.50 broke the 667.61 stop first, so the order was cancelled, 0R. 6 Oct the weekly (live) fell to 59.1 < 60 (P2 came true). |
| 48 | 2026-12-28 | doubt | ICICIBANK | gfs | 2021-10-28 |  |
| 49 | 2026-12-28 | trade | ICICIBANK | gfs | 2021-10-07 | Hindsight: filled 8 Oct at the 679.11 open (gap above 678.10), risk 12.07; the stop was never touched. With the 707.39 target: exit at the 18 Oct gap open 710.85, +2.63R. With the 3-candle trail from +1R (691.18, hit 11 Oct): held through the 25 Oct results gap, out 28 Oct at 767.99, +7.36R. |
| 50 | 2026-12-28 | trade | ICICIBANK | gfs | 2021-10-06 |  |
| 51 | 2026-12-28 | trade | ICICIBANK | gfs | 2021-10-07 | Backtested 2026-12-28 (run gfs_precaution_*, 453 stocks, each signal its own trade, R before costs): rr 2.5-3 with the weekly turning up from 58-62 = 112 trades, +0.19R avg, PF 1.36, -14.8R without the best 5: the weakest group. rr 2.5-3 without that weekly turn = 101 trades, +0.52R, PF 2.10. rr >= 3 = 466 trades, +0.40R. So the weekly-60 confluence does not help: not adopted. Side findings: rr 2.5-3 overall is profitable (+0.34R), and the trail from +1R beat the fixed target in every group. |
| 52 | 2026-12-29 | trade | ICICIBANK | gfs | 2022-08-30 |  |
| 53 | 2026-12-29 | trade | ICICIBANK | gfs | 2022-09-05 | Not filled: 6 Sep high 861.19 (0.77 short of 861.96), 7 Sep high 854.12; order expired, 0R. The tool's own backtest (normal entry, exit weekly RSI < 60) bought 6 Sep at 857.70 with stop 843.38, still open on 20 Sep. 8 Sep was a re-alert (buy above 871.69, stop 856.88), filled 9 Sep at the 880.74 gap open. |
| 54 | 2026-12-29 | doubt | ICICIBANK | gfs | 2026-11-20 |  |
| 55 | 2026-12-30 | doubt | TECHM | cup | 2026-12-30 |  |

### 1. Doubt: NSE:NIFTY1!, replay day 2019-03-26

Logged 2026-12-13, strategy `gfs`. Pointing at 2019-03-11.

**Note:** What happened here? Monthly RSI just above 60; the checklist shows weekly failing although the weekly chart shows 64.

**Discussion:** The weekly had only just turned bullish: the week to 15 Mar closed at RSI 64, but on 11 Mar the rules can only use the last completed week (to 8 Mar, 56.4). GFS conditions begin around 18 Mar; daily RSI had not pulled back, so no signal. The monthly was borderline (60.4).

![NSE:NIFTY1! 2019-03-26](images/001_NIFTY1_2019-03-26_doubt.png)

### 2. Doubt: Nifty Bank, replay day 2018-08-31

Logged 2026-12-13, strategy `gfs`. Pointing at 2018-03-28.

**Note:** What is happening here (28 Mar 2018)?

**Discussion:** Only the monthly was bullish (71.6). Weekly RSI 38.8 after the fall from 27,300 to 23,000, and the daily pullback broke 40 (low 29.5), so no GFS. From mid-May the weekly crossed 60 and the background came on in patches as weekly RSI flickered around 60; daily RSI never pulled back to 45, so no setup until 6 Sep 2018.

![Nifty Bank 2018-08-31](images/002_Nifty_Bank_2018-08-31_doubt.png)

### 3. Doubt: Nifty Bank, replay day 2018-06-28

Logged 2026-12-13, strategy `gfs`. Pointing at 2018-04-20.

**Note:** Weekly RSI keeps hugging 60. How am I supposed to behave in this scenario?

**Discussion:** The father is undecided: weekly RSI 56-62 for weeks while price moves sideways below the January high. Treat 55-62 as wait; count the weekly as bullish after two completed weeks above 60 or one at 63+; let price break the range; go smaller if trading at all. Saved as precaution P1 in docs/strategies/gfs_scenarios.md.

![Nifty Bank 2018-06-28](images/003_Nifty_Bank_2018-06-28_doubt.png)

### 4. Assumption: Nifty Bank, replay day 2018-07-24

Logged 2026-12-13, strategy `gfs`.

**Note:** Weekly RSI has taken support at 60. I will keep looking at the daily for the trend.

**Discussion:** Fair read: weekly RSI keeps returning to 60 (last completed 60.7, forming 61.5) and weekly lows are rising (25,900, 26,200, 26,600) under the January high near 27,600. Confirmation per P1: a second weekly close above 60 on Fri 27 Jul. Daily RSI 58 with pullback low 54.6: a pause, not a GFS pullback yet.

![Nifty Bank 2018-07-24](images/004_Nifty_Bank_2018-07-24_assumption.png)

### 5. Trade: Nifty Bank, replay day 2018-07-26

Logged 2026-12-13, strategy `gfs`.

**Note:** Daily is above 60 and one candle sustained. The previous swing high is also broken. I will take the trade next day (27 Jul).

**Discussion:** Context: monthly RSI 70, last completed weekly 60.7 with this week forming at 64.7 (a second weekly close above 60 would come on Fri 27 Jul, per P1). Daily: 26 Jul O 27,054.7 H 27,455.1 L 27,045.1 C 27,406.4, RSI 66.96, above the previous swing high of about 27,200. Type: advanced GFS (daily RSI through 60 in GFS conditions), as the user describes it; the pullback to 40 is the value buy. The lesson video (-2uZSqKKrFQ, checked in full to 14:31) teaches only the 40 entry and calls it 'basic GFS'; the source for the advanced rules is still to be added. Tracked separately from 40 entries. The January 2018 high near 27,600 is just above. Still to decide: entry (buy above 27,455 or at the open), stop (below 27,045 or below the swing low near 26,650) and exit (daily RSI back below 60, trailing under swing lows, or weekly RSI below 60).

**Outcome:** Closed. Entry 27 Jul at the open 27,497.8, first stop 27,045. Peak 28,388.65 on 28 Aug (+3.2%, about +2R), then the September fall. Hold until weekly RSI < 60: sold 11 Sep at 27,295.2 (-0.74%, -0.45R). Daily RSI < 40: same. Daily RSI < 55: sold 27 Aug at 27,971.2 (+1.72%, +1.05R), the best here. 3/5-candle trail: out on 2 Aug near cost (-0.1%). Fixed 2R target: never reached, stopped 11 Sep at 27,045 (-1R).

![Nifty Bank 2018-07-26](images/005_Nifty_Bank_2018-07-26_trade.png)

### 6. Assumption: Nifty Bank, replay day 2018-08-13

Logged 2026-12-13, strategy `gfs`. Pointing at 2018-08-03.

**Note:** Here daily has taken support at 60 RSI (dipped to about 57.8).

**Discussion:** Yes, by the advanced-GFS reading (strong uptrend, RSI 60-80 range, support at 60): on 2 Aug daily RSI dipped to 57.99 (low 27,328) and on 3 Aug a green candle took it back to 63.92 with monthly 72.9 and weekly 66.1 above 60. Entry above 3 Aug high 27,723, stop below its low 27,448 (risk about 275 points); price reached 28,363 on 9 Aug, about 2.3 times the risk. On the replay day 13 Aug RSI is back at 57.99 after a gap down: the same test again; per the rule, wait for a green candle with RSI turning up. Weekly is now 69.3, monthly 72.9.

![Nifty Bank 2018-08-13](images/006_Nifty_Bank_2018-08-13_assumption.png)

### 7. Assumption: Nifty Bank, replay day 2018-09-18

Logged 2026-12-13, strategy `gfs`. Pointing at 2018-08-16.

**Note:** The entry was right, but it took wild turns. I would have gone (out).

**Discussion:** The 27 Jul entry gained about +2R by 28 Aug (28,388.65), then gave it all back: daily RSI fell from 60 to 33 in early September (IL&FS) while weekly RSI was still 65-67. Weekly exit sold 11 Sep at -0.45R; daily RSI below 55 would have kept +1.05R (27 Aug). Lesson: a wide exit gives back a +2R gain; a profit-protection rule (move the stop up once the trade is +2R, or exit when daily RSI breaks 55 after a big run) is worth testing.

![Nifty Bank 2018-09-18](images/007_Nifty_Bank_2018-09-18_assumption.png)

### 8. Trade: Nifty Bank, replay day 2019-03-11

Logged 2026-12-13, strategy `gfs`. Pointing at 2019-03-08.

**Note:** I would have entered on 11 Mar 2019 as soon as price went above the 8 Mar high, with SL at the 8 Mar low.

**Discussion:** Context on 11 Mar: monthly RSI 62.75 (Feb), weekly 61.0 (week to 8 Mar, the first weekly close above 60 after 54.2), daily RSI 67.2 after crossing 60 on 5 Mar. Price closed above the January high 27,754, a range breakout. Type: breakout in GFS conditions (like trade 5), not GFS 40 or GFS 60. Entry: buy stop above the 8 Mar high 27,811.35; 11 Mar opened at 27,840.10, already above it, so filled at the open 27,840.10. Stop 27,645.40 (8 Mar low): risk 194.7 points, 0.70%, a tight stop under one small candle; wider choices are the 5 Mar breakout candle low 26,958 or the 27 Feb swing low 26,719. Per P1 the weekly is only one close above 60 (61.0, below 63). EXIT PLAN: exit when daily RSI closes below 55 (sell at the next open); first stop 27,645.40 stays. Discussion (question: what would be the best exit for this entry?): graded with every exit, the 5-candle trail did best here (+10.9R) and daily RSI < 55 next (+9.9R); weekly RSI < 60 and daily RSI < 40 sold near the May dip (+4.5R); a 2R target gave +2R. Compared with trade 5 (26 Jul 2018), only daily RSI < 55 did well both times (+1.05R there, the best), while the 5-candle trail was shaken out in 2018 and weekly RSI < 60 gave back a +2R gain. For breakout entries that start high in the 60-80 range, a close below 55 says the strong range has broken. Two trades are an example, not evidence: to be tested on all stocks by adding the breakout entry to scripts/gfs_exits.py. How the 3- and 5-candle trailing stops followed price on this trade (interactive version: images/008_Nifty_Bank_2019-03-11_trailing_stop.html): ![Trailing stops, 11 Mar 2019](images/008_Nifty_Bank_2019-03-11_trailing_stop.png)

**Outcome:** Exit plan: daily RSI < 55. Result: sold 23 Apr 2019 at 29,762.0, +9.9R (+6.90%), 28 days; the stop (27,645.40) was never touched. Other exits for comparison: 5-candle trail +10.9R (4 Apr), 3-candle trail +7.7R (25 Mar), weekly RSI < 60 or daily RSI < 40 +4.5R (14 May), 2R target +2R (12 Mar). Peak 31,783.6 on 31 May (+20R) came after every exit.

![Nifty Bank 2019-03-11](images/008_Nifty_Bank_2019-03-11_trade.png)

### 9. Trade: Nifty Bank, replay day 2019-04-18

Logged 2026-12-13, strategy `gfs`. Pointing at 2019-04-12.

**Note:** Entry on 15 Apr 2019 with our usual stoploss: the previous daily swing low (the user wrote 14 Apr, a Sunday; the candle before 15 Apr is 12 Apr).

**Discussion:** This matches the GFS 60 (advanced) signal of 12 Apr: monthly RSI 71.4, weekly 71.8, daily RSI dipped from 66.9 to 57.89 (11 Apr) and held 57-63, then 12 Apr was a green candle with RSI up to 60.18. Entry: buy stop above the 12 Apr high 30,000.95; 15 Apr opened at 29,983.50 and traded up to 30,163.10, so filled at 30,000.95. Stop: 12 Apr low 29,707.00. Risk 293.95 points (0.98%). Exit plan assumed from entry 8: daily RSI closes below 55. By 18 Apr (replay day) price reached 30,669.80 (+2.3R) and closed at 30,223.40, daily RSI 61.1.

**Outcome:** Stopped out on 22 Apr 2019 at 29,707.00: -1R (-0.98%). 22 Apr gapped from 30,223 to open 30,282, then fell to 29,647.55, through the stop, as daily RSI dropped from 61.1 to 51.5. The trade had reached +2.3R (30,669.80 on 18 Apr). Other exits: 3- or 5-candle trail sold 22 Apr at 29,919.10 (-0.28R); a 2R target would have sold 16 Apr at 30,588.85 (+2R). After the stop, price chopped between 29,435 and 30,120 into early May.

![Nifty Bank 2019-04-18](images/009_Nifty_Bank_2019-04-18_trade.png)

### 10. Doubt: Nifty Bank, replay day 2019-04-22

Logged 2026-12-13, strategy `gfs`.

**Note:** After the stop-out on 22 Apr 2019, where would the next entry be?

**Discussion:** By the GFS rules: (1) GFS 40 (value) signal on 10 May 2019: monthly 68.3, weekly 68.1, daily RSI pulled back to 40.07 (9 May) and held 40; 10 May green with RSI up to 42.8. Buy above 29,202.85, stop 28,900.10. Not filled: 13 May never reached the buy stop and its low (28,621) broke the signal low first; the week to 10 May also closed at weekly RSI 57.25, switching GFS off. (2) GFS 60 (advanced) signal on 22 May 2019, after the election rally: weekly back to 60.29 (only just, see P1), monthly 68.3; daily RSI dipped to 58.96 (21 May) and 22 May was green with RSI up to 60.8. Buy above 30,675.10, stop 30,268.60. 23 May opened at 30,962.80, above the trigger, so the fill is the open: risk 694 points (2.2%), a wide stop on results day. Replay from 21 May to decide.

![Nifty Bank 2019-04-22](images/010_Nifty_Bank_2019-04-22_doubt.png)

### 11. Assumption: Nifty Bank, replay day 2019-05-17

Logged 2026-12-13, strategy `gfs`.

**Note:** Don't you think 17 May 2019 would have been a value buy?

**Discussion:** Close, but not by the coded rules. For it: monthly RSI 68.3; the week ending that Friday closed at weekly RSI 60.29, so at 17 May's close both were above 60 (the code only counts that week from Monday, a one-day lag on Fridays); daily RSI made its low near 40 (38.24 on 13 May, 38.69 on 15 May) with a double low in price (28,621 / 28,525) and turned up on a strong green candle (42.9 to 51.9). Against it: daily RSI closed below 40 twice; the video says don't buy below 40, and Malkan's other video allows only 39-42 as 'near 40'. Practical issue: buy above the 17 May high 29,559.45 with the stop at its low 28,856.00; 20 May opened at 30,230.40, so the fill is the open and the risk is 1,374 points (4.5%), or more with the swing-low stop 28,525. Rule questions to test: allow RSI dips to about 38, and count the week that completes at Friday's close.

![Nifty Bank 2019-05-17](images/011_Nifty_Bank_2019-05-17_assumption.png)

### 12. Doubt: Nifty Bank, replay day 2019-05-24

Logged 2026-12-24, strategy `gfs`. Pointing at 2019-05-17.

**Note:** Weekly candle of 17 May looks below 60 and 24 May above 60. Should my trade depend on the next weekly candle close?

**Discussion:** Yes: GFS uses completed candles only. Weekly RSI (week ending): 10 May 57.25, 17 May 60.29, 24 May 70.14, 31 May 70.86. 17 May closed only 0.29 above 60, so it sits on the line (precaution P1: treat 55-62 as wait; confirm with two weeks above 60 or one at 63+). The father is clearly bullish only after the 24 May close (70.14). So the 20 May breakout and 22 May GFS 60 rest on a borderline weekly (take smaller or skip); the 24 May breakout (buy above 31,275.40, stop 30,564.40, entry 27 May) is the first setup with a clear father, if the week is counted at Friday's close (Friday fix; the code without it still reads 60.29 on 24 May and 70.14 from 27 May).

![Nifty Bank 2019-05-24](images/012_Nifty_Bank_2019-05-24_doubt.png)

### 13. Trade: NSE:NIFTY1!, replay day 2019-06-03

Logged 2026-12-24, strategy `gfs`. Pointing at 2019-05-27.

**Note:** I would enter on 27 May 2019.

**Discussion:** Breakout entry (all three RSIs above 60 on a green candle). On 27 May: monthly 68.18, weekly 63.40 (week to 24 May; the week before was 54.81, so 63+ satisfies precaution P1), daily 61.56, green candle. Entry in the user's style (as on 11 Mar 2019): buy at the 27 May close 11,918.50, because it closed above the 24 May high 11,890.00 (27 May's own high was 11,960). Stop at the 24 May low 11,678.10; risk 240.4 points (2.0%). Alternative: a buy stop at 11,890.00 would have filled intraday on 27 May (risk 211.9). Exit plan as on 11 Mar 2019: sell when daily RSI closes below 55. Status at the replay day 3 Jun 2019: open, close 12,104.45, about +0.8R; daily RSI 65.2. The tester's GFS markers do not show this entry: the breakout entry is only in scripts/gfs_variants.py.

**Outcome:** CLOSED 14 Jun 2019 at 11,838.05, -0.33R (-0.7%), by the plan (daily RSI close below 55, RSI 51.54). Best close +0.77R on 3 Jun; 6 Jun (55.25) and 12 Jun (55.53) came close to 55 but held. Other exits for the same trade: close below the setup candle's close 11,869.40 -> 29 May at 11,862.25, -0.23R; weekly RSI below 60 -> 28 Jun close 11,841.50, -0.32R; 3-candle trail (intraday, lowest low of last 3) -> 31 May at 11,836.30, -0.34R; 5-candle trail (intraday) -> 31 May at 11,833.15, -0.36R; 3- or 5-candle trail on a close below the trail low -> 17 Jun at 11,697.55, -0.92R; stop only at the 24 May low 11,678.10 -> 18 Jun, -1R (on a closing basis the first close below it is 8 Jul at 11,566.30, -1.46R). Afterwards July fell to about 11,030. Lesson: the trade never got going; a profit lock after about +0.5-0.75R is the only rule that would have kept a gain. Open question: 'close below the starting candle' = setup candle's close or its low?

![NSE:NIFTY1! 2019-06-03](images/013_NIFTY1_2019-06-03_trade.png)

### 14. Trade: NSE:NIFTY1!, replay day 2019-11-04

Logged 2026-12-24, strategy `gfs`.

**Note:** I would enter on 4 Nov 2019 (said '4th June'; the replay is on 4 Nov).

**Discussion:** VERDICT: not a valid setup by the agreed rules (precaution P1): the weekly closed at 61.47 after 56.16, only just above 60; the same standard as 24 May 2019 (60.29 not trusted, 63.40 the next week was) says wait. A valid entry needs a second weekly close above 60 or one at 63+ (earliest: the week to 8 Nov). Breakout in GFS conditions. Setup candle 1 Nov 2019 (Friday): October closed at monthly RSI 64.03, the week to 1 Nov closed at weekly RSI 61.47 (after 56.16), daily RSI 70.45, green; it also opened slightly above the red 31 Oct close (a small pro gap). Entry: 4 Nov closed at 11,979.70, above the 1 Nov high 11,944.90, so buy at the 4 Nov close 11,979.70. Stop at the 1 Nov low 11,878.00: risk 101.7 points (0.85%), very tight. Wider option: swing low 25 Oct 11,502.60 (risk 477). Cautions: weekly 61.47 is only just above 60 after 56.16 (precaution P1 says wait for a second week above 60 or one at 63+); daily RSI 71.9 is extended, no pullback. Exit plan: daily RSI close below 55.

![NSE:NIFTY1! 2019-11-04](images/014_NIFTY1_2019-11-04_trade.png)

### 15. Trade: ICICIBANK, replay day 2018-11-06

Logged 2026-12-26, strategy `gfs`.

**Note:** Practice stage A/B (playbook). Called: enter 6 Nov 2018 at 336, stop 331, target 351 (R:R 3.0 on these numbers).

**Discussion:** VERDICT: not valid by the playbook. Setup = advanced GFS, borderline (monthly Oct 64.4 and weekly 64.4 just turned above 60 after 57.2 / 53.0; daily crossed 60 straight from 48.6 on 29 Oct, dipped to 62.0 on 5 Nov, green 6 Nov with RSI up 63.6). Alert candle 6 Nov H 342.81 L 332.62. (1) Entry must be a buy-stop above 342.81, not 336 inside the candle. (2) Stop 332.62 (331 is fine as a buffer). (3) Target must be a chart level: swing high 342.95 (1 Nov) and the Jan 2018 high 348.33 just above; 351 is not a level. Correct R:R = (348.33-342.81)/(342.81-332.62) = 0.54, far below 1:3 -> skip. Resistance just overhead is exactly what the 1:3 filter screens out. ENTRY DATE: 6 Nov is the right alert candle, but the entry cannot be on 6 Nov; the alert is only known at its close. That evening place the buy-stop at 342.81 (stop 332.62); entry = the first later day that trades above 342.81, order live 2 trading days (7 and 9 Nov; 8 Nov market closed), cancelled if 332.62 breaks first. Lesson: target first (nearest chart high), then entry = alert high, stop = alert low, then R:R; below 3 skip, never adjust the numbers to make it fit.

![ICICIBANK 2018-11-06](images/015_ICICIBANK_2018-11-06_trade.png)

### 16. Trade: ICICIBANK, replay day 2018-11-14

Logged 2026-12-26, strategy `gfs`.

**Note:** Called: entry just after the confirmation candle (13 Nov alert), entry 347, stop 331, target not sure.

**Discussion:** VERDICT: valid setup, correct entry day; entry price and target need fixing. Setup = GFS 60 (advanced): monthly Oct 64.4, weekly 65.0 (week to 9 Nov), daily dipped to 61.4 on 12 Nov, 13 Nov green with RSI up to 65.5. Alert 13 Nov H 346.30 L 332.76. Entry day 14 Nov is right (first day after the alert above 346.30). Entry PRICE: 14 Nov opened 349.22, above the buy-stop, so the fill is 349.22 at the open, not 347 (gap above the trigger). Stop 332.76 (331 as buffer OK). Risk 16.46 (4.7%) instead of the planned 13.54. TARGET: the only highs above are the 1 Nov high 342.95 and the Jan 2018 high 348.33 (highest in our data since Nov 2016): price is breaking to a new high, so there is no chart resistance above. Playbook as written (target = recent high) gives R:R (348.33-346.30)/13.54 = 0.15 on the evening of 13 Nov -> skip. Gap in the playbook: what target when the alert candle is at the old high? Open decision for the user (A: strict skip; B: breakout to a new high -> no fixed target, trail only, R:R check replaced by 'no resistance within 3R' and risk <= 5%).

**Outcome:** CLOSED 6 Dec 2018, stop hit: -1R (stop 332.76 or 331; 6 Dec low 328.51). Best point 16 Nov high 359.07 (+2.8%, never reached the +5% trail switch). Other exits: 3- or 5-candle trail from entry (option B) -> out 19 Nov at 345.68 = -0.22R; time stop 5 days (21 Nov close 341.33) -0.48R, 6 days -0.75R. Lesson: with no target, the trail is what limits the loss; holding to the first stop cost a full 1R. DECISION (user, 2026-12-26): for setups at a new high, follow the trailing stop instead of the full 1R: take the trade, no fixed target, 3-candle-low trail from the entry day (playbook, 'Setups at a new high'). Tagged: new high.

![ICICIBANK 2018-11-14](images/016_ICICIBANK_2018-11-14_trade.png)

### 17. Trade: ICICIBANK, replay day 2018-12-17

Logged 2026-12-26, strategy `gfs`.

**Note:** Called: enter 17 Dec 2018 at 338, stop 334, target = trailing stop because the last high is very near.

**Discussion:** VERDICT: not valid. Setup itself = GFS 40 (value), alert 12 Dec: monthly 64.4, weekly 60.3, daily pulled back to 43.5 (11 Dec) and held 40, green with RSI up to 49.8. Alert H 336.49 L 324.73. (1) DATE: the buy-stop from 12 Dec evening would have filled on 13 Dec at the open 337.64 (gap above 336.49); valid 13-14 Dec only. 17 Dec is not an alert candle (one signal per pullback), so no entry on 17 Dec. (2) STOP: must be the alert low 324.73; 334 is an arbitrary tight stop inside the noise. (3) TARGET logic reversed: the new-high rule (trail, no target) is only for when there is NO high above. A high just above is resistance: 29 Nov 350.56, 16 Nov 359.07. R:R on 12 Dec evening = (359.07-336.49)/(336.49-324.73) = 1.92 (1.2 to 350.56) < 3 -> skip. Near high above = skip, not trail.

![ICICIBANK 2018-12-17](images/017_ICICIBANK_2018-12-17_trade.png)

### 18. Doubt: ICICIBANK, replay day 2018-12-17

Logged 2026-12-26, strategy `gfs`. Pointing at 2018-12-12.

**Note:** Why the 17 Dec call went wrong (user): it was difficult to see that weekly RSI was near 60, and to decide whether to take the trade.

**Discussion:** Weekly RSI was 60.26 for the 12 Dec alert (week to 7 Dec) and 60.12 on 17 Dec (week to 14 Dec): above 60, but only just ('weekly hugging 60'). (1) Read the number, not the line: hover the alert candle; the checklist line shows the exact monthly/weekly values and pass/fail. The screenshot header showed 14 Nov values (weekly 64.95) because the cursor rested on 14 Nov. (2) A weak weekly is a reason to take it as normal or to skip it, not to change the stop or the target. Here it did not matter: R:R 1.9 < 3 meant skip anyway.

![ICICIBANK 2018-12-17](images/018_ICICIBANK_2018-12-17_doubt.png)

### 19. Trade: ICICIBANK, replay day 2019-03-11

Logged 2026-12-26, strategy `gfs`.

**Note:** Called: 8 Mar 2019 gave the confirmation; enter 11 Mar at 358, stop 348 because 350 is the psychological support/resistance.

**Discussion:** VERDICT: not valid. (1) 8 Mar is not the confirmation: on 8 Mar the last completed week (to 1 Mar) had weekly RSI 54.84 < 60, so GFS was OFF; and RSI fell that day (62.98 -> 62.76). Weekly became 60.98 only when the week closed on 8 Mar, usable from 11 Mar. (2) The alert candle is 11 Mar (advanced GFS: monthly Feb 61.83, weekly 60.98, daily dipped to 62.8 and held, green with RSI up to 66.1), H 362.04 L 354.00. Entry = buy-stop above 362.04 on 12-13 Mar, not 358 inside the alert candle on the alert day (same as journal 15). (3) Stop = alert low 354.00; round-number stops (348 under 350) are not in the playbook. (4) Target: the Jan 2019 highs are just above (9 Jan 366.97). R:R = (366.97-362.04)/(362.04-354.00) = 0.61 < 3 -> skip (near high above = skip). Note: monthly 61.8 and weekly 61.0 both only just above 60.

**Outcome:** Skipped by the rules (R:R 0.61). What happened if taken (entry 12 Mar 362.04, stop 354.00): the stop was NOT hit; lowest low after entry 365.96 (25 Mar); 12 Mar high 372.18 already passed the Jan high 366.97 (target, +0.61R) and broke to a new high; then sideways 366-393 to end April. 3-candle trail: out 22 Mar 375.24 (+1.64R); 5-candle trail: out 25 Mar 371.18 (+1.14R); RSI<55: out 9 Apr 370.65 (+1.07R). Lesson: the 1:3 filter skips some winners; that is the price of avoiding many losers.

![ICICIBANK 2019-03-11](images/019_ICICIBANK_2019-03-11_trade.png)

### 20. Doubt: ICICIBANK, replay day 2019-03-11

Logged 2026-12-26, strategy `gfs`. Pointing at 2019-03-08.

**Note:** Shall I wait for the week to complete to get the confirmation that weekly RSI is above 60?

**Discussion:** Yes. Weekly (and monthly) RSI counts only from the last completed candle; the forming week moves daily and can fall back below 60. ICICIBANK: Thu 7 Mar last closed week (to 1 Mar) 54.8 -> off; Fri 8 Mar close completes the week at 60.98 -> on; Mon 11 Mar alert valid. Each evening: Mon-Thu use last Friday's weekly; Friday evening use that day's close (week just completed). Tool gap: without the Friday fix the replay uses the previous week until Monday (one day late); open decision to switch it on.

![ICICIBANK 2019-03-11](images/020_ICICIBANK_2019-03-11_doubt.png)

### 21. Trade: ICICIBANK, replay day 2019-03-11

Logged 2026-12-26, strategy `gfs`.

**Note:** Called again on the same setup: 11 Mar entry 357, stop 352, target = 3-candle trailing stop.

**Discussion:** VERDICT: not valid, same as journal 19. (1) 11 Mar is the alert candle (H 362.04 L 354.00): entry only by a buy-stop above 362.04 on 12-13 Mar, not 357 on the alert day. (2) Stop = alert low 354.00, not 352. (3) The 3-candle trail without a target is the new-high rule; it applies only when there is no high above. Here the Jan 2019 high 366.97 is above, so the 1:3 check applies: by the rules (366.97-362.04)/(362.04-354.00) = 0.61; even with the called prices (366.97-357)/(357-352) = 2.0. Both < 3 -> skip.

**Outcome:** Skipped by the rules (R:R 0.61). What happened if taken (entry 12 Mar 362.04, stop 354.00): the stop was NOT hit; lowest low after entry 365.96 (25 Mar); 12 Mar high 372.18 already passed the Jan high 366.97 (target, +0.61R) and broke to a new high; then sideways 366-393 to end April. 3-candle trail: out 22 Mar 375.24 (+1.64R); 5-candle trail: out 25 Mar 371.18 (+1.14R); RSI<55: out 9 Apr 370.65 (+1.07R). Lesson: the 1:3 filter skips some winners; that is the price of avoiding many losers.

![ICICIBANK 2019-03-11](images/021_ICICIBANK_2019-03-11_trade.png)

### 22. Doubt: ICICIBANK, replay day 2019-03-12

Logged 2026-12-26, strategy `gfs`. Pointing at 2019-03-08.

**Note:** 8 Mar vs 11 Mar: weekly for the week to 8 Mar closed at 60.98, so is 8 Mar the alert and 11 Mar the confirmation?

**Discussion:** Weekly: correct, the week to 8 Mar closed 60.98 and should count from the 8 Mar close; the tool used 54.84 because the Friday fix is off (one-day lag on Fridays). But 8 Mar still fails 'RSI rising': close 354.58 vs 354.77 on 7 Mar, RSI 62.98 -> 62.76. Had it closed above 354.77, 8 Mar would be the alert (H 357.26, L 351.75) and 11 Mar the confirmation, filling a buy-stop at 357.26. As it happened: alert 11 Mar (H 362.04, L 354.00), confirmation/entry 12 Mar. Terms added to the playbook: alert candle = first green candle with RSI up once all conditions pass; confirmation = later day trading above its high = entry.

![ICICIBANK 2019-03-12](images/022_ICICIBANK_2019-03-12_doubt.png)

### 23. Trade: ICICIBANK, replay day 2019-05-31

Logged 2026-12-26, strategy `gfs`. Pointing at 2019-05-30.

**Note:** GFS setup on 30 May 2019 (alert); on 31 May enter the moment price crosses the 30 May high, stop = 30 May low.

**Discussion:** VERDICT: execution correct, but skip by R:R. Setup = GFS 60 (advanced): monthly Apr 69.7, weekly (to 24 May) 69.3 (the week before was 57.8: just crossed), daily dipped to 61.3 on 29 May, 30 May green with RSI up to 62.5. Alert H 409.50 L 401.46. Entry = buy-stop 409.50 on 31 May (opened 408.54, high 411.60 -> fills at 409.50) and stop 401.46: both right, first fully correct execution. But the 28 May high 420.21 (highest in the data) is just above: R:R = (420.21-409.50)/(409.50-401.46) = 1.33 < 3 -> skip. Not a new-high case (price below 420.21).

**Outcome:** If taken: filled 31 May at 409.50, and 31 May itself fell to 396.39, through the stop 401.46: -1R the same day. The R:R filter would have kept you out.

![ICICIBANK 2019-05-31](images/023_ICICIBANK_2019-05-31_trade.png)

### 24. Trade: ICICIBANK, replay day 2019-06-25

Logged 2026-12-26, strategy `gfs`.

**Note:** 25 Jun 2019 is the candle where RSI took support and rose (called 'confirmation'); 26 Jun will be the entry candle.

**Discussion:** Terms: 25 Jun is the ALERT candle (RSI support + turn up); the confirmation is 26 Jun if it trades above the alert high, and that is the entry. Setup valid: GFS 60 (advanced), monthly May 71.6, weekly 66.2, daily dipped to 59.8 (held 57-63), 25 Jun green with RSI up to 62.3. Alert H 416.00 L 406.24: entry buy-stop 416.00 on 26-27 Jun, stop 406.24 - correct plan. 3R LINE: risk 9.76, 3R line = 416.00 + 29.28 = 445.28. The 28 May high 420.21 lies between entry and the 3R line (R:R = 4.21/9.76 = 0.43) -> VERDICT: skip. (Also the 21 Jun high 416.38 sits right at the entry.)

![ICICIBANK 2019-06-25](images/024_ICICIBANK_2019-06-25_trade.png)

### 25. Trade: ICICIBANK, replay day 2019-11-05

Logged 2026-12-26, strategy `gfs`. Pointing at 2019-11-04.

**Note:** Enter 5 Nov 2019 at 453, target 483, stop 443, based on the 4 Nov candle.

**Discussion:** VERDICT: entry and stop right, target wrong -> skip by the rules. Alert 4 Nov (advanced GFS: monthly 72.2, weekly 61.7, daily dipped to 60.0 on 1 Nov, green with RSI up to 63.4), H 452.98 L 444.06. Entry buy-stop 452.98 on 5 Nov (opened 452.79, high 454.61 -> fills ~453) and stop 443 (buffer under 444.06): correct. Target 483 is just 3R on the called prices (453 + 3x10), not a chart level. The 29 Oct high 462.29 (highest in the data) lies below the 3R line 479.74: R:R = (462.29-452.98)/8.92 = 1.04 -> skip. The playbook trade came two days later: 6 Nov broke 462.29 and gave a new advanced alert (H 464.11 L 445.74, risk 4.0% < 5%) at a NEW HIGH -> new-high rule: entry 8 Nov at 464.11 (opened 461.09, high 475.71), 3-candle trail from entry.

**Outcome:** As of 18 Nov 2019: the called trade (453/443/483) would have hit the 483 target on 15 Nov (high 488.85): +3R. The 1:3 skip missed it. The 3-candle trail from the 5 Nov entry would have exited 6 Nov at 447.80 (-0.52R): trail from entry is only for new-high trades. New-high trade from the 6 Nov alert: in at 464.11 on 8 Nov, trail at 463.53 on 18 Nov, still open (close 477.97, +0.75R). Tagged: new high. RULE (user, 2026-12-26): stop, no target, trailing stop from +1R applies ONLY to new-high trades. The 5 Nov entry was below the 29 Oct high 462.29, so it stays a normal trade -> skip by 1:3. The new-high trade is the breakout entry: in 6 Nov 462.30, stop 444.06 (risk 18.24), +1R 480.54 reached 15 Nov (high 488.85), trail from 18 Nov at 463.53 (above entry); close 18 Nov 477.97 = +0.86R open. CLOSED 3 Dec 2019 by the 3-candle trail (from +1R) at 486.50: 5 Nov entry 452.98 -> +3.76R in 19 days (max high 498.73 on 28 Nov); 6 Nov breakout entry 462.30 -> +1.33R in 18 days. Same exit, the lower entry earned 2.8x the R.

![ICICIBANK 2019-11-05](images/025_ICICIBANK_2019-11-05_trade.png)

### 26. Trade: ICICIBANK, replay day 2019-12-03

Logged 2026-12-26, strategy `gfs`. Pointing at 2019-11-05.

**Note:** Mark the 5 Nov 2019 trade (journal 25) closed with the 3-bar trailing stop.

**Discussion:** CLOSED 3 Dec 2019 at 486.50 by the 3-candle trailing stop (started once +1R = 461.90 was reached on 6 Nov). Entry 5 Nov 452.98, first stop 444.06 (risk 8.92). Trail steps: 445.74 (7 Nov) -> 456.20 (13 Nov) -> 460.66 (14 Nov) -> 463.53 (15 Nov, above entry) -> 463.97 -> 469.82 -> 471.16 -> 471.45 -> 480.51 -> 483.68 -> 486.50 (3 Dec), hit by the 3 Dec low 484.01. Result +33.52 per share = +3.76R in 19 trading days (about Rs 37,600 at Rs 10,000 risk). Top 498.73 on 28 Nov (+5.04R at the close); the trail gave back about 1.3R. Same exit with the 6 Nov breakout entry 462.30: +1.33R.

**Outcome:** CLOSED 3 Dec 2019 at 486.50, +3.76R (3-candle trail from +1R)

![ICICIBANK 2019-12-03](images/026_ICICIBANK_2019-12-03_trade.png)

### 27. Trade: ICICIBANK, replay day 2020-01-02

Logged 2026-12-26, strategy `gfs`.

**Note:** Daily looks like it is taking support on 60; see if the next candle goes above the 2 Jan 2020 high.

**Discussion:** Setup valid: alert 2 Jan 2020 (advanced GFS): monthly Dec 78.9, weekly 75.2, daily dipped to 58.2 on 1 Jan and held, 2 Jan green with RSI up to 60.9. H 519.74 L 513.93, risk 5.81 (1.1%). Plan right: buy-stop above 519.74 for 3 and 6 Jan, cancel if 513.93 breaks first. 3R line = 519.74 + 17.43 = 537.17; the 30 Dec high 529.62 (the highest so far) lies inside -> HIGH IN THE WAY, tracked both ways: (a) normal rule: R:R (529.62-519.74)/5.81 = 1.70 -> skip; (b) breakout entry: buy-stop just above 529.62 (529.63), stop 513.93, risk 15.70 = 3.0% < 5%, order 5 days, then new-high trade (trail from +1R). Taken as called (entry 519.74): with the trail from +1R as on 5 Nov. The tester's '(skipped: already in a trade)' is its own simulated position, not the user's.

![ICICIBANK 2020-01-02](images/027_ICICIBANK_2020-01-02_trade.png)

### 28. Trade: ICICIBANK, replay day 2020-01-24

Logged 2026-12-26, strategy `gfs`. Pointing at 2020-01-23.

**Note:** 23 Jan 2020 took support at RSI 42-43: GFS 40 confirmation. 24 Jan will be the trading (entry) candle.

**Discussion:** Setup valid: GFS 40 (value). Monthly Dec 78.9, weekly 67.4, daily pulled back from 61.4 (9 Jan) to 42.9 (22 Jan) and held 40, 23 Jan green with RSI up to 47.1. Term: 23 Jan is the ALERT candle; 24 Jan is the confirmation/entry if it trades above 508.56 (it did: high 515.42, opened 507.60 -> fill 508.56). Stop 495.90, risk 12.66 (2.5%). Target for GFS 40 = the swing high where the pullback started = 9 Jan high 525.01 (RSI 61.4); Top 30 Dec 529.62 above it. 3R line = 508.56 + 37.98 = 546.54: both highs inside. R:R = (525.01-508.56)/12.66 = 1.30 -> VERDICT: skip by 1:3 (GFS 40 keeps the 1:3 rule).

**Outcome:** Skipped (correct). If taken: 27 Jan high 522.71 stopped just under the 9 Jan high 525.01 (resistance held), then 3 Feb gapped down to 483.39 (Budget day), below the stop 495.90: exit at the open 483.39 = -1.99R. The 1:3 check saved about 2R.

![ICICIBANK 2020-01-24](images/028_ICICIBANK_2020-01-24_trade.png)

### 29. Trade: ICICIBANK, replay day 2020-12-18

Logged 2026-12-26, strategy `gfs`.

**Note:** Monthly and weekly above 60, daily taking support at 60. 18 Dec 2020 gave the confirmation with a green candle; enter on 19 Dec if it closes above the 18 Dec high.

**Discussion:** VERDICT: not valid yet - the monthly condition fails. The last COMPLETED month is November 2020: monthly RSI 58.89 < 60 (the 62.31 on the chart is December, still forming). Same rule as journal 20 for the weekly: wait for the candle to complete. Monthly turns on only when December closes (31 Dec: 63.55), usable from 1 Jan 2021. Rest of the setup: weekly 67.35 (to 11 Dec) ok; daily dipped to 62.0 (17 Dec) and 18 Dec green with RSI up to 64.6 (H 497.05 L 488.33) - would be an advanced GFS alert if the monthly were on. Two more corrections: 19 Dec 2020 is a Saturday (next trading day 21 Dec); and the entry is a buy-stop that fills when price TRADES above the alert high, not on a close above it. 18 Dec is the alert candle; the confirmation is the next day trading above its high. UPDATE 2026-12-26 (journal 30): we now read monthly and weekly RSI live, as Malkan does. Dec forming 62.3, weekly 67.5, dip held 62.0: valid. Entry buy-stop above 497.05 from Mon 21 Dec (19 Dec was a Saturday), stop 488.33 (1.8%), target the 20 Feb 2020 high 526.88 (R:R 3.4, outside the 3R line 523.24). Monthly only just above 60: slightly weaker.

**Outcome:** Not filled, 0R. 21 Dec 2020 opened 493.55, high 493.65 (never above the 497.05 buy-stop), fell to 468.23 through the 488.33 alert low: order cancelled. A close-entry or entry at the open would have lost about -1R or more (the low gapped 2.3R below the stop). The buy-stop kept us out.

![ICICIBANK 2020-12-18](images/029_ICICIBANK_2020-12-18_trade.png)

### 30. Doubt: ICICIBANK, replay day 2020-12-18

Logged 2026-12-26, strategy `gfs`.

**Note:** Must the weekly and monthly be above 60 on a completed candle, or does the forming one count? Check Malkan's view (follows journal 29: Nov monthly closed 58.89, Dec forming 62.31).

**Discussion:** Malkan reads live charts. The forming candle counts for him; he never waits for the month to close. Evidence: ID0hqTTYNgw 1:36 'monthly hasn't gone above 60 yet, but we're still mid-month' (forming month below 60 = not yet GFS); nb19 39:27 'because the November month is running' (judges GFS on the running month); his Chartink scan 'monthly rsi(14) > 60' uses the latest, forming candle. Weekly is read on Friday's close (kVIvcn7T44o 29:45). Our tool uses the last completed month and week, which is stricter. Under Malkan's reading, 18 Dec 2020 qualifies (monthly forming ~62, weekly 67.5 on Friday's close); under ours it does not. Rule choice left to the user.

![ICICIBANK 2020-12-18](images/030_ICICIBANK_2020-12-18_doubt.png)

### 31. Doubt: ICICIBANK, replay day 2020-12-29

Logged 2026-12-26, strategy `gfs`.

**Note:** What about this now? (29 Dec 2020: daily RSI back up to 65 after 21 Dec's fall, monthly forming 63.1, weekly 68.6)

**Discussion:** No setup. Monthly (forming 63.1) and weekly (68.6) pass, but the daily fails both triggers: on 21 Dec daily RSI fell to 51.9, through 57, so it did not hold 60 (no advanced GFS), and it never came near 40 (no value buy). 28-29 Dec is daily RSI crossing back above 60 from 52: a straight cross, not a setup in the playbook. Also R:R fails: alert-style candle 29 Dec H 509.09 L 496.67 (risk 2.4%), 3R line 546.35, highs 526.88 / 528.18 / 529.62 inside it (1:1.4). Wait for daily RSI to dip and hold 60 (57-63) or pull back to 40. Note: the user's browser tab still showed the old completed-candle values (Monthly value used 58.89); reload needed.

![ICICIBANK 2020-12-29](images/031_ICICIBANK_2020-12-29_doubt.png)

### 32. Trade: ICICIBANK, replay day 2021-01-05

Logged 2026-12-27, strategy `gfs`.

**Note:** Enter 5 Jan, GFS 60 is confirming. But I would refrain from trading this, as it just crossed 500 and the ATH is only about 25 points away: risky. I will enter later if the price crosses 525.

**Discussion:** Refraining is right. As an advanced GFS (dip to 62.3 on 1 Jan, held 60; 4 Jan red so 5 Jan is the first green candle with RSI up), the alert is 5 Jan: buy-stop above 517.87 on 6-7 Jan, stop 501.61 (risk 3.1%). 3R line 566.65; the 20 Feb high 526.88 sits inside it: R:R 0.55, skip. (Strictly, the tool shows no signal: 4 Jan's RSI 63.9 went back above 63 and ended the dip.) The 525 re-entry is the wrong level: it is under the resistance cluster 526.88 / 528.18 / 529.62 (all-time top 30 Dec 2019). The breakout entry from the playbook goes just above the top, 529.62; with the stop at the 5 Jan low 501.61 that is risk 5.3%, over the 5% cap, so it does not qualify either. A new alert after the breakout, with its own tighter low, would.

![ICICIBANK 2021-01-05](images/032_ICICIBANK_2021-01-05_trade.png)

### 33. Trade: ICICIBANK, replay day 2021-02-02

Logged 2026-12-27, strategy `gfs`.

**Note:** Enter 2 Feb, as RSI crossed 60 again: enter above 602, SL 575, target around 675. But it looks dicey; I will ditch this setup as I don't see a proper SL and target.

**Discussion:** Ditching is right: not a GFS setup. Daily RSI did not rest at 60 or pull back to 40: it went 62.7 (21 Jan) to 45.7 (27 Jan) to 52.8 (29 Jan), then jumped to 71.7 on the 1 Feb Budget candle (529 to 584, about +12%). A straight cross from 53 to 72 on a news gap is a breakout, not a re-cross after resting at 60, so not in the playbook. New high (598.48), so no target exists; 675 and 575 are not rule levels. A new-high GFS trade would need a dip that holds 60 and a green alert candle, stop at its low, risk <= 5%. Near miss: 28 Jan (dip to 45.7, just above our 45 'near 40' limit; green, RSI up) would also have failed 1:3 (21 Jan high 538.06: 1.75).

![ICICIBANK 2021-02-02](images/033_ICICIBANK_2021-02-02_trade.png)

### 34. Trade: ICICIBANK, replay day 2021-03-19

Logged 2026-12-27, strategy `gfs`.

**Note:** 19 Mar gave me confirmation of GFS 40; 20th (next day) I will trade if price goes above 564, SL 546, target 564+(564-546)*3, around 615.

**Discussion:** Setup correct (GFS 40: monthly 66.4 / weekly 62.1 live, daily pulled back to 40.1 and held, 19 Mar green with RSI up). Entry buy-stop above 564.82 on Mon 22 Mar (20 Mar is a Saturday), stop 546.69, risk 18.13 (3.2%). But the 3R line is 619.21 and the 12 Mar high 611.91 sits inside it: R:R 2.6, so by the playbook skip. 615 is the 3R line, not a chart level. The tool's own number differs: it targets the pullback's starting high 621.88 (25 Feb) and gets 3.15, so it marks the signal green. Weekly forming 62.1 is at the edge of the weaker zone. DECISION 2026-12-27: the user keeps it as a warning trade: take it, stop 546.69, no fixed target, 3-candle trailing stop from +1R. New playbook rule for GFS 40 (step 6); the tool marks such signals orange 'GFS 40 ⚠'.

**Outcome:** Not filled, 0R. 22 Mar 2021: high 562.85 (below the 564.82 buy-stop), low 546.21 broke the 546.69 alert low first: order cancelled.

![ICICIBANK 2021-03-19](images/034_ICICIBANK_2021-03-19_trade.png)

### 35. Trade: ICICIBANK, replay day 2021-03-30

Logged 2026-12-27, strategy `gfs`.

**Note:** For the 19 Mar setup, the entry I got is around 30 Mar, when price crossed 565. SL 550 and target 600.

**Discussion:** Not valid as called. The 19 Mar order died on 22 Mar (low 546.21 broke the 546.69 alert low before price went above 564.82) and was only live 2 days anyway, so crossing 565 on 30 Mar is not its entry. Buying 30 Mar as it crosses 565 = entering on the alert day itself (as journal 21). 550 and 600 are not rule levels (R:R 2.3 anyway). Correct reading: daily RSI still holds 40 (lows 39.57 / 39.44, above the 38 floor), and 30 Mar is a new alert: green, RSI up to 48.5. Buy-stop above 568.84 on 31 Mar - 1 Apr, stop 558.20 (risk 1.9%), 3R line 600.76, first high 611.91 beyond it: R:R 4.0, a clean GFS 40 with target 611.91. Earlier re-alerts in the same pullback: 23 Mar (cancelled 24 Mar), 25 Mar (CORRECTED in journal 37: planned from its own high 555.32 the R:R is 2.7 to 611.91 and 3.2 to the pullback top 621.88, but the weekly read live was 58.6 that day, so not a setup). The tool marks only the first alert of a pullback (19 Mar); re-alerts are not in the playbook yet.

![ICICIBANK 2021-03-30](images/035_ICICIBANK_2021-03-30_trade.png)

### 36. Trade: ICICIBANK, replay day 2021-03-23

Logged 2026-12-27, strategy `gfs`.

**Note:** 19 Mar is where I got the confirmation (green candle, RSI turning up from 40). 22 Mar the price did not cross the 19 Mar high: no entry. 23 Mar I would not enter either. So we were not able to enter the trade at all in this setup.

**Discussion:** Correct. The 19 Mar setup never gave an entry: 22 Mar high 562.85 stayed below the 564.82 buy-stop and its low 546.21 broke the 546.69 alert low, so the order was cancelled. 23 Mar's high 565.15 crossed by 0.33 but the order was already dead. No trade, 0R. Third time the buy-stop kept us out of a setup that failed at once (18 Dec 2020, 2 Jan 2020, 19 Mar 2021). Words: the playbook calls the 19 Mar candle the alert; the confirmation is a later day trading above its high.

**Outcome:** No entry, 0R (order cancelled 22 Mar).

![ICICIBANK 2021-03-23](images/036_ICICIBANK_2021-03-23_trade.png)

### 37. Trade: ICICIBANK, replay day 2021-03-25

Logged 2026-12-27, strategy `gfs`.

**Note:** 25 Mar is again a confirmation candle. Enter at 566, SL 534, target 632. But 600 can act as a big resistance.

**Discussion:** NOT VALID: the weekly fails. Read live (our rule since 2026-12-26), weekly RSI at the 25 Mar close was 58.6 (24 Mar 57.8), below 60, so GFS was off that day (monthly 64.4 fine). Only the completed-week reading (19 Mar week, 62.1) would pass. If it had passed: entry = buy-stop above its own high 555.32 (566 is the 23 Mar high), stop 534.32 (3.8%); 3R line 618.32 with the 12 Mar high 611.91 inside (1:2.7) and the pullback top 621.88 at 1:3.2, so a warning trade (no fixed target; 632 is not a chart level). The user is right about 600: highs 602.65 / 604.71 / 605.10 / 607.83 / 611.91 (3-12 Mar) form a resistance zone. The weekly back above 60 on 26 Mar (60.2) and 30 Mar (62.1) is what makes the 30 Mar alert (journal 35) valid. Journal 35's earlier '25 Mar R:R 1.95' note is corrected.

![ICICIBANK 2021-03-25](images/037_ICICIBANK_2021-03-25_trade.png)

### 38. Precaution: ICICIBANK, replay day 2021-03-30

Logged 2026-12-27, strategy `gfs`.

**Note:** I have to be more cautious when daily is near 40.

**Discussion:** Agreed; saved as precaution P2 in docs/strategies/gfs_scenarios.md. Near 40 the forming weekly falls with the daily (62.1 -> 57.8 -> 58.6 -> 62.1, 19-30 Mar 2021) and alerts come one after another (19, 23, 25, 30 Mar). What to do: re-check the live weekly on the alert day itself; each alert has its own buy-stop (its high) and stop (its low), never reuse an earlier candle's high; let the buy-stop decide; floor 38; weekly 60-62 = weaker.

![ICICIBANK 2021-03-30](images/038_ICICIBANK_2021-03-30_precaution.png)

### 39. Trade: ICICIBANK, replay day 2021-05-31

Logged 2026-12-27, strategy `gfs`.

**Note:** 28 May setup, 31 May took support, that is the confirmation. SL 616, enter above 638 on the next candle if it crosses, target 705. This would be the setup, but I would be cautious because the high is very near. I won't take the trade.

**Discussion:** Right call: skip. Advanced GFS: daily dipped to 60.6 on 28 May and held, 31 May green with RSI up to 66.3 (the alert). Monthly 71.0 / weekly 69.9 live. Entry buy-stop above 637.80, stop 617.42 (3.2%) - the called 638 / 616 match. 3R line 698.94; the all-time top 651.61 (16 Feb) sits inside it: R:R 0.68, skip. 705 is not a chart level (it is about the 3R line). High-in-the-way breakout version: buy-stop just above 651.61 with stop 617.42 = risk 5.2%, over the 5% cap, so not allowed either (as journal 32). User's screen still showed completed values (monthly 67.0).

![ICICIBANK 2021-05-31](images/039_ICICIBANK_2021-05-31_trade.png)

### 40. Trade: ICICIBANK, replay day 2021-06-24

Logged 2026-12-28, strategy `gfs`.

**Note:** 23rd june we enter at price crossing above 611. SL 586 or below. target should be (611-586)*3+611. but i would not take this trade as its very near the ATH. i might face a rejection at 640

**Discussion:** Skip is right, but the blocker is nearer than 640. Valid GFS 40 by the tool: dip low 44.99 on 23 Jun (right at the 45 limit), alert 24 Jun green with RSI up to 50.9; live monthly 67.0 / weekly 64.1. Playbook levels: buy-stop 610.28 from 25 Jun (called 611 OK), stop = alert low 598.91 (1.9%), not 586. 3R line 644.39; the 16 Jun high 622.65 is inside (R:R 1.09) and the pullback top 628.12 (4 Jun) gives only 1.57, so it is not even a warning trade: skip. With the wider 586 stop the 3R line is 686 and 622.65, 628.12, 637.80 and the 651.61 top all sit inside. The screen's 'value used' 71 / 63.38 were the completed May month and week to 18 Jun, not live.

![ICICIBANK 2021-06-24](images/040_ICICIBANK_2021-06-24_trade.png)

### 41. Trade: ICICIBANK, replay day 2021-08-02

Logged 2026-12-28, strategy `gfs`.

**Note:** the support near RSI 63.01. we cant be that stringent we might get some good trade as its passed ATH. i want to enter trade on 3rd aug if the price closes above 2nd aug high.

**Discussion:** Not a GFS 60 yet. Daily RSI 67.2 (29 Jul) -> 63.77 -> 63.01 (2 Aug) is still falling, and 2 Aug is red (O 657.99, C 655.45), so there is no alert candle; support is only shown by a green turn with RSI up. A 4-point dip from 67 has not tested 60, so keep the 57-63 band (missing by 0.01 is noise, but loosening it would make every pause a setup). The called entry (close above 661.84 on 3 Aug) sits 4 points under the 29 Jul top 666.12, the new ATH: with the 2 Aug low 651.89 as stop the 3R line is ~692 and 666.12 is inside (R:R ~0.4). Tradeable version: a new-high breakout, buy-stop above 666.12 with the stop at the alert low (risk ~2%, under 5%), no target, 3-candle trail from +1R; this is the 'breakout above the blocking high' variant we are still tracking. Monthly 69.8 / weekly 70.6 live OK.

![ICICIBANK 2021-08-02](images/041_ICICIBANK_2021-08-02_trade.png)

### 42. Trade: ICICIBANK, replay day 2021-08-02

Logged 2026-12-28, strategy `gfs`.

**Note:** i wont enter the trade yet. will wait for the support

**Discussion:** Agreed: 2 Aug is red with RSI still falling (63.01), so no alert. Wait for a green candle with RSI up after a dip into 57-63 (GFS 60), or a deeper dip to 38-45 (GFS 40). The 29 Jul top 666.12 sits just above, so whichever alert comes, check whether it is inside the 3R line; the alternative is a new-high breakout buy-stop above 666.12 with the stop at the alert low.

![ICICIBANK 2021-08-02](images/042_ICICIBANK_2021-08-02_trade.png)

### 43. Trade: ICICIBANK, replay day 2021-08-03

Logged 2026-12-28, strategy `gfs`.

**Note:** see 3rd, it took support (plan from 2 Aug: enter on 3 Aug if price closes above the 2 Aug high 661.84)

**Discussion:** Condition met: 3 Aug green (O 656.98 H 665.55 L 650.88 C 664.10), close above 661.84, daily RSI turned up 63.01 -> 66.53; live monthly 70.5 / weekly 72.3. By the tool's band it is not a GFS 60 (dip low 63.01, band 57-63: misses by 0.01, treated as an edge case, weaker). Playbook levels: 3 Aug is the alert, buy-stop above 665.55 from 4 Aug, stop 650.88; but the 29 Jul top 666.12 is 0.57 above, so as a normal GFS 60 it fails 1:3. Take it only as the new-high breakout variant: buy-stop just above 666.12 (~666.2), stop 650.88 (risk 15.3, 2.3% < 5%), no target, 3-candle trail from +1R; valid 2 days, cancelled if 650.88 breaks first. Buying the 3 Aug close (664.10) would be under the top and a day early.

![ICICIBANK 2021-08-03](images/043_ICICIBANK_2021-08-03_trade.png)

### 44. Trade: ICICIBANK, replay day 2021-08-03

Logged 2026-12-28, strategy `gfs`.

**Note:** on 4th if the price moves above 666, I would enter, with SL below 650, and target would be trailing SL.

**Discussion:** Matches the plan: new-high breakout off the 3 Aug confirmation candle. Buy-stop just above the 666.12 top (~666.2), stop 650.88 (risk ~15.3, 2.3% < 5%), no target, 3-candle trail from +1R (~681.5). Order valid 4-5 Aug, cancelled if 650.88 breaks first. Edge-case GFS 60 (dip low 63.01), so weaker.

**Outcome:** Filled 4 Aug at the 667.57 open (gap above 666.12), risk 16.69 (stop 650.88), +1R = 684.26 reached the same day (high 690.07, 1.35R). Playbook trail (stop under the lowest low of the last 3 candles, raised only, from +1R): 650.88 -> 666.80 (after 6 Aug) -> 667.90 (after 9 Aug); 11 Aug low 663.72 hits it: exit 667.90, +0.02R (breakeven). User held the original stop and was stopped 20 Aug (low 649.63 < 650.88): -1.0R. Lesson: once +1R is hit, start trailing; the trail turned a -1R loss into breakeven.

![ICICIBANK 2021-08-03](images/044_ICICIBANK_2021-08-03_trade.png)

### 45. Trade: ICICIBANK, replay day 2021-09-07

Logged 2026-12-28, strategy `gfs`.

**Note:** 07 sept is where i enter gfs60 support, will see for next move.

**Discussion:** 7 Sep is the dip into the GFS 60 zone, not an entry: daily RSI 68.54 (2 Sep) -> 65.15 -> 61.62, inside 57-63 ✓; live monthly 71.7 / weekly 69.6 ✓. But 7 Sep is red (O 693.44, C 689.59) with RSI falling, so no confirmation candle yet. Wait for the first green candle with RSI up (RSI not closing below 57), then buy-stop above its high, stop at its low. The 1 Sep top 706.81 (new ATH) will likely sit inside the 3R line; if so, use the new-high breakout: buy-stop above 706.81, stop at the confirmation low, risk <= 5%, trail from +1R.

![ICICIBANK 2021-09-07](images/045_ICICIBANK_2021-09-07_trade.png)

### 46. Trade: ICICIBANK, replay day 2021-09-08

Logged 2026-12-28, strategy `gfs`.

**Note:** 8th took support.

**Discussion:** Valid GFS 60 confirmation candle (tool signal too): dip to 61.6 on 7 Sep, 8 Sep green (H 695.22 L 687.77 C 693.49), RSI up to 63.6; live monthly 72.2 / weekly 71.0. Normal entry: buy-stop 695.22, stop 687.77 (risk 7.45, 1.1%), 3R line 717.57; the 1 Sep top 706.81 (and the 700-704 highs of 2-6 Sep) sit inside: R:R 1.56, skip as normal. Breakout variant: buy-stop above 706.81, stop 687.77 (risk ~19.1, 2.7% < 5%), no target, +1R ~725.9 then 3-candle trail. Order valid 9-10 Sep, cancelled if 687.77 breaks first.

**Outcome:** User skipped: '700 is very near' (the 2-6 Sep highs 700-704 and the 706.81 top inside the 3R line). Matches the playbook for the normal entry; the breakout variant above 706.81 was not taken.

![ICICIBANK 2021-09-08](images/046_ICICIBANK_2021-09-08_trade.png)

### 47. Trade: ICICIBANK, replay day 2021-10-04

Logged 2026-12-28, strategy `gfs`.

**Note:** gfs 40 is getting confirmation. enter: next day 677 above, SL 667, target 707, if the condition is met next day.

**Discussion:** Valid GFS 40 (tool signal): pullback from 61.25 (27 Sep) to 41.37 (1 Oct), held 40; 4 Oct green, RSI up to 45.8. Buy-stop 676.56 (called 677 ✓), stop 667.61 (called 667 ✓, risk 8.95, 1.3%), target 707.39 = the 28 Sep top / ATH (called 707 ✓): R:R 3.45. 3R line 703.41; the 27 Sep 703.88 and 17 Sep 706.43 highs sit just beyond it, so no warning. Weaker: weekly live 61.7 (60-62), and on 1 Oct the near-40 daily dragged it to 60.05 (precaution P2); target is a 703.9-707.4 triple-high zone, so take it at the target. Order valid 5-6 Oct, cancelled if 667.61 breaks first.

**Outcome:** Not filled: 5 Oct high 672.38 < 676.56 and low 665.50 broke the 667.61 stop first, so the order was cancelled, 0R. 6 Oct the weekly (live) fell to 59.1 < 60 (P2 came true).

![ICICIBANK 2021-10-04](images/047_ICICIBANK_2021-10-04_trade.png)

### 48. Doubt: ICICIBANK, replay day 2021-10-28

Logged 2026-12-28, strategy `gfs`.

**Note:** walk till 28th oct and see, do we get any setup for gfs

**Discussion:** 4 Oct order cancelled on 5 Oct (low 665.50 broke 667.61 before 676.56 traded). 6 Oct: daily RSI 41.0, weekly live 59.1 < 60, red: nothing. 7 Oct: green, RSI up 41.0 -> 48.1, weekly back to 62.1: a re-alert in the same pullback (not a tool signal; re-alerts not yet a rule): buy-stop 678.10, stop 667.04 (1.6%), pullback top 707.39 only 2.65R and the 703.9/706.4/707.4 highs sit inside the 3R line 711.28: skip. 11-22 Oct: RSI climbed 54 -> 70, broke the 707.39 top on the 18 Oct gap (710.85), no pullback, so no GFS entry. 25 Oct results gap to 769.5 (high 833.98, RSI 84). 28 Oct: RSI falling 78.9 -> 64.1, a GFS 60 dip may be starting; not in 57-63 yet. No tool signal 5-28 Oct.

![ICICIBANK 2021-10-28](images/048_ICICIBANK_2021-10-28_doubt.png)

### 49. Trade: ICICIBANK, replay day 2021-10-07

Logged 2026-12-28, strategy `gfs`.

**Note:** but this was a good place to take a trade. keep it logged in the journal (the 7 Oct re-alert after the 4 Oct order was cancelled)

**Discussion:** 7 Oct is a second confirmation candle in the same pullback: daily RSI low 41.0 (6 Oct), 7 Oct green, RSI up to 48.1, weekly live back to 62.1 (weaker), monthly 69.6. Buy-stop 678.10, stop 667.04 (risk 11.06, 1.6%). By the playbook it is not taken: re-alerts are not a rule yet, and the pullback top 707.39 gives 2.65R with 703.9/706.4/707.4 inside the 3R line 711.28. As a trade it would have been the warning-type GFS 40 (trail, no target). Evidence for adding re-alerts to the playbook (see also journal 35).

**Outcome:** Hindsight: filled 8 Oct at the 679.11 open (gap above 678.10), risk 12.07; the stop was never touched. With the 707.39 target: exit at the 18 Oct gap open 710.85, +2.63R. With the 3-candle trail from +1R (691.18, hit 11 Oct): held through the 25 Oct results gap, out 28 Oct at 767.99, +7.36R.

![ICICIBANK 2021-10-07](images/049_ICICIBANK_2021-10-07_trade.png)

### 50. Trade: ICICIBANK, replay day 2021-10-06

Logged 2026-12-28, strategy `gfs`.

**Note:** a setup is forming, weekly is 59.12 at the moment, but we should consider this. if it bounces, we get the confirmation. 680 entry and 667 is SL. 707 to 710 is target.

**Discussion:** 6 Oct itself: no setup (weekly live 59.1 < 60, red candle, RSI 41.0). If the next day is green with RSI up and the weekly is back above 60, it is a re-alert (rule added 2026-12-28): the 4 Oct order died on 5 Oct. Levels from that candle, not 680/667 fixed in advance. On 7 Oct: buy-stop 678.10, stop 667.04 (1.6%); target the pullback top 707.39 = 2.65R and the 703.9/706.4/707.4 highs sit inside the 3R line 711.28, so by the 1:3 rule it is still a skip (the warning-trade exception needs the top to give >= 1:3). With the called 680/667: 707-710 = 2.1-2.3R, also under 1:3.

![ICICIBANK 2021-10-06](images/050_ICICIBANK_2021-10-06_trade.png)

### 51. Trade: ICICIBANK, replay day 2021-10-07

Logged 2026-12-28, strategy `gfs`.

**Note:** but, lets try to enter here because weekly also took support on 60 and daily also around 40. a good gfs 40. why dont we take this as precautionary trade.

**Discussion:** Playbook verdict: skip (re-alert 7 Oct: pullback top 707.39 = 2.65R, highs 703.9/706.4/707.4 inside the 3R line 711.28; the warning exception needs >= 1:3). The user's case: double support, weekly bounced off 60 (59.1 -> 62.1) while daily held 40 (41.0). Reasonable confluence, but this call is made after seeing the move to 834, so it is hindsight. Proposed as a variant to test, not a rule yet: 'precautionary trade' = weekly RSI dipped to ~60 and turned up on the same candle that the daily turns up from 40; accept R:R >= 2.5 to the pullback top, half size, stop at the confirmation low, no target, 3-candle trail from +1R. If taken here: buy-stop 678.10, stop 667.04 (1.6%), +1R 689.16.

**Outcome:** Backtested 2026-12-28 (run gfs_precaution_*, 453 stocks, each signal its own trade, R before costs): rr 2.5-3 with the weekly turning up from 58-62 = 112 trades, +0.19R avg, PF 1.36, -14.8R without the best 5: the weakest group. rr 2.5-3 without that weekly turn = 101 trades, +0.52R, PF 2.10. rr >= 3 = 466 trades, +0.40R. So the weekly-60 confluence does not help: not adopted. Side findings: rr 2.5-3 overall is profitable (+0.34R), and the trail from +1R beat the fixed target in every group.

![ICICIBANK 2021-10-07](images/051_ICICIBANK_2021-10-07_trade.png)

### 52. Trade: ICICIBANK, replay day 2022-08-30

Logged 2026-12-29, strategy `gfs`.

**Note:** gfs 60 is forming. but i wont take trade, too close to ATH

**Discussion:** Skip is right, but for a different reason. GFS 60 signal: dip to 59.1 on 29 Aug, 30 Aug green with RSI up to 68.3; live monthly 69.8 / weekly 69.6. Buy-stop 861.96, stop 831.34 (risk 30.62, 3.6%). The 30 Aug candle already broke the old ATH (858.96, 18 Aug), so the entry is above every high: a new-high trade with no resistance overhead (valid under GFS 60's own rules, risk < 5%). The reason to skip: GFS 60 tested with no edge (+0.02R, PF 1.08) and is watch-only since 2026-12-28. Note: Yahoo-adjusted prices; raw 890.75 / 887.65.

![ICICIBANK 2022-08-30](images/052_ICICIBANK_2022-08-30_trade.png)

### 53. Trade: ICICIBANK, replay day 2022-09-05

Logged 2026-12-29, strategy `gfs`.

**Note:** this is again forming the setup. 05 sept is confirming the up move. but I would enter the next day only if the breakout happens, above 862, with trailing SL.

**Discussion:** Valid. GFS 60 confirmation candle 5 Sep (dip to 61.2, green, RSI up to 64.1; live monthly 69.3 / weekly 68.0). Normal entry 857.27 sits under the 30 Aug top 861.96, so the breakout version is the right one: buy-stop just above 861.96, stop 843.38 (5 Sep low; risk ~18.6, 2.2% < 5%), no target. Order valid 6-7 Sep, cancelled if 843.38 breaks first. Exit under the GFS 60 rule being tested: hold until weekly RSI (live) closes below 60, or daily RSI below 40 (backtest 2026-12-29: +0.88R / +0.96R per trade, PF 2.4-2.5); the 3-candle trail gave only +0.09R for GFS 60.

**Outcome:** Not filled: 6 Sep high 861.19 (0.77 short of 861.96), 7 Sep high 854.12; order expired, 0R. The tool's own backtest (normal entry, exit weekly RSI < 60) bought 6 Sep at 857.70 with stop 843.38, still open on 20 Sep. 8 Sep was a re-alert (buy above 871.69, stop 856.88), filled 9 Sep at the 880.74 gap open.

![ICICIBANK 2022-09-05](images/053_ICICIBANK_2022-09-05_trade.png)

### 54. Doubt: ICICIBANK, replay day 2026-11-20

Logged 2026-12-29, strategy `gfs`. Pointing at 2026-11-05.

**Note:** why 5th nov is not a gfs trade

**Discussion:** 5 Nov 2026 is the day GFS conditions switched ON, not a setup. Weekly went 59.8 -> 68.0 and monthly 59.0 -> 62.7 on the 5 Nov gap-up (1458 open, close 1500), with daily RSI jumping 61.9 -> 73.4. GFS buys a pullback after monthly and weekly are already above 60: daily dip to 38-43 (GFS 40) or into 57-63 (GFS 60) and a green turn. Daily RSI has stayed 73-81 since (lowest close 75.8 on 13 Nov), so no dip, no confirmation candle. A straight cross / breakout, same as 2 Feb 2021 (journal 33). Wait for daily RSI to come back to 57-63 (GFS 60) or 38-43 (GFS 40) while weekly and monthly stay above 60.

![ICICIBANK 2026-11-20](images/054_ICICIBANK_2026-11-20_doubt.png)

### 55. Doubt: TECHM, replay day 2026-12-30

Logged 2026-12-30, strategy `cup`. Pointing at 2026-10-16.

**Note:** Techm is also forming a cup pattern

**Discussion:** A cup formed in 2026 but it is not a setup now and our rules rejected it. Left lip 3 Feb 896.1 after a +35% rise; cup low 9 Mar 630.3 (30% deep); right lip 30 Jul 836.4 (93% of the left lip); about 24 weeks. Fails 3 rules: handle 53 days (limit 30), handle low 715.3 (12 Oct) below the cup midpoint 763.2 (must stay in the upper half), and the low came early (19% of the width: fast drop, long climb). Breakout already happened: 16 Oct gap candle closed 887.7 above the right lip (buy above 891.1, stop 838.1, 6% risk); first close above the left lip 21 Oct 909.8; high 978.9 on 15 Dec; 906.3 on 30 Dec. What forms now is a 2-week pullback from 978.9: too early for a new base (needs 7+ weeks). Looser variants (handle up to ~50 days, or cup without handle) would have caught it: on the test plan in docs/research/cup_variations.md. Check any cup: scripts/cup_scan.py --explain TECHM:2026-02-03

![TECHM 2026-12-30](images/055_TECHM_2026-12-30_doubt.png)
