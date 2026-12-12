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
| 8 | 2026-12-13 | trade | Nifty Bank | gfs | 2019-03-11 | pending: exit to be chosen, then graded |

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

**Discussion:** Context on 11 Mar: monthly RSI 62.75 (Feb), weekly 61.0 (week to 8 Mar, the first weekly close above 60 after 54.2), daily RSI 67.2 after crossing 60 on 5 Mar. Price closed above the January high 27,754, a range breakout. Type: breakout in GFS conditions (like trade 5), not GFS 40 or GFS 60. Entry: buy stop above the 8 Mar high 27,811.35; 11 Mar opened at 27,840.10, already above it, so filled at the open 27,840.10. Stop 27,645.40 (8 Mar low): risk 194.7 points, 0.70%, a tight stop under one small candle; wider choices are the 5 Mar breakout candle low 26,958 or the 27 Feb swing low 26,719. Per P1 the weekly is only one close above 60 (61.0, below 63). Exit still to be chosen.

**Outcome:** pending: exit to be chosen, then graded

![Nifty Bank 2019-03-11](images/008_Nifty_Bank_2019-03-11_trade.png)
