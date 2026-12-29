# gfs_video run of 28 Dec 2026 23:52: GFS 40 rules on entries=advanced (trail from +1R, 1:2.5, re-alerts, 38-43)

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 48 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 200 stocks had trades.

## Results

Settings: `entries=value`, `exit_kind=video`, `htf_rsi_min=60`, `htf_reading=live`, `support=38`, `near_support=43`, `video_entries=advanced`, `realert=on`, `min_rr=2.5`, `video_target=trail_1r`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 340 |
| Winners | 35.3% |
| Average | +0.02R per trade (likely range -0.21R to +0.26R) |
| Median | -1.04R |
| Profit factor | 1.08 |
| Average holding | 10 days |
| Stocks with a profit | 38% of those that traded; median stock -1.7% |
| Without the best 5 trades | -54.3R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 134.0 | 0.32 | -0.26 | 0.68 |
| confirm | 145.0 | 0.38 | 0.26 | 1.25 |
| final | 61.0 | 0.36 | 0.08 | 1.59 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| stop | 171.0 | -1.09 |
| trailing stop | 169.0 | 1.15 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| -4.0 | -2.6 | -13.1 | -7.1 | -8.4 | 56.8 | -18.7 | -9.2 | 14.1 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
