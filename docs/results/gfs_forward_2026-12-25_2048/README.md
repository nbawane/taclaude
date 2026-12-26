# gfs_forward run of 25 Dec 2026 20:48: GFS behaviour: price move after the conditions are met, no trades

- Rules tested: `rules/gfs_malkan_check.py`, `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 6b6e198 plus 55 uncommitted changed files (listed in settings.yaml))
- Files: `summary.csv`, `report.html`, `signals.csv.gz`

# After the GFS conditions are met: how far does price go?

Run note: GFS behaviour: price move after the conditions are met, no trades

No trades. From the close of each signal day:
close-to-close change after 5, 10, 20, 60 trading days (share of signals that were up, and the
median), and the median highest high and lowest low within 20 and 60 days. Signals need 60 days of data after them.
Monthly and weekly RSI above 60 for every signal type; definitions in `scripts/gfs_malkan_check.py`. Reference rows:
every day with monthly and weekly above 60, and every day. Stocks: 475 (today's list, adjusted prices).

| group | type | signals | up after 5d | median 5d | up after 10d | median 10d | up after 20d | median 20d | up after 60d | median 60d | median max up 20d | median max down 20d | median max up 60d | median max down 60d |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NSE:NIFTY1! | GFS 40 (value) | 18 | 55.6% | 0.6% | 66.7% | 1.3% | 61.1% | 2.0% | 72.2% | 3.5% | 3.6% | -2.5% | 8.1% | -3.5% |
| NSE:NIFTY1! | GFS 60 (advanced) | 28 | 46.4% | -0.2% | 57.1% | 0.3% | 67.9% | 0.8% | 46.4% | -0.3% | 2.6% | -1.9% | 4.4% | -4.5% |
| NSE:NIFTY1! | breakout: re-cross after pause | 24 | 54.2% | 0.5% | 75.0% | 1.1% | 66.7% | 1.0% | 37.5% | -1.1% | 2.2% | -1.5% | 4.1% | -5.1% |
| NSE:NIFTY1! | breakout: straight cross | 20 | 45.0% | -0.3% | 35.0% | -0.6% | 60.0% | 0.7% | 65.0% | 2.2% | 2.1% | -2.2% | 4.6% | -5.2% |
| NSE:NIFTY1! | breakout: htf turned on | 9 | 55.6% | 0.1% | 44.4% | -0.1% | 44.4% | -0.3% | 66.7% | 3.4% | 1.6% | -2.4% | 3.7% | -3.4% |
| NSE:NIFTY1! | GFS context, any day | 841 | 53.3% | 0.1% | 57.8% | 0.4% | 58.0% | 0.6% | 54.7% | 1.0% | 2.6% | -2.1% | 4.9% | -4.3% |
| NSE:NIFTY1! | any day | 2124 | 56.4% | 0.3% | 58.0% | 0.5% | 62.1% | 1.1% | 65.2% | 3.3% | 2.9% | -2.3% | 5.9% | -3.9% |
| Nifty 50 | GFS 40 (value) | 14 | 57.1% | 0.6% | 71.4% | 0.6% | 50.0% | 0.6% | 64.3% | 2.2% | 3.2% | -2.0% | 6.1% | -4.0% |
| Nifty 50 | GFS 60 (advanced) | 30 | 40.0% | -0.2% | 56.7% | 0.5% | 66.7% | 0.7% | 36.7% | -1.4% | 2.2% | -1.8% | 4.1% | -4.7% |
| Nifty 50 | breakout: re-cross after pause | 19 | 42.1% | -0.2% | 68.4% | 0.5% | 57.9% | 0.4% | 31.6% | -2.8% | 1.7% | -2.1% | 3.5% | -4.4% |
| Nifty 50 | breakout: straight cross | 17 | 52.9% | 0.1% | 35.3% | -0.6% | 58.8% | 0.5% | 58.8% | 0.9% | 2.2% | -2.0% | 3.5% | -4.5% |
| Nifty 50 | breakout: htf turned on | 10 | 40.0% | -0.2% | 50.0% | 0.2% | 60.0% | 0.2% | 60.0% | 2.2% | 1.5% | -2.3% | 3.5% | -4.3% |
| Nifty 50 | GFS context, any day | 846 | 52.6% | 0.1% | 57.6% | 0.4% | 58.6% | 0.6% | 55.4% | 1.2% | 2.4% | -2.1% | 4.7% | -4.2% |
| Nifty 50 | any day | 2125 | 56.2% | 0.3% | 58.2% | 0.5% | 61.9% | 1.0% | 65.4% | 3.3% | 2.9% | -2.3% | 5.8% | -3.8% |
| Nifty Bank | GFS 40 (value) | 15 | 33.3% | -0.9% | 40.0% | -2.0% | 40.0% | -0.7% | 46.7% | -0.1% | 1.0% | -3.2% | 4.8% | -6.2% |
| Nifty Bank | GFS 60 (advanced) | 24 | 58.3% | 0.2% | 58.3% | 0.5% | 45.8% | -0.8% | 50.0% | -0.1% | 2.2% | -3.5% | 4.0% | -5.8% |
| Nifty Bank | breakout: re-cross after pause | 25 | 52.0% | 0.0% | 48.0% | -0.0% | 44.0% | -1.0% | 28.0% | -1.9% | 2.4% | -3.6% | 3.7% | -6.5% |
| Nifty Bank | breakout: straight cross | 16 | 50.0% | 0.2% | 56.2% | 1.0% | 62.5% | 0.3% | 31.2% | -5.6% | 2.3% | -3.0% | 3.5% | -11.1% |
| Nifty Bank | breakout: htf turned on | 11 | 72.7% | 0.3% | 63.6% | 0.5% | 36.4% | -0.2% | 81.8% | 3.1% | 2.6% | -1.5% | 4.1% | -3.3% |
| Nifty Bank | GFS context, any day | 735 | 46.8% | -0.1% | 48.0% | -0.1% | 47.5% | -0.2% | 43.3% | -1.3% | 2.2% | -3.2% | 4.1% | -6.2% |
| Nifty Bank | any day | 2125 | 54.8% | 0.3% | 56.6% | 0.6% | 59.5% | 1.2% | 65.6% | 3.5% | 3.5% | -2.9% | 7.3% | -4.7% |
| Stocks | GFS 40 (value) | 2392 | 54.7% | 0.5% | 55.1% | 0.9% | 55.7% | 1.3% | 60.8% | 4.9% | 7.8% | -5.4% | 15.6% | -9.1% |
| Stocks | GFS 60 (advanced) | 7065 | 52.1% | 0.2% | 53.8% | 0.5% | 55.9% | 1.3% | 61.9% | 5.1% | 7.7% | -5.6% | 15.4% | -8.8% |
| Stocks | breakout: re-cross after pause | 5597 | 52.1% | 0.2% | 53.9% | 0.5% | 55.5% | 1.3% | 61.1% | 4.7% | 7.8% | -5.7% | 15.0% | -9.0% |
| Stocks | breakout: straight cross | 5580 | 52.5% | 0.3% | 52.3% | 0.4% | 56.6% | 1.6% | 60.4% | 4.5% | 8.1% | -5.8% | 15.7% | -9.4% |
| Stocks | breakout: htf turned on | 1692 | 49.3% | -0.0% | 50.5% | 0.1% | 54.5% | 1.0% | 56.4% | 2.7% | 7.1% | -5.9% | 13.9% | -9.1% |
| Stocks | GFS context, any day | 199594 | 52.5% | 0.3% | 54.2% | 0.6% | 56.6% | 1.5% | 61.0% | 4.8% | 7.9% | -5.7% | 15.6% | -9.0% |
| Stocks | any day | 831037 | 51.1% | 0.1% | 52.3% | 0.3% | 54.2% | 0.9% | 57.0% | 3.0% | 7.3% | -5.7% | 14.2% | -9.6% |

Interactive chart: `report.html` (median path for 60 days after the signal).
