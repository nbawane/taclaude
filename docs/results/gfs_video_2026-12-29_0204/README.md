# gfs_video run of 29 Dec 2026 02:04: GFS Malkan literal: 1:3, book at swing high then trail after RSI 60, no re-alerts

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 61 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 107 stocks had trades.

## Results

Settings: `entries=value`, `exit_kind=video`, `htf_rsi_min=60`, `htf_reading=live`, `support=40`, `near_support=43`, `video_entries=value`, `realert=false`, `min_rr=3.0`, `video_target=target`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 122 |
| Winners | 29.5% |
| Average | +0.06R per trade (likely range -0.37R to +0.50R) |
| Median | -1.06R |
| Profit factor | 1.15 |
| Average holding | 9 days |
| Stocks with a profit | 32% of those that traded; median stock -2.3% |
| Without the best 5 trades | -28.3R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 60.0 | 0.23 | -0.29 | 0.74 |
| confirm | 45.0 | 0.31 | 0.27 | 1.58 |
| final | 17.0 | 0.47 | 0.77 | 1.97 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| stop | 86.0 | -1.11 |
| target | 1.0 | 3.77 |
| target (swing high) | 10.0 | 3.15 |
| trailing stop | 25.0 | 2.7 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| -6.9 | -1.9 | 6.5 | -13.9 | -1.6 | -3.5 | 15.8 | 2.9 | 10.3 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
