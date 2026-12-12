# Using the charts and bar replay

These charts appear on two pages of the dashboard (`.venv/bin/streamlit run app.py`, then http://localhost:8501):

- **Top down**: market, then a sector index, then a stock. Each has monthly, weekly and daily charts, nine in all.
- **Strategy tester**: monthly, weekly and daily charts of one instrument, with the strategy's trades. This applies to
  strategies that use several timeframes, such as GFS and the monthly + weekly + daily SMA.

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
  - "Monthly value used" and "Weekly value used" in the header are the values the rules used that day. They come
    from the last completed candle.
- **Layout.** Vertical (stacked) is the default. Choose horizontal in the sidebar (Top down) or above the charts
  (tester).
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
  mid-month, not its final value. The strategy rules still use only completed candles, shown as "value used" on the
  daily header.
- **Trades appear when they happen.** An open trade shows its stop and target, but not its exit.
- **On Top down, all three instruments stay on the same day.** If one has no data for that day (stock prices end a
  few days earlier than index prices), its chart stops at its last day.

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
