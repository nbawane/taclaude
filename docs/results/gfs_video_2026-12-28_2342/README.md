# gfs_video run of 28 Dec 2026 23:42: trail from +1R, min_rr 2.5 (re-alerts on)

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 42 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 265 stocks had trades.

## Results

Settings: `entries=value`, `exit_kind=video`, `htf_rsi_min=60`, `htf_reading=live`, `support=40`, `near_support=45`, `realert=on`, `min_rr=2.5`, `video_target=trail_1r`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 535 |
| Winners | 38.3% |
| Average | +0.31R per trade (likely range +0.09R to +0.52R) |
| Median | -0.71R |
| Profit factor | 1.39 |
| Average holding | 8 days |
| Stocks with a profit | 43% of those that traded; median stock -1.0% |
| Without the best 5 trades | +85.2R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 234.0 | 0.36 | 0.35 | 1.34 |
| confirm | 217.0 | 0.44 | 0.36 | 1.7 |
| final | 84.0 | 0.3 | 0.06 | 0.89 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| stop | 230.0 | -1.09 |
| trailing stop | 305.0 | 1.36 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5.7 | 3.9 | 43.1 | 8.6 | 20.2 | 27.2 | 50.6 | 5.4 | -0.6 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
