# GFS scenarios: precautions

Situations seen on the charts where following the GFS rules mechanically can mislead. Each has the case, what to do,
and how to replay it. Add new ones as they come up. The rules themselves are in [`gfs_spec.md`](gfs_spec.md).

These precautions are judgement, not yet tested. A test that would settle each one is listed with it.

## P1. Weekly RSI hugging 60 (the father is undecided)

**Seen on:** Nifty Bank, mid-May to late July 2018 (saved 2026-12-13).

**What it looks like**
- Monthly RSI is clearly above 60 (67 to 73): the grandfather is bullish.
- Weekly RSI stays between about 56 and 62 for about 11 weeks, crossing 60 almost every other week. Values of the
  last completed week: 61.2, 56.1, 58.8, 61.6, 59.1, 58.8, 61.3, 56.9, 58.0, 61.4, 60.7.
- Price moves sideways between about 25,900 and 27,000, below the January 2018 high near 27,600.
- The daily background switches on and off week by week, because the rule only checks "last completed week > 60".
- Daily RSI drifts around 50–60 and never pulls back to 45, so no GFS setup forms.

**Why it matters:** "Above 60" decided by a few tenths of a point is not real strength. A mechanical rule would allow
trades in the weeks that happen to close at 60.2 and refuse them at 59.8.

**What to do**
1. Treat weekly RSI between 55 and 62 as **wait**, not yes. Count the father as bullish only when it is clearly above
   60, for example **two completed weeks in a row above 60**, or **one week at 63 or more**.
2. Let price resolve it:
   - **Up:** a weekly close above the range high, with weekly RSI rising into the mid-60s. GFS is fully on.
   - **Down:** weekly RSI back to 55 or lower. GFS is off; stay out.
3. Check the son while waiting. No daily pullback to about 45 means there is nothing to do anyway.
4. If you trade inside this zone at all, use a smaller size: only the grandfather has confirmed.

**What happened in 2018:** it resolved upward. In early August the weekly RSI reached 66, and price broke above
27,600 to about 28,300. A GFS signal then came on 6 Sep 2018 (monthly 73.5, weekly 66.7, daily pullback low 41.4,
skipped at reward 1:2.7), right before the IL&FS fall took daily RSI to 20 by 24 Sep. So even a clear father is no
protection against a sharp fall.

**Replay it:** Strategy tester → GFS → Nifty Bank → ⏵ Replay → Jump to 2018-05-01, and step through to mid-August.
Then continue to September for the signal and the fall.

**To test:** in the behaviour study (`scripts/gfs_behaviour.py`), split pullbacks by weekly RSI 60–63 against above
63, and by the number of weeks in a row above 60. Then check whether "held 40", "higher after 20 days" and the median
return improve with a clearer father.

## P2. Daily RSI near 40 drags the weekly down to 60 (GFS 40 is the fragile entry)

**Seen on:** ICICIBANK, 18–30 Mar 2021 (journals 34–37, saved 2026-12-27).

**What it looks like**
- Monthly RSI is clearly above 60 (64–67). Weekly RSI, read live, is only 62 and falls with the daily: 62.1 on
  19 Mar, 59.0 on 22 Mar, 57.8 on 24 Mar, 58.6 on 25 Mar, back to 62.1 on 30 Mar.
- Daily RSI hovers at 39–44 for two weeks: 40.1, 39.6, 44.6, 39.4, 41.0, 43.8, 48.5. Several green candles with RSI
  turning up (19, 23, 25, 30 Mar), each a possible alert.
- The first alert (19 Mar) was cancelled the next day: the alert low broke before price went above its high. 23 Mar
  likewise. 25 Mar looked fine on the daily but the weekly was 58.6, so GFS was off.
- Above price, a zone of minor highs (602–612) sits between the entry and the pullback's top.

**Why it matters:** the deeper the daily pullback, the more the forming weekly falls with it. A GFS 40 is the setup
where the father is most likely to slip under 60, and where false alerts come one after another.

**What to do**
1. On every alert near 40, **re-check the weekly (live) on the alert day itself**, not the week before. Below 60 → no
   setup that day, however good the daily looks.
2. **Each alert has its own levels.** A new green candle means a new buy-stop above *its* high and a stop at *its* low;
   never reuse an earlier candle's high (the 566 slip, journal 37).
3. **Let the buy-stop decide.** If the alert low breaks first, the setup is gone; wait for the next green candle.
4. **The floor is 38.** A daily close below 38 ends the GFS 40 pullback.
5. Weekly only just above 60 (60–62) on the alert day → weaker; check the highs in the way strictly.

**Replay it:** Strategy tester → GFS → ICICIBANK → ⏵ Replay → Jump to 2021-03-15, step to 1 Apr.

**To test:** GFS 40 signals split by the weekly RSI on the alert day (60–62 against above 62), and how often a GFS 40
alert is cancelled compared with GFS 60.
