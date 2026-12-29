# GFS (Grandfather, Father, Son): SPECIFICATION

**This file is the source of truth for the GFS strategy** (from 2026-12-12). The rules come from the video lesson
https://www.youtube.com/watch?v=-2uZSqKKrFQ (transcript: `docs/research/gfs_lesson_transcript_en.md`). If the code,
the config or a report disagrees with this file, the code is wrong. Do not change the rules without the user's
approval.

The earlier spec (35 to 45 pullback zone, RSI divergence mode, 2.5R target or scale-out exits) is **parked** in
`parked/gfs_spec_v1.md`.

## Rules from the video

| # | Rule | Video |
| --- | --- | --- |
| 1 | Grandfather = monthly, Father = weekly, Son = daily. The same rules work one step lower (weekly, daily, hourly). | 0:29 |
| 2 | RSI 14. Monthly RSI above 60 and weekly RSI above 60 ("higher time frame rules"). | 0:59, 3:18 |
| 3 | Daily RSI pulls back to 40 and **holds**: it takes support at 40 and turns. | 3:32 |
| 4 | Do **not** buy when daily RSI has gone below 40, or while it is crossing 40. | 11:57 |
| 5 | The signal (trigger) candle is the **first green candle** at the turn from 40. | 4:30 |
| 6 | Entry above the signal candle's high. Stoploss below the signal candle's low. | 4:47 |
| 7 | Target: the first resistance, daily RSI back to 60, which is the recent swing high. | 4:57, 6:07 |
| 8 | Reward to risk must be at least **1:3**. Below 1:3, skip the trade. | 11:25 |
| 9 | If it goes past 60, trail the stoploss under the last **3 to 5 candles**. | 5:25, 9:14 |
| 10 | Size every trade from the risk: know shares, entry, stop, risk in rupees and target before entering. | 11:04 |

## How the code makes these exact

The video leaves some points open. These are the choices in `src/niftyta/backtest/gfs_video.py`. Every number is in
`config/strategies.yaml` under `gfs_video` and can be changed in the tester's sidebar.

| Point | Choice | Why |
| --- | --- | --- |
| Which monthly and weekly candle | **Live** (default since 2026-12-26): the candle still forming, as it stood at the day's close. Setting `htf_reading: completed` uses the last completed candle before the day instead | Malkan reads live charts ("monthly hasn't gone above 60 yet, but we're still mid-month", ID0hqTTYNgw 1:36; his Chartink scans use the forming candle). No look-ahead either way: only data up to that close. Research: docs/research/malkan_advanced_gfs.md. |
| Where the pullback starts | The last day daily RSI closed at or above 60, within the last 60 days | Rule 3 describes a fall from the strong zone back to 40 |
| "Holds at 40" | From that day to the signal, daily RSI never closes below 40, and its lowest close is 43 or less | Rules 3 and 4. "Near 40" needs a number: 43 (the user, 2026-12-28; was 45). |
| First green candle | Close above open, daily RSI higher than the day before, and no earlier such candle since the pullback's RSI low | Rule 5. One signal per pullback. |
| Entry order | Buy stop at the signal candle's high, live for the next 2 days, cancelled if the signal candle's low breaks first. If the day opens above the stop, the fill is at the open. | Rule 6. The video gives no expiry; 2 days is carried over from the parked spec. |
| Target price | The highest high from the start of the pullback to the signal candle (the swing high) | Rule 7 |
| 1:3 check | (target − signal high) ÷ (signal high − signal low) ≥ 3, checked at the signal candle | Rule 8. A gap above the stop can make the real ratio lower. |
| When trailing starts | At the close of the first day daily RSI closes at or above 60. From the next day the target is dropped. | Rule 9. If price reaches the target before RSI closes at 60, the trade exits at the target. |
| Trailing stop | Lowest low of the last 3 days (setting: 3, 4 or 5), only ever raised | Rule 9 |
| Same day stop and target | Stop first | Conservative |
| Sizing in the tester | One position at a time, all capital, whole shares, with costs and slippage | Rule 10 needs a risk-per-trade setting; not added yet |

## First results (2026-12-12, defaults, whole history, costs included)

| Test | Result |
| --- | --- |
| NSE:NIFTY1! | 13 signals in 10 years, 3 passed 1:3, 2 trades (one stop, one target) |
| Nifty 500 stocks, each on its own | 299 trades, 28% winners, profit factor 1.16, average +0.04R, median −1.06R |

These are a first look, not a verdict: one setting, today's Nifty 500 list (survivorship bias), Yahoo prices.

## Precautions

Situations where the rules can mislead, with what to do and how to replay them: [`gfs_scenarios.md`](gfs_scenarios.md)
(P1: weekly RSI hugging 60).

## Two entries: value (40) and advanced (60)

Added 2026-12-13 with the user. The lesson video teaches only the 40 entry and calls it "basic GFS"; Malkan's other
video ("Powerful GFS, RSI Strategies", `nb19-CpMSLk`, 8:20–11:40) says a strong uptrend runs in the 60–80 RSI range and
"takes support at 60", which is a buying opportunity. Sources: `docs/research/gfs_related_videos.md`.

| | Value buy (basic GFS) | Advanced GFS |
| --- | --- | --- |
| Monthly and weekly RSI | above 60 (live, the candles still forming) | same |
| Daily pullback | from the last close at or above 60, falls to **43** or lower (was 45), never closes below **38** (video: 40; Malkan's other video allows 39–42; 38 chosen with the user after Nifty Bank, 17 May 2019) | from the last close at or above 63, lowest RSI between **57 and 63**, never closes below 57 |
| Signal | first green candle with daily RSI up | same (it may close back above 63) |
| Also (40 cross) | daily RSI dips under 40, never below 38, then closes back above 40 on a green candle: that candle is the signal (added with the user, Nifty Bank May 2019) | — |
| Entry, first stop | buy stop above the signal high (2 days, cancelled if its low breaks), stop below its low | same |
| Re-alert | if that order dies (cancelled, expired or stopped out), the next green candle with RSI up in the same pullback is a new signal with its own levels (setting `realert`, on; added with the user 2026-12-28) | — (not yet) |

Code: `backtest/gfs_advanced.py` (`advanced_signals`, exit comparison). First exit comparison: `scripts/gfs_exits.py`,
saved in `docs/results/gfs_exits_*`. In the Strategy tester (GFS): **Entries** (both, value only, advanced only) and **Exit** (default: hold until weekly RSI drops below 60; the video's own exit is the last choice and uses value entries only). Charts mark GFS 40 and GFS 60 signals, and the replay commentary explains each one.
