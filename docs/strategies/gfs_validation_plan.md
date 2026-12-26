# GFS validation plan: does the setup work?

Written 2026-12-25. Goal: decide with evidence whether GFS (and which part of it) has an edge, before taking trades.
Each step has a question, a method, a pass rule and an output. Fix the pass rule **before** running the step, and stop
at the first step that fails. All runs use stored data (no downloads) and are saved to `docs/results/` with their rules.

Done so far: forward-move study (`scripts/gfs_forward.py`, run `gfs_forward_2026-12-25_2048`). On stocks, monthly and
weekly RSI above 60 lifts 60-day returns (+4.8% median vs +3.0% for any day); the daily triggers (40, 60, cross) add
nothing on top. On Nifty Bank and Nifty the context did worse than any day (small samples).

## Step 1. Lock the rules (no testing)

- Question: what exactly is each setup, as known at the close of the signal day?
- Method: one table in `gfs_spec.md` with the final definitions: GFS 40, GFS 60, re-cross after pause, straight cross,
  htf turned on. Decide the Friday fix (weekly and monthly candle counted only once closed) and keep it on everywhere.
- Check for look-ahead: a test that cutting the data at day T does not change any signal before T.
- Output: frozen spec, version noted. **Your decision needed:** Friday fix on, 38 floor or 40, 57–63 band.

## Step 2. Split the data

- In-sample (build): up to 2021. Check (confirm): 2022–2024. Out-of-sample (final): 2025 on. **Do not look** at the
  final period until step 6.
- Fix survivorship bias as far as we can: mark stocks that joined the Nifty 500 late; at minimum report results with
  and without them. (A full fix needs historical index membership; note it as a known limit if we can't get it.)

## Step 3. Is there an edge at all? (build period)

- Question: do GFS setups beat random days under the same conditions?
- Method: permutation test. For each setup type, draw the same number of random days from (a) any day and
  (b) days with monthly and weekly RSI above 60, 1,000 times. Measure the 20- and 60-day forward change and the
  best rise / worst fall ratio.
- Pass rule: the setup beats at least 95% of the random draws from (b) on the 20-day or 60-day median.
- Output: one table per setup type with its percentile. If no daily trigger passes, the edge is only the monthly and
  weekly context; go to step 4 with "context" as the entry.

## Step 4. Is it consistent? (build period)

- Split the step 3 result by year, by market phase (Nifty 50 above or below its 200-day average), by sector, and by
  stock size (Nifty 50 / Next 50 / the rest).
- Pass rule: better than random in at least two thirds of the slices, and not driven by one year or one sector.
- Output: heat map (setup x year) in an interactive chart.

## Step 5. Which exit turns it into money? (build period)

- Question: given the entry that passed, which exit gives the best expectancy, and is that better than the same exit
  on random entries?
- Method: trade every signal on its own with each exit (stop under the signal candle; RSI < 55; 3- and 5-candle trail;
  weekly < 60; 2R target; lock at 2R). Same exits on random entries under the same context.
- Measure in R after costs: expectancy, win rate, average win / loss, worst losing streak, R without the best 5
  trades, average days held.
- Pass rule: expectancy above +0.15R after costs, still positive without the best 5 trades, and clearly above the
  random-entry version.
- Output: the chosen entry and exit (one combination, chosen here, not later).

## Step 6. Confirm, then the final test

- Run the chosen combination unchanged on the confirm period (2022–2024). If it holds, run once on the final period
  (2025 on). No changes after seeing the final result; if it fails there, it fails.
- Robustness in the same run: nudge each number (38/40/42, 55/57/60, trail 3/4/5). Results should change gradually,
  not flip.
- Pass rule: positive expectancy in both periods, and in most of the nudged versions.

## Step 7. Portfolio view

- One position per stock, a fixed risk per trade (e.g. 1% of capital), a cap on open positions. Report profit %, max
  drawdown, longest flat period, trades per month. (Profit only, per your preference.)
- Pass rule: drawdown you could live with, and enough trades per month to matter.

## Step 8. Practice and live

- Bar replay on Nifty Bank and NIFTY1! with the final rules only; journal every call with the rules audit
  (`docs/journal/rules_audit.md`). Goal: your calls match the rules at least 90% of the time.
- Then paper trade for about 2–3 months, then small real size. Compare live R with the backtest each month.

## What would change the plan

- Step 3 fails for every daily trigger and for the context: GFS has no edge on this data; stop and record it.
- Step 3 passes only for the context: treat GFS as a **filter** (which stocks to look at), and test other entries
  (e.g. Bollinger squeeze, divergence near 40) inside it.
- Indices: too few signals for steps 3–6; use them only as a consistency check in step 4.
