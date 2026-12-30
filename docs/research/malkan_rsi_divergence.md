# Vishal Malkan on RSI divergence

Source: [RSI का सबसे Powerful Strategy](https://www.youtube.com/watch?v=kVIvcn7T44o) (Malkansview, 45 min, Hindi,
"1 million party" masterclass; part of his RSI playlist). Transcript read in full on 2026-12-25. Times in brackets.
Summary in our words; quotes translated.

## The idea

RSI is a speedometer: 0–100, below 40 bearish, above 60 bullish, 40–60 sideways (2:44). Before a car makes a U-turn
it slows down while still going the same way. Divergence is that slowing: price keeps going the same way, RSI does
not (3:19–4:45). After a divergence the market makes a U-turn or turns sideways ("right turn"), never straight on
(10:03).

## The rules

| | Rule | Time |
|---|---|---|
| Types | **Regular bullish** in a downtrend: price lower low (A to B), RSI higher low. **Regular bearish** in an uptrend: price higher high, RSI lower high. Both are counter-trend ("contra") trades. | 4:55–6:51 |
| What to compare | **Close to close**, because RSI is calculated on closes. Decimals count (37.72 then 38.89 is a divergence). | 6:02, 33:48 |
| Finding it | Mark the highest RSI and the highest price (or lowest for bullish). If they are not on the same candle, there is a divergence. | 8:16–12:56 |
| Length ("10x nugget") | **The shorter, the stronger.** At least 3 candles (down, up, down). Best within **3 to 10 bars**; he also says 6–8. 15, 20, 50 bars is diluted; a high in April and another in October "won't work". | 13:38–14:36, 17:07, 18:21 |
| Where | At the extremes (bearish 70–80+, bullish 20–30) divergences show up, but reverse divergences there cancel them or the effect is short. **The most powerful bearish divergence comes near 60, the most powerful bullish near 40.** | 14:39–15:29, 21:12 |
| Confirmation | Wait for a candle in the new direction: a bullish (green) candle for a bullish divergence, a red candle for a bearish one. Enter above its high (bullish) or below its low (bearish). | 21:50–22:15, 25:00 |
| Stop | Below the low of the confirmation candle or the divergence candle, whichever is lower (shadow included). | 22:15, 25:13, 35:26 |
| Target | **Point C: the swing between A and B** (for bullish, the high between the two lows). Once reached, "job done, trade over"; do not get greedy. Exit at least 35–50% there; trail the rest if you like. | 22:29–23:14, 37:00–37:18 |
| Take it or not | Only if reward to risk is good: his examples are 1:3 and 1:4 ("right 5 times in 10 and I still make money"). | 23:16–24:30 |
| Timeframe | A divergence seen on the weekly chart is traded on the daily: wait for a daily close beyond the level, then enter. | 29:33–30:34, 34:40–35:12 |
| Trailing | In between, raise the stop under each new swing low (small segments), or under a gap. | 36:21–36:52 |

## The "seven-star" version (his favourite setup)

**Monthly RSI above 60, daily RSI near or below 40, and a bullish divergence on the daily** (37:39–38:30).
- The target is **doubled** (twice the A-B-C target), with the same stop (38:36–38:44).
- If one divergence fails and price makes a new low, keep trying as long as there is a divergence and the monthly
  stays above 60: "second attempt, third attempt; that's how a pro trader is made", with the risk controlled (41:00–41:44).
- Extra confirmations that add stars: loud move, candle pattern, **pro gap**, hammer, existing support (17:28).

## Compared with our divergence detector (the RSI divergence page was removed 2026-12-29)

| | Malkan | Our scanner (`src/niftyta/indicators/divergence.py`) |
|---|---|---|
| Price points | closes | lows and highs (close optional) |
| Swing detection | the lowest or highest point, 3+ candles | pivots with 5 bars on each side |
| Distance between A and B | 3–10 bars | 5–60 bars |
| Level | strongest near 40 (bullish) and 60 (bearish) | any level |
| Hidden divergence | not in this video (he mentions "reverse divergence" for another class) | included |
| Target | point C, doubled when monthly > 60 | none |

So our scanner finds slower, longer divergences than the ones he trades, and would miss most 3–10 bar ones.
