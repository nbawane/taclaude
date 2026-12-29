# gfs_video run of 28 Dec 2026 23:43: trail from +1R, min_rr 1.5 (re-alerts on)

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 43 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 353 stocks had trades.

## Results

Settings: `entries=value`, `exit_kind=video`, `htf_rsi_min=60`, `htf_reading=live`, `support=40`, `near_support=45`, `realert=on`, `min_rr=1.5`, `video_target=trail_1r`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 1021 |
| Winners | 38.9% |
| Average | +0.23R per trade (likely range +0.09R to +0.37R) |
| Median | -0.68R |
| Profit factor | 1.36 |
| Average holding | 9 days |
| Stocks with a profit | 43% of those that traded; median stock -1.6% |
| Without the best 5 trades | +151.7R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 462.0 | 0.37 | 0.25 | 1.3 |
| confirm | 392.0 | 0.45 | 0.33 | 1.71 |
| final | 167.0 | 0.32 | -0.08 | 0.79 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| stop | 453.0 | -1.08 |
| trailing stop | 568.0 | 1.27 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.8 | 6.4 | 39.2 | 28.7 | 39.9 | 61.7 | 68.8 | -1.8 | -11.3 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
