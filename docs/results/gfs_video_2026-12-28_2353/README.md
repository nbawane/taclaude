# gfs_video run of 28 Dec 2026 23:53: GFS 40 rules on entries=both (trail from +1R, 1:2.5, re-alerts, 38-43)

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 49 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 314 stocks had trades.

## Results

Settings: `entries=value`, `exit_kind=video`, `htf_rsi_min=60`, `htf_reading=live`, `support=38`, `near_support=43`, `video_entries=both`, `realert=on`, `min_rr=2.5`, `video_target=trail_1r`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 798 |
| Winners | 37.6% |
| Average | +0.20R per trade (likely range +0.04R to +0.37R) |
| Median | -0.93R |
| Profit factor | 1.34 |
| Average holding | 9 days |
| Stocks with a profit | 42% of those that traded; median stock -1.1% |
| Without the best 5 trades | +76.4R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 357.0 | 0.33 | -0.01 | 1.02 |
| confirm | 324.0 | 0.41 | 0.37 | 1.59 |
| final | 117.0 | 0.4 | 0.39 | 1.72 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| stop | 367.0 | -1.09 |
| trailing stop | 431.0 | 1.3 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| -7.0 | -2.1 | 0.8 | -11.5 | 16.6 | 67.9 | 53.2 | 6.6 | 38.8 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
