# gfs_video run of 28 Dec 2026 23:50: GFS 40 band 38-43 (trail from +1R, 1:2.5, re-alerts)

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 47 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 246 stocks had trades.

## Results

Settings: `entries=value`, `exit_kind=video`, `htf_rsi_min=60`, `htf_reading=live`, `support=38`, `near_support=43`, `realert=on`, `min_rr=2.5`, `video_target=trail_1r`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 463 |
| Winners | 38.9% |
| Average | +0.32R per trade (likely range +0.10R to +0.55R) |
| Median | -0.68R |
| Profit factor | 1.54 |
| Average holding | 8 days |
| Stocks with a profit | 45% of those that traded; median stock -0.8% |
| Without the best 5 trades | +75.7R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 227.0 | 0.33 | 0.12 | 1.22 |
| confirm | 180.0 | 0.44 | 0.46 | 1.91 |
| final | 56.0 | 0.45 | 0.72 | 1.95 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| stop | 200.0 | -1.08 |
| trailing stop | 263.0 | 1.39 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| -3.0 | 0.6 | 10.5 | -5.5 | 25.0 | 10.1 | 71.9 | 15.8 | 24.7 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
