# Bollinger Bands strategy: spec (source of truth)

Written 2026-12-12. The rules come from Vishal Malkan's Bollinger Bands course (video `qqKt3Ulmc3g`, translated in
[`../research/bbands_course_transcript_en.md`](../research/bbands_course_transcript_en.md)), his related videos
([`../research/bbands_related_transcripts_hi.md`](../research/bbands_related_transcripts_hi.md)), and recognised books
for the points the videos leave open or get wrong
([`../research/bbands_open_questions_sources.md`](../research/bbands_open_questions_sources.md)).

**Where the video and a book disagree, this spec follows the book.** Each such choice is marked **Book** below.

The earlier rules (buy back above the lower band, sell back below the upper band) are parked:
[`parked/bbands_v1.md`](parked/bbands_v1.md).

| | |
| --- | --- |
| Code | `src/niftyta/backtest/bbands_video.py` (rules and simulation), `src/niftyta/strategies/bbands.py` (tester, charts) |
| Settings | `config/strategies.yaml`, block `bbands_video` |
| Tests | `tests/test_bbands_video.py` |
| Where to see it | Strategy tester → "Bollinger Bands (squeeze, W bottom, dual band)", then the charts and the replay |

## 1. Common ground

| Item | Rule | Source |
| --- | --- | --- |
| Bands | 20-day simple moving average (middle band) ± 2 standard deviations, on daily closes. Don't change them. | Video 1:50, 28:06; Bollinger |
| How much stays inside | About **90%** of closes, not 95% as the video says. Make no statistical claims from the bands. | **Book** (Bollinger's rules) |
| Trend | Above the middle band = uptrend, below = downtrend. | Video 3:09; Bollinger: the middle band describes the intermediate trend |
| Touching a band | Not a signal by itself. A close outside a band is at first a **continuation** signal. | **Book** (Bollinger) |
| Second indicator | RSI 14 for momentum (video). For confirmation use a **volume** indicator, not a second momentum one. | Video; **Book** (Bollinger) |
| Direction | Long trades only (NSE cash, no shorting). Short setups (squeeze down, M top) are marked on the chart and in the commentary but not traded. | Our choice |
| Data | Signals use the day's close; orders fill on later days. Weekly values come from the last **completed** week. | Our rule (no lookahead) |
| Position | One trade at a time, all the capital, costs from `config/costs.yaml`. A setup that comes while a trade is open is skipped and listed as such. | Same as GFS |

## 2. Setup A: squeeze breakout

From lessons 2, 5 and 7 (10:42, 35:01, 58:35) and the ET Now clip.

| Step | Rule | Source |
| --- | --- | --- |
| Band width | BandWidth = (upper − lower) ÷ middle. | Bollinger |
| Squeeze | BandWidth at its **lowest of the last 125 trading days** (about six months). The video says only "tight bands for a long time". | **Book**: Bollinger, "near the low end of its six-month range" |
| Breakout window | The breakout must come within **20 days** after a squeeze day. "Not before the squeeze, not without a squeeze." | Video 58:35 (window length is ours) |
| Alert candle | The **first** close above the upper band in that window, with **RSI above 60**. | Video 26:29, 38:21 |
| Entry | Buy stop just above the alert candle's high, live for 2 days. Cancelled if the alert candle's low breaks first. | Video: "enter on the next candle"; buy stop as in GFS |
| Stoploss | The alert candle's low ("one candle"). | Video 26:29 |
| Exit | Default: the **first close back inside** the upper band, sell at the next open. Option: hold until daily RSI closes below 60 (lesson 3b). | Video 26:29, 43:46 |
| Volume | Every alert shows its volume ÷ 50-day average and Chaikin Money Flow (20). Two optional filters to compare: volume ≥ 1.5× (O'Neil, reported) and money flow above 0 (Bollinger). Off by default because the video does not use volume as an entry rule. | **Book** (Bollinger: confirm with a volume indicator); O'Neil |
| Head fake | A break one way that reverses the other way. Not filtered; the stop handles it, and the replay shows it. | **Book** (Bollinger) |
| Mirror | First close below the lower band after a squeeze: marked "Squeeze down" with its RSI (the video shorts only below RSI 40), not traded. | Video |
| Not used | The video's first target (height of the consolidation added to the breakout) — the band-walk exit replaces it. | — |

## 3. Setup B: W bottom (outside-inside)

From lessons 1 and 6 (6:10, 48:49). The video buys early; **the book entry is used**.

| Step | Rule | Source |
| --- | --- | --- |
| First low | A day whose low is **below the lower band** ("outside"), and lower than every low after it until the second low. | Video; Bollinger (W bottoms) |
| Peak | The highest high between the two lows. | Video ("the middle of the W") |
| Second low | The lowest point after the peak, with its low **inside** the lower band, **within 4%** of the first low (it may be a little lower), **5 to 60 trading days** after the first low. | Video; **Book**: Bulkowski (4% limit, lows usually weeks apart) |
| Entry | **When price closes above the peak** (confirmation): buy at the next open. The video buys on the first green candle after the second low; Bulkowski found that buying before confirmation failed about 48% of the time. | **Book** (Bulkowski) |
| Stoploss | Below the second low. | Video |
| Target | **Measured move**: peak + (peak − lower of the two lows). The video's target, the peak itself, is already passed at the book entry. | **Book** (Bulkowski) |
| Detection | The pattern is only known on the confirmation day. The W1 and W2 dots are drawn on their own days but **appear only on the confirmation day**, in the replay too. The second low must be at most 40 days before confirmation. | Our rule (no lookahead) |
| Mirror | M top: first high above the upper band, second high inside it within 4%, close below the trough between them. Marked "M top", not traded. | Video |

## 4. Setup C: dual band (father-son)

From lesson 3 (16:13). Weekly is the father, daily the son: about five times apart, as Elder's Triple Screen advises.

| Step | Rule | Source |
| --- | --- | --- |
| Weekly trend | Last completed week closes **above** its 20-week middle band, the middle band is **higher than 4 weeks earlier**, and the week's high touched the weekly upper band within the last 8 weeks (a real uptrend). | Video; Elder (trade the higher timeframe's trend) |
| Weekly pullback | That week's low is at or within **1%** above the 20-week middle band. No book gives a number; tune it on the charts. | Our choice |
| Daily dip | A daily low at or below the daily **lower band** within the last 3 days. | Video |
| Trigger | A **green** daily candle (close above open). The video names hammer, spinning top or outside-inside; a green candle is the simplest common form. | Video (simplified) |
| Entry | Buy stop above that candle's high, live 2 days, cancelled if the dip low breaks. | As setup A |
| Stoploss | The lowest low of the dip (last 3 days). | Video |
| Exit | Daily **close at or above the upper band**, or the last completed **week closes below its middle band** (trend lost). Sell at the next open. | Our reading of the video (the video gives no exit) |

## 5. Trading the three together

- Setting **Setups to trade**: all three (default), or one at a time to compare them.
- If two setups fire on the same day, the first in the order squeeze → W bottom → dual is used.
- A setup that comes while a trade is open, or while an earlier order is still live, is skipped and listed.

## 6. What the charts show (Strategy tester)

- Monthly, weekly and daily charts with their own bands (middle band orange) and RSI (green above 60).
- **Daily background:** darker blue = squeeze day (band width at its 125-day low); lighter blue = a squeeze within the
  last 20 days, so a breakout would count.
- **Markers:** blue dot "squeeze" where a squeeze starts; green square "Squeeze", "W", "Dual" = a long setup on that
  day (grey "(in a trade)" if skipped); blue W1/W2 dots = the W's lows; orange = short setups (Squeeze down, M top,
  M1/M2), marked only. Buy and sell arrows show what actually happened.
- **Checklist** for the hovered day: band width and squeeze, where the close is against the bands, RSI > 60, volume
  ÷ 50-day average, money flow, weekly close against its middle band.
- **Signals table** under the trades: every setup, its stop and target, RSI, volume, and what happened.

A marker never shows the outcome on the signal day: a fill or a miss is only known later, so in the replay you see it
when the buy arrow appears (or doesn't).

## 7. Learning mode (replay)

Above the charts, a commentary box explains each replay day: squeezes, breakouts with RSI and volume, each W's lows and
confirmation, dual-band setups, short setups, and every buy and sell with its reason, return and R. Older events are
listed under "Earlier".

With **Pause at setups** ticked, Play stops on every setup day. Decide buy, wait or skip, write it down with your entry,
stop and target, then step forward to see what happened. See [`../charts_and_replay.md`](../charts_and_replay.md).

## 8. First results (NSE:NIFTY1!, Nov 2016 to Nov 2026, default settings)

Only one instrument, so treat it as a check that the rules work, not as evidence.

| Setups | Trades | Result |
| --- | --- | --- |
| All three | 41 | 46% winners, profit factor 1.31, +12.7% in ten years |
| Squeeze only | 13 | average −0.53R |
| W bottom only | 29 | average +0.17R |
| Dual band only | 5 | average −0.23R |

Next: run all stocks (saved as a run record, compared in `docs/results/runs.csv`) and compare the options: exit on band
versus RSI, the volume filters, and the W bottom's video entry versus the book entry.

## 9. Open points

- The video's own W entry (first green candle after the second low, target the peak) is not built; only the book
  entry is. Add it as an option if you want to compare the two.
- Candle patterns (hammer, spinning top) for the dual-band trigger are simplified to a green candle.
- The 20-day breakout window, the 1% weekly band distance and the dual-band exit are our choices: no source gives
  numbers.
- O'Neil's volume figure is "Reported" (not checked in the book).
