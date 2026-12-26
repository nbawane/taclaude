# gfs_malkan_check run of 25 Dec 2026 20:40: Bank Nifty: Malkan's GFS entries (40, 60, re-cross after pause) vs straight 60 cross and htf turn-on

- Rules tested: `rules/gfs_advanced.py`, `rules/malkan_advanced_gfs.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 6b6e198 plus 53 uncommitted changed files (listed in settings.yaml))
- Files: `trades.csv`, `counts.csv`, `by_entry.csv`, `by_group.csv`, `one_at_a_time.csv`

# Nifty Bank: Malkan's GFS entries vs the rest

Run note: Bank Nifty: Malkan's GFS entries (40, 60, re-cross after pause) vs straight 60 cross and htf turn-on

Data 2016-11-22 to 2026-11-27. Monthly and weekly RSI above 60 for all. Value: daily holds 40 (floor 38, plus the 40 cross).
Advanced: pullback from 63 holds 57-63. Breakout (all three RSI above 60 on a green candle) split by how it fired:
re-cross after a pause at 60 (a close >= 60 in the last 10 days, dip stayed >= 55.0),
straight cross (from below), htf turned on (daily already above 60). Buy stop above the signal candle (2 days),
first stop below it. Exits: `rsi_55` = daily RSI closes below 55, `trail_3` = stop under the lowest low of the last 3 candles (video), `weekly_60` = weekly RSI (last completed) below 60. No costs in R.

## Signals

| entry_type | signals | not_filled |
| --- | --- | --- |
| GFS 40 (value) | 15 | 6 |
| GFS 60 (advanced) | 24 | 4 |
| breakout: htf turned on | 11 | 4 |
| breakout: re-cross after pause | 25 | 4 |
| breakout: straight cross | 16 | 5 |

## Each signal on its own

| entry_type | exit_kind | trades | wins | sum_R | avg_R | best_R |
| --- | --- | --- | --- | --- | --- | --- |
| GFS 40 (value) | rsi_55 | 9 | 2 | -0.38 | -0.04 | 4.61 |
| GFS 40 (value) | trail_3 | 9 | 2 | 0.05 | 0.01 | 4.78 |
| GFS 40 (value) | weekly_60 | 9 | 1 | -3.78 | -0.42 | 3.02 |
| GFS 60 (advanced) | rsi_55 | 20 | 2 | -15.55 | -0.78 | 0.98 |
| GFS 60 (advanced) | trail_3 | 20 | 2 | -9.22 | -0.46 | 0.39 |
| GFS 60 (advanced) | weekly_60 | 20 | 0 | -20.62 | -1.03 | -0.36 |
| breakout: htf turned on | rsi_55 | 7 | 1 | -1.89 | -0.27 | 4.23 |
| breakout: htf turned on | trail_3 | 7 | 1 | -1.31 | -0.19 | 3.08 |
| breakout: htf turned on | weekly_60 | 7 | 1 | -4.92 | -0.7 | 1.46 |
| breakout: re-cross after pause | rsi_55 | 21 | 3 | -13.95 | -0.66 | 1.14 |
| breakout: re-cross after pause | trail_3 | 21 | 1 | -8.83 | -0.42 | 0.39 |
| breakout: re-cross after pause | weekly_60 | 21 | 1 | -18.16 | -0.86 | 1.87 |
| breakout: straight cross | rsi_55 | 11 | 5 | -6.0 | -0.55 | 1.25 |
| breakout: straight cross | trail_3 | 11 | 5 | 3.74 | 0.34 | 4.71 |
| breakout: straight cross | weekly_60 | 11 | 1 | -12.01 | -1.09 | 0.41 |

## Grouped

| group | exit_kind | trades | wins | sum_R | avg_R |
| --- | --- | --- | --- | --- | --- |
| Malkan's | rsi_55 | 40 | 5 | -24.4 | -0.61 |
| Malkan's | trail_3 | 40 | 4 | -14.13 | -0.35 |
| Malkan's | weekly_60 | 40 | 2 | -32.83 | -0.82 |
| not Malkan's | rsi_55 | 18 | 6 | -7.89 | -0.44 |
| not Malkan's | trail_3 | 18 | 6 | 2.43 | 0.14 |
| not Malkan's | weekly_60 | 18 | 2 | -16.93 | -0.94 |

## One position at a time (exit: daily RSI below 55, costs included)

| set | trades | wins | sum_R | profit_% |
| --- | --- | --- | --- | --- |
| Malkan's only | 33 | 5 | -25.45 | -22.5 |
| Malkan's + the rest | 43 | 8 | -29.61 | -23.9 |
