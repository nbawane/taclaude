# gfs_video run of 29 Dec 2026 02:03: GFS ours (adapted): 1:2.5, trail from +1R, re-alerts

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 60 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 188 stocks had trades.

## Results

Settings: `entries=value`, `exit_kind=video`, `htf_rsi_min=60`, `htf_reading=live`, `support=40`, `near_support=43`, `video_entries=value`, `realert=on`, `min_rr=2.5`, `video_target=trail_1r`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 304 |
| Winners | 39.1% |
| Average | +0.33R per trade (likely range +0.04R to +0.63R) |
| Median | -0.70R |
| Profit factor | 1.45 |
| Average holding | 8 days |
| Stocks with a profit | 45% of those that traded; median stock -0.7% |
| Without the best 5 trades | +31.8R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 150.0 | 0.35 | 0.17 | 1.15 |
| confirm | 117.0 | 0.43 | 0.38 | 1.8 |
| final | 37.0 | 0.46 | 0.86 | 1.92 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| stop | 128.0 | -1.09 |
| trailing stop | 176.0 | 1.37 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| -0.2 | 2.7 | 13.0 | -7.1 | 17.2 | -1.1 | 45.5 | 14.1 | 17.6 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
