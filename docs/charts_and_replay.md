# Using the charts and bar replay

These charts appear on two pages of the dashboard (`.venv/bin/streamlit run app.py`, then http://localhost:8501):

- **Top down**: market, then a sector index, then a stock. Each has monthly, weekly and daily charts, nine in all.
- **Strategy tester**: monthly, weekly and daily charts of one instrument, with the strategy's trades. This applies to
  strategies that use several timeframes, such as GFS, Bollinger Bands and the monthly + weekly + daily SMA.

## Reading the charts

- **One chart per timeframe.** Weekly and monthly lines are never drawn on the daily chart.
- **Hover to sync.** Pointing at a date on any chart marks the same date on every other chart. The header of each chart
  shows that candle's open, high, low, close and indicator values.
  - Hovering a month on the monthly chart marks the last day of that month on the daily chart.
  - Hovering a day marks the week and month that contain it.
- **Scroll and zoom.** Drag to move, use the scroll wheel to zoom. On Top down, the other charts of the same timeframe
  follow.
- **Unfinished candles.** The current week and month are drawn fainter, labelled "still forming", as on TradingView.
- **RSI panel.** Solid lines at 40 and 60 with a faint band between them; very dotted lines at 20 and 80.
- **Strategy tester extras** (daily chart):
  - Green arrow = buy; red arrow = sell, labelled with the trade's return.
  - Dashed lines = stoploss (red) and target (green) set at entry. Trailing moves are not drawn.
  - "Monthly value used" and "Weekly value used" in the header are the values the rules used that day. For GFS
    they are live by default: the week and month still forming, as at that day's close (setting *Monthly and weekly
    RSI read from*: live or last completed).
- **GFS conditions** (Strategy tester, GFS):
  - **RSI lines turn green at 60 or above** on the monthly, weekly and daily RSI panes.
  - **Daily background:** yellow = monthly and weekly RSI (live, see above) both above 60; green = daily RSI
    at or above 60 as well. A GFS setup forms in the yellow stretches, when daily RSI has pulled back from 60 toward
    40 (the checklist shows whether it is holding 40).
  - **"GFS 40 re-alert"** = a second (or later) signal in the same pullback: the earlier order died (its low
    broke, it expired, or it was stopped out) and a new green candle with RSI up came while the pullback still held.
    Its entry and stop come from the new candle. Setting *Value buy: re-alerts in the same pullback*.
  - **Blue dot "RSI 42"** = the lowest daily RSI of the pullback that gave a signal.
  - **Orange square "GFS 40 ⚠"** = a value-buy signal with a lower high (a grey Highs line) inside its 3R line. If
    the pullback's top still gives 1:3, the playbook takes it with the trailing stop instead of a target; the
    commentary names the high and the R:R to it.
  - **Green square above a candle** = a signal: "GFS 40" (value buy: daily RSI held 40) or "GFS 60" (advanced:
    daily RSI dipped from 63 to 57-63 and held). Grey = skipped because a trade was open (or, with the video exit,
    "skip 1:1.7" = reward below 1:3). Whether the order filled shows only when the buy arrow appears.
  - **Checklist** under the daily chart's header for the hovered day:
    ✓/✗ Monthly RSI > 60, Weekly RSI > 60, 40 held, 60 held, Green candle with RSI up (and the reward, with the
    video exit).
  - **Signals table** under the trades lists every signal and what happened to it, with the trade's R.
  - **Show a signal on the charts** (above the charts): pick one to centre all charts on it. Tick **Start a replay
    the day before it** to watch it form day by day.
- **Bollinger conditions** (Strategy tester, Bollinger Bands; rules in `docs/strategies/bbands_spec.md`):
  - **Daily background:** darker blue = squeeze (band width at its lowest in 125 days); lighter blue = a squeeze
    within the last 20 days, so a breakout now would count.
  - **Green square** "Squeeze", "W" or "Dual" above a candle = a long setup that day. Grey "(in a trade)" = skipped
    because a trade was open. Whether the order filled shows only when the buy arrow appears.
  - **Blue dots W1, W2** = the W bottom's two lows. They appear only on the day the W is confirmed (close above the
    peak between them), as in real time.
  - **Orange** = short setups, marked only: "Squeeze down", "M top" with its highs M1 and M2.
  - **Checklist** for the hovered day: band width and squeeze, close against the bands, RSI > 60, volume ÷ 50-day
    average, money flow, weekly close against its middle band.
- **Layout.** Vertical (stacked) is the default. Choose horizontal in the sidebar (Top down) or above the charts
  (tester).
- **Resize.** Drag the bottom-right corner of any chart to make it taller or shorter (vertical layout; in the
  horizontal layout the corner of the whole row). Drag the thin bar between a price chart and its RSI to change how
  much room each gets; double-click the bar to reset it. Sizes are remembered in this browser. If the charts grow
  taller than the frame, scroll inside it.
- **Full screen.** The button at the top right fills the screen with the charts. Press Esc to leave.

## Bar replay

Replay hides everything after a chosen day, so you can study a setup without seeing what happened next. You then step
forward one trading day at a time. This is a visual backtest, as on TradingView's bar replay.

### Starting

1. Click **⏵ Replay** above the charts.
2. Choose the start day:
   - **Click a candle** on any chart. A daily candle starts on that day. A weekly or monthly candle starts just before
     that week or month began, so you watch it form.
   - Or type a date in **Jump to**.
   - Or press **Play** to start about a year before the end of the data.

### Controls

| Control | Key | What it does |
| --- | --- | --- |
| ◀ Day | Left arrow | One trading day back |
| Day ▶ | Right arrow | One trading day forward |
| ▶ Play / ⏸ Pause | Space | Step forward automatically |
| Speed | | 1, 2, 4, 8 or 16 trading days per second |
| Jump to | | Go straight to a date |
| Pick on chart | | Show all data again, then click a candle to restart there |
| ✕ Exit replay | | Back to the normal view |

Keys work after you click once inside the chart area. Replay stops by itself at the last day of data.

### What you see during replay

- **Nothing after the replay day**, on any chart: candles, indicator lines, trade arrows, stop and target lines.
- **Weekly and monthly candles build up day by day**, exactly as they stood at that day's close. They stay faint until
  the week or month is complete. On the month's last trading day the monthly candle turns solid.
- **Weekly and monthly RSI or SMA move with the forming candle.** Mid-month you see the monthly RSI as it was
  mid-month, not its final value. GFS reads these live values too (by default); other strategies use only completed
  candles. Either way the rules' value is shown as "value used" on the daily header. The checklist adds *weaker: just
  above* when a forming monthly or weekly RSI is only 60–62.
- **Trades appear when they happen.** An open trade shows its stop and target, but not its exit.
- **Signal markers appear on the signal day.** The blue RSI-low dot is drawn on the low's day but only appears once
  the signal comes, because only then is that day known to be the low. The background shading and the checklist
  use only what was known at each day's close.
- **On Top down, all three instruments stay on the same day.** If one has no data for that day (stock prices end a
  few days earlier than index prices), its chart stops at its last day.

### Learning mode (commentary)

For strategies that explain themselves (Bollinger Bands and GFS), a box above the charts describes each replay day:
patterns as they appear, each setup with its entry, stop and target, and every buy and sell with the reason and the
result. Older events are listed under "Earlier". A pattern found later (such as a W's first low) is shown with its own
date in brackets, on the day it became known. Other strategies show their buys and sells in the box.

**Pause at setups** (ticked by default, next to Exit replay) stops Play on every setup day. Decide buy, wait or skip,
write down entry, stop and target, then press Day ▶ to see what happened. Untick it to play straight through.

### Position tool (entry, stop, target)

Like TradingView's long position. Press **📐 Position** (top right), then click a candle on a price chart, usually
the alert candle. It draws:
- **Entry** at the candle's high, **Stop** at its low, **Target** at 3 times the risk. Drag any of the three lines
  up or down to adjust.
- A green box (entry to target) and a red box (entry to stop), with each price, the points and the % from the entry,
  and the **R:R** in the middle.
- A status line: *Waiting: buy above …*, *In trade since …* (with the R so far), *Target hit* or *Stop hit* (with the
  date, price and R). In replay it uses only the candles shown so far, so it never gives away the future. If one
  candle touches both, the stop counts first.

One position at a time; **✕ Position** removes it. It stays on the chart while you step through the replay.

### Recent highs

The **Highs** button (on by default) marks, on the daily chart, the nearest **unbroken highs above the last close**
(up to 3) as grey dashed lines, labelled *High 28 May* or *Top 28 May* (the highest high so far). A swing high is a
candle whose high is above the 5 candles on each side, so in replay it appears 5 days after it formed; a high that
price has since traded above is dropped. Use them as targets: if one lies between the entry and the 3R line (inside
the Position tool's green box), the setup fails 1:3. No line above the price means a new high.

Each label is placed by itself in empty space on its line, clear of candles and marker text. **Drag a label sideways**
to put it where you want; it stays there (on its line) while you step through the replay. **Double-click** a label to
put it back to the automatic place.

### Bollinger Bands (BB button)

**BB** (off by default) draws Bollinger Bands (20 candles, 2 standard deviations) on the month, week and day price
charts: the middle line (orange) is the 20-candle average of the closes, the blue lines are 2 standard deviations
above and below it. In replay they are worked out from the candles shown, the forming week or month included, so they
move as that candle builds. Rules for trading the bands: `docs/strategies/bbands_spec.md`.

### RSI divergences (Divergence button, daily and weekly)

**Divergence** (off by default) draws regular RSI(14) divergences on the daily and weekly charts:
- **Bear div (red):** price makes a higher swing high but RSI a lower one, and RSI at the first high was 60 or more.
  A warning that the up move is tiring: tighten the stop or book part of a trade.
- **Bull div (green):** price makes a lower swing low but RSI a higher one, and RSI at the first low was 40 or less.
  Selling is tiring: watch for a GFS 40 confirmation candle.

A dashed line joins the two swings on the price chart, a solid line joins the two RSI points, and an arrow with the
label sits on the second swing. A swing high or low has 5 candles on each side (daily; 3 on the weekly) and the two
swings are at most 10 candles apart (10 days on the daily, 10 weeks on the weekly; farther apart is not marked), so a divergence appears in replay only 5 days (3 weeks) after its second
swing, when that swing is confirmed. Completed candles only.

### Candle patterns

The **Patterns** button marks candlestick patterns on the month, week and day charts: **bullish below the candle in
green, bearish above it in red**, one per candle (the strongest). Hovering a candle adds *Pattern: …* to its legend
line, with any other patterns found on it. Click it to cycle:

- **Patterns** (off, the default)
- **Patterns: key**: only the strong ones where they matter for GFS. Bullish engulfing, hammer, morning star, kicker,
  pro gap and bull sash when that chart's RSI is near 40 (≤ 47) or near 60 (55–65); bearish engulfing, shooting star,
  evening star, kicker and pro gap down when RSI is 70 or more (a warning while in a trade). About 8–10% of candles.
- **Patterns: all**: everything in the table below (about a third of all candles).

| Bullish | Bearish |
|---|---|
| Kicker, engulfing, morning star, three white soldiers, **pro gap up**, **bull sash**, piercing line, hammer, inverted hammer, separating line, marubozu, harami, dragonfly doji | Kicker, engulfing, evening star, three black crows, **pro gap down**, dark cloud cover, shooting star, hanging man, separating line, marubozu, harami, gravestone doji |

Strongest first. Harami, dragonfly and gravestone get an arrow without a name (hover for it); a plain doji is only
named in the legend. Most come from TA-Lib; the pro gap and bull sash follow Vishal Malkan
(`docs/research/malkan_pro_gaps.md`): a **pro gap up** is a real red candle followed by an open clearly above its
close (at least 0.2% of the price and a quarter of that candle's range); a **bull sash** is a red candle closing near
its low, then an open a little above that close and a green day. Pro gap down is the mirror.

In replay a pattern appears only once its last candle has closed: on the day for daily patterns, and after the week
or month has ended for weekly and monthly ones (never on the candle still forming).

Patterns look only at the shape of one to three candles. They ignore the trend and any support or resistance, so a
"hammer" in the middle of a range means little. Use them as hints next to the setup (for example a bullish pattern as
the GFS alert candle at RSI 40 or 60), not as signals on their own.

### Snapshot (📷 Snap, key S)

Takes a picture of the whole chart page as you see it (commentary box, the three charts, Highs labels, Position
boxes). It is **copied to the clipboard**, so you can paste it straight into Claude (⌘V), and **saved to Downloads**
as `SYMBOL_YYYY-MM-DD.png` (the replay day). To journal it with your own picture instead of a redrawn one:
`scripts/journal.py add ... --image latest` (the newest Snap of that symbol and replay day in Downloads). Needs the
internet once per page load (the html2canvas library comes from cdnjs).

### RSI value on the axis

Every RSI pane shows its current value as a small label on the right axis: green at 60 or above, the line's usual
colour below. It follows the replay: it is the value of the last candle shown, including the weekly or monthly
candle that is still forming.

### A simple way to practise

1. Pick a past date, without peeking at what follows.
2. Read the charts top down: monthly, then weekly, then daily, for the market, the sector, then the stock.
3. Write down your decision: buy, wait or stay out, with entry, stoploss and target.
4. Step forward day by day and record what happens. Repeat on many dates, including bad markets such as early 2020 and
   2022, so you test more than lucky periods.

## Limits

- The trades table and summary numbers in the Strategy tester always cover the whole period. They do not replay.
- Replay steps by trading day only; there is no week-at-a-time step yet.
- With nine charts, 16 days per second may stutter on a slow computer.
- Stock prices come from Yahoo and are adjusted for splits and dividends, so they can differ from TradingView.
  Index and NIFTY1! prices are NSE and TradingView data and are not adjusted.
- Top down groups stocks under a sector by their industry in the Nifty 500 list, not by the index's official members.
