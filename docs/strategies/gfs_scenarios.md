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
