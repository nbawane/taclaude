---
name: gfs-scan
description: Find today's GFS 40, GFS 50 and GFS 60 signals (Malkan's monthly/weekly RSI above 60 with a daily RSI pullback and a green turn candle) from the stored prices, with entry, stop and order state, and cross-check them against Chartink. Use when the user asks for GFS signals, a GFS scan, which stocks are following GFS 40/50/60, or what to watch tonight.
---

# GFS scan

Run from the project root. The rules are in `docs/strategies/gfs_playbook.md` and `docs/research/strategy_lab.md`
(GFS 50 is the best variant in the lab: monthly and weekly RSI above 60, daily RSI pullback holding 50-55, 8% first
stop, exit on a close below the 150-day SMA). Never present a candidate as a signal if it breaks a rule.

1. **Check the data date.** Look at the newest date in `yfinance_prices_daily`. If it is older than the last trading
   day, tell the user and ask before refreshing (`scripts/fetch_yfinance_daily.py` needs the network and takes a while).
   Always state "data to <date>" in the answer.

2. **Run our scan.** `.venv/bin/python scripts/gfs_today.py --days 5` (options: `--variants gfs40,gfs50,gfs60_any`,
   `--symbols A,B`). It prints, per variant, the signals of the last N days with buy-above, candle-low stop, 8% stop,
   last close and the order state (pending / filled / cancelled / expired), plus stocks "waiting" (pullback holding,
   no green turn yet). Output is also saved to `reports/gfs_today.csv`.
   - Also run the Malkan-literal variants for comparison (the user wants both versions every time):
     `--variants gfs40_lit,gfs60_lit`.

3. **Cross-check with Chartink** (optional, F&O stocks only, live data, zone only):
   `python3 scripts/chartink_scan.py value_buy advanced_buy` (GFS 40 zone 38-44 and GFS 60 zone 57-63; needs Playwright
   and Chrome). Chartink does not check the green turn candle, the pullback from 63, or the reward, so its list is
   candidates, not signals. Mention stocks that are on Chartink but not in our scan, and why (usually: no green turn yet).

4. **Report.** Verdict first. For each variant: a table of stock, signal date, buy above, stop (candle low and 8%), last
   close, order state, monthly/weekly/daily RSI. Say "pending" only for orders still live (valid 2 days, cancelled if the
   candle's low breaks). List the waiting stocks briefly. Say plainly if a variant has no signals. Add the stock's past
   result for that variant only if it was measured (`reports/trend_study/trades.csv`); otherwise leave it out.

5. **Do not** place orders, claim an edge, or give advice beyond the rules. State that results rest on survivor stocks.
