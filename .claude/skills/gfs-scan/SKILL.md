---
name: gfs-scan
description: Find today's GFS 40, GFS 50 and GFS 60 signals by running the GFS scans on Chartink (monthly and weekly RSI above 60, a daily RSI pullback, then a green turn candle), with buy-above and stop prices. Use when the user asks for GFS signals, a GFS scan, which stocks are following GFS 40/50/60, or what to watch tonight. The scan is always done on Chartink, never on the DuckDB prices.
---

# GFS scan (on Chartink)

Run from the project root. The scan is done **on Chartink**, not on the stored DuckDB prices (the user's rule). The
scans live in `scripts/chartink_scan.py`; it posts them from headless Chrome (Playwright, no login) and saves
`docs/results/chartink/<scan>_<date>.csv`. The rules are in `docs/strategies/gfs_playbook.md` and
`docs/research/strategy_lab.md`. Never present a candidate as a signal if it breaks a rule.

1. **Run the signal scans** (default universe: Nifty 500, 497 stocks):
   `python3 scripts/chartink_scan.py gfs40_signal gfs50_signal gfs60_signal`
   - `--segment fo` for F&O stocks only (229), `--segment all` for all NSE cash stocks (about 3000).
   - What each scan asks (monthly and weekly RSI above 60, read live from the forming candles, as Malkan and our rules do):
     GFS 40: daily RSI low of the last 15 days between 38 and 43, after a close at 60+ within 25 days.
     GFS 50: low between 50 and 55, same 60+ condition. GFS 60: low between 57 and 63, after a 63+ close within 25 days.
     All three: today's candle is green (close above open), daily RSI is above yesterday's, and yesterday's RSI was not rising
     (the first turn).
   - The scan sees the **latest candle only**. Chartink data is live, so before the 3:30 pm IST close a signal can still
     disappear. Say "data is live as of <time>" and suggest rerunning after the close. Yesterday's signals are not in
     today's list; the dated CSVs in `docs/results/chartink/` keep each run.

2. **Also run the zone scans for the stocks waiting** (pullback in the band, no turn yet):
   `python3 scripts/chartink_scan.py value_buy advanced_buy` (GFS 40 zone 38-44 and GFS 60 zone 57-63). Mention stocks in
   a zone but not on the signal list as "waiting for the green turn".

3. **Both versions.** The user wants Malkan's literal rules too. Chartink cannot check the 1:3 reward, so: for every signal,
   compute reward to risk only if a swing high is visible on the chart; otherwise say the 1:3 check needs a chart look
   (Strategy tester). Do not guess.

4. **Report.** Verdict first. Per variant: stock, buy above (candle high), stop (candle low) and the lab's 8% stop
   (buy above x 0.92), last close, monthly/weekly/daily RSI. Say plainly if a variant has no signals. State what is
   approximate: Chartink's "first turn" and "pullback within 25 days" are approximations of the exact rules, and results
   rest on today's survivor stocks. Offer to confirm any stock in the Strategy tester.

5. **Do not** place orders, claim an edge, or use the DuckDB prices for the scan. If Chartink fails (HTTP error, Chrome or
   Playwright missing), say so and stop; do not fall back to DuckDB.
