# gfs_video run of 29 Dec 2026 00:09: GFS 60 own rules: no R:R filter, exit trail_3

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 54 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 434 stocks had trades.

## Results

Settings: `entries=advanced`, `exit_kind=trail_3`, `htf_rsi_min=60`, `htf_reading=live`, `support=40`, `near_support=43`, `video_entries=value`, `realert=on`, `min_rr=2.5`, `video_target=trail_1r`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 5283 |
| Winners | 28.0% |
| Average | +0.09R per trade (likely range +0.04R to +0.14R) |
| Median | -0.39R |
| Profit factor | 1.20 |
| Average holding | 6 days |
| Stocks with a profit | 44% of those that traded; median stock -1.9% |
| Without the best 5 trades | +379.2R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 2378.0 | 0.26 | 0.02 | 0.99 |
| confirm | 2035.0 | 0.32 | 0.24 | 1.63 |
| final | 870.0 | 0.25 | -0.05 | 0.86 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| stop | 105.0 | -1.08 |
| stop (gap) | 75.0 | -1.6 |
| trailing stop | 4695.0 | 0.16 |
| trailing stop (gap) | 408.0 | -0.04 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| -43.8 | -57.2 | 40.1 | 101.7 | 1.2 | 315.6 | 167.5 | 3.9 | -47.8 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
