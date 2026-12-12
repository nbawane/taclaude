# GFS in other videos: what is said about entries at 40 and at 60 (2026-12-13)

Question from the user: GFS is not only the pullback to 40. **The pullback to 40 is the "value buy"; daily RSI at 60 is
"advanced GFS".** The lesson video (`gfs_lesson_transcript_en.md`, `-2uZSqKKrFQ`, checked in full to 14:31) teaches only
the 40 entry and twice calls it "basic GFS" (12:43, 13:11), which suggests there is more elsewhere.

Searched YouTube and the web for other GFS videos and read the transcripts that could be fetched (auto-generated Hindi
captions; YouTube later blocked further requests from this machine). Translations of the key passages are mine.

## Result in one line

No video found uses the words "advanced GFS" or "value buy". But Malkan's own 41-minute video teaches the idea behind
a 60 entry: **in a strong uptrend daily RSI stays between 60 and 80 and takes support at 60, and support at 60 is a
buying opportunity that moves fast**. Put together with GFS (monthly and weekly above 60), that is the 60 entry the user
describes. One third-party video shows exactly that combination as a "second entry".

## Videos checked

| Video | Who | What it says about GFS entries |
| --- | --- | --- |
| [`-2uZSqKKrFQ`](https://www.youtube.com/watch?v=-2uZSqKKrFQ) GFS lesson (our spec) | Malkan | 40 entry only; "this is basic GFS" |
| [`nb19-CpMSLk`](https://www.youtube.com/watch?v=nb19-CpMSLk) "Powerful GFS, RSI Strategies for Intraday and Swing Trading" (41 min) | Malkan | RSI ranges incl. **support at 60 in a strong uptrend = buying opportunity** (8:20–11:40); GFS 40 entry (20:05–40:00); 40 can be 39–42; re-enter after a stop-out; Nifty June 2024 election example. Full transcript: `gfs_malkan_rsi_strategies_hi.md` |
| [`W1HrDl70Lhk`](https://www.youtube.com/watch?v=W1HrDl70Lhk) "5 Star RSI Strategy" | third party, credits Malkan | Shows a **"second entry" where daily RSI takes support at 60** with monthly and weekly above 60; buy above the candle, stop below it (about 8:20). Captions are poor. |
| [`VYswk6t8N5s`](https://www.youtube.com/watch?v=VYswk6t8N5s) "Swing trading using RSI" | third party, credits Malkan | 40 entry; calls it a retracement trade with small risk |
| [`x71iUuQsSg4`](https://www.youtube.com/watch?v=x71iUuQsSg4) "GFS by Vishal Malkan, 40-60 RSI strategy" | third party | 40 entry |
| [`hr8LXg7LJcA`](https://www.youtube.com/watch?v=hr8LXg7LJcA) stock selection / scanner | third party | scanner for monthly and weekly above 60, daily near 40 |
| [`ezv9eilT8Hk`](https://www.youtube.com/watch?v=ezv9eilT8Hk) intraday | third party | intraday use; mentions RSI taking support near 60 in passing |
| [`IYgay1JHksw`](https://www.youtube.com/watch?v=IYgay1JHksw) "5 Star RSI tested 100 times" | third party | 40 entry; captions unreadable in places |
| `KGi8g1YM6Mw`, `FieB7BmxkBo`, `ztohG37uGj8`, `Iwtm0Bs58Lk` | various | nothing on a 60 entry (short or off-topic captions) |
| `xNaKfT91bzU` GFS Implementation Workshop, `AyLPV3yfg-A`, `Be83QLLmOnY`, `bHiJHmt1Gek` (60 40 RSI Strategy), `fLt_t4qomeo` (RSI ka Magic) | — | could not be fetched (unplayable, unavailable, or blocked) |

## Key passages (Malkan, `nb19-CpMSLk`)

**RSI ranges (8:20–9:10).**
> "When the market is in an uptrend it follows 40–80. There is a normal uptrend, going up slowly, and a strong uptrend,
> going up fast: that will follow **60–80**, it stays in this range and **moves taking support at 60**. So **if it takes
> support at 60, I get a buying opportunity there** — even to buy calls, because it's a strong uptrend, it will go fast.
> A normal downtrend is 60–20 and a strong downtrend is 40–20... The most common range of the four is 40–60: sideways."

**Bank Nifty example (11:10–11:40).**
> "It stopped at 60 for a few days, then crossed, so it became more bullish, and then **it made 60 its support**: a
> straight strong uptrend... this whole stretch is running 60–80, a full strong uptrend."

**GFS entry as taught in the same video (21:50–22:35).**
> "Entry conditions: monthly above 60, weekly above 60, daily near 40 — sometimes 39, 41, 42 — and from there a green
> candle gives me an alert candle. Entry above it, stoploss below it, and the first target is RSI 60. If 60 is crossed,
> then a trailing stoploss."

**Re-entry (36:30).**
> "Sometimes after the entry it makes one new low and stops you out, but then it goes back up, so you re-enter."

## What this means for our spec (proposal, not yet built)

| Entry | Name | Conditions (monthly and weekly RSI above 60 in both) | Source |
| --- | --- | --- | --- |
| A | **Value buy** (basic GFS) | Daily RSI pulls back to about 40 and holds; first green candle; buy above it, stop below it | Lesson video; `nb19` 21:50 |
| B | **Advanced GFS** (60 support) | Daily RSI pulls back to about 60 and holds it (strong uptrend, 60–80 range); first green candle at the turn; buy above it, stop below it | `nb19` 8:20–11:40 (range idea); `W1HrDl70Lhk` 8:20 (as a GFS entry); the user |

Open points for entry B, to settle with the user before building:
1. How close to 60 counts as "support at 60" (for example a daily low of RSI between 55 and 62 without a close below
   55)?
2. Is a first close above 60 after time below it (the user's 26 Jul 2018 Nifty Bank call) also an advanced entry, or
   only the hold of 60 after being above it?
3. Target and exit: the video's trailing stop under the last 3–5 candles once above 60 applies from the start?
