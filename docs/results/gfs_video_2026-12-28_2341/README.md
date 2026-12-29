# gfs_video run of 28 Dec 2026 23:41: trail from +1R, min_rr 0 (re-alerts on)

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 41 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 398 stocks had trades.

## Results

Settings: `entries=value`, `exit_kind=video`, `htf_rsi_min=60`, `htf_reading=live`, `support=40`, `near_support=45`, `realert=on`, `min_rr=0.0`, `video_target=trail_1r`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 1672 |
| Winners | 42.6% |
| Average | +0.20R per trade (likely range +0.10R to +0.30R) |
| Median | -0.51R |
| Profit factor | 1.31 |
| Average holding | 12 days |
| Stocks with a profit | 51% of those that traded; median stock +0.3% |
| Without the best 5 trades | +252.9R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 785.0 | 0.41 | 0.2 | 1.19 |
| confirm | 624.0 | 0.47 | 0.31 | 1.67 |
| final | 263.0 | 0.36 | -0.05 | 0.87 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| stop | 737.0 | -1.07 |
| trailing stop | 935.0 | 1.2 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7.6 | -6.7 | 54.2 | 78.5 | 23.5 | 109.7 | 81.3 | 4.6 | -19.0 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
