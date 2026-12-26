# Vishal Malkan on entry and exit in GFS

Collected 2026-12-25 from his videos (transcripts in Hindi, read in the original; quotes translated). Complements the
spec's rule table (`docs/strategies/gfs_spec.md`, lesson video `-2uZSqKKrFQ`) and
[`malkan_advanced_gfs.md`](malkan_advanced_gfs.md).

## Entry (consistent in every video)

| Rule | Where |
|---|---|
| Monthly RSI above 60, weekly above 60, daily near 40 ("39, 41, 42"); the first green candle at the turn is the **alert (signal) candle** | lesson 3:32–4:30; [nb19-CpMSLk](https://www.youtube.com/watch?v=nb19-CpMSLk) 21:50; [7Y-9g1M2hFc](https://www.youtube.com/watch?v=7Y-9g1M2hFc) 11:30 |
| **Buy above the alert candle's high**, **initial stop below its low** | lesson 4:47; [5Aoyw_sG_88](https://www.youtube.com/watch?v=5Aoyw_sG_88) (Setup 1, Targets); 7Y-9g1M2hFc 11:00, 12:40 |
| Take it only if reward to risk is at least **1:3** ("one candle of risk against three to five candles of target"; examples 1:5) | lesson 11:25; 7Y-9g1M2hFc 11:20, 18:30 |
| Know entry, stop and size before entering; size from the rupee risk | lesson 11:04; [ctBtClaBdk0](https://www.youtube.com/watch?v=ctBtClaBdk0) 3:16–4:50 |
| After a stop-out, re-enter if a new GFS signal comes | nb19 36:30 |

## Exit: what he says, and in how many ways

| Exit | What he says | Where |
|---|---|---|
| **Initial stop** | Below the alert candle's low: "the reason for the trade is gone". | everywhere |
| **First target** | Daily RSI back to 60, which is the recent swing high or the previous resistance. "Target achieved" in most of his examples. | lesson 4:57, 6:07; nb19 22:35; 7Y-9g1M2hFc 11:40, 12:50 |
| **Trail once past 60** | "It doesn't stop at 60": trail under the last 3 to 5 candles. | lesson 5:25, 9:14; nb19 22:35 |
| **Trail once in profit by a percentage** (newer to us) | Swing trade (5–7 days, aiming at 10–15%): once **5% in the money**, switch to a trailing stop of the **2-day or 3-day low**, or the hourly chart's 60/40 range shift. 3% for a quick trade, 7% for positional. "Slightly discretionary, not 100% rule based." | 5Aoyw_sG_88 |
| **Time stop** | Swing trade on the daily chart: if nothing happens in **5–6 candles**, exit. Less needed when RSI is above 60 (momentum). | ctBtClaBdk0 9:11–11:00 |
| **Fixed target or money target** | Swing 4–5%, positional 10–15% (sometimes 20%); or a weekly or monthly rupee target. | ctBtClaBdk0 12:52–13:48 |
| **Event exit** | Before major events (budget, elections, Fed), exit or hedge a big position. | ctBtClaBdk0 11:29–12:52 |
| **Psychological exit** | Not fit (illness, family issues, burnout): exit and take a break. | ctBtClaBdk0 13:48–15:40 |
| **Range shift / resistance at 60** | In a long trend he exits futures when daily RSI rests or resists at 60 (a red candle there) or when the range shifts down, then buys again on the next GFS, advanced GFS or re-cross of 60. | [07aqVQ9GNh8](https://www.youtube.com/watch?v=07aqVQ9GNh8) 18:11, 26:18; [p5dywcojg1s](https://www.youtube.com/watch?v=p5dywcojg1s) 4:45 |

## Advanced GFS (60)

No separate exit is given. He says it "bounces" from 60, calls it very low risk, and pyramids into it. In examples the
exit is the trailing stop or the range shift. The entry is the same alert-candle logic.

## Expectations he sets

- "10 trades, 5 wins, 5 losses" and "even at a 30% strike rate it's profitable" at 1:3 (7Y-9g1M2hFc 17:30–19:30).
- Exits are partly discretionary; an algorithm "can't do" his reading of the chart (5Aoyw_sG_88).

## Compared with our tests

| His exit | In our code |
|---|---|
| RSI 60 target, then trail 3–5 candles | `gfs_video.py` (the spec) |
| Trail under 3 or 5 candles from the start | `trail_3`, `trail_5` |
| **Trail after +5% (2- or 3-day low)** | not tested |
| **Time stop after 5–6 days** | not tested |
| Fixed % target (swing 4–5%) | only as `target_2R` (in R, not %) |
| Our RSI < 55 and weekly < 60 exits | ours, not his |
