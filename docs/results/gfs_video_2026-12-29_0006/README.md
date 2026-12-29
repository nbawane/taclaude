# gfs_video run of 29 Dec 2026 00:06: GFS 60 own rules: no R:R filter, exit weekly_60

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 51 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 434 stocks had trades.

## Results

Settings: `entries=advanced`, `exit_kind=weekly_60`, `htf_rsi_min=60`, `htf_reading=live`, `support=40`, `near_support=43`, `video_entries=value`, `realert=on`, `min_rr=2.5`, `video_target=trail_1r`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 3466 |
| Winners | 23.9% |
| Average | +0.88R per trade (likely range +0.64R to +1.11R) |
| Median | -1.04R |
| Profit factor | 2.47 |
| Average holding | 34 days |
| Stocks with a profit | 52% of those that traded; median stock +2.1% |
| Without the best 5 trades | +2456.7R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 1629.0 | 0.22 | 0.59 | 1.98 |
| confirm | 1217.0 | 0.3 | 1.73 | 3.79 |
| final | 620.0 | 0.17 | -0.06 | 1.31 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| stop | 1899.0 | -1.06 |
| stop (gap) | 174.0 | -1.61 |
| weekly RSI below 60 | 1393.0 | 3.83 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| -93.0 | -46.2 | 523.0 | 600.7 | -16.9 | 1823.9 | 281.8 | 102.8 | -142.8 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
