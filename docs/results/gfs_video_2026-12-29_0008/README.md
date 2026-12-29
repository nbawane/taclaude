# gfs_video run of 29 Dec 2026 00:08: GFS 60 own rules: no R:R filter, exit rsi_55

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 53 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 434 stocks had trades.

## Results

Settings: `entries=advanced`, `exit_kind=rsi_55`, `htf_rsi_min=60`, `htf_reading=live`, `support=40`, `near_support=43`, `video_entries=value`, `realert=on`, `min_rr=2.5`, `video_target=trail_1r`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 3921 |
| Winners | 29.8% |
| Average | +0.33R per trade (likely range +0.22R to +0.45R) |
| Median | -1.02R |
| Profit factor | 1.61 |
| Average holding | 17 days |
| Stocks with a profit | 50% of those that traded; median stock +0.4% |
| Without the best 5 trades | +1057.1R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 1813.0 | 0.28 | 0.16 | 1.32 |
| confirm | 1446.0 | 0.34 | 0.74 | 2.33 |
| final | 662.0 | 0.24 | -0.06 | 1.0 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| daily RSI closed below 55 | 2002.0 | 1.71 |
| stop | 1767.0 | -1.07 |
| stop (gap) | 152.0 | -1.48 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| -73.3 | -1.8 | 125.3 | 229.3 | 6.0 | 816.5 | 247.0 | 52.8 | -93.7 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
