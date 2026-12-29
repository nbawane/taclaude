# gfs_video run of 28 Dec 2026 23:44: trail from +1R, min_rr 2 (re-alerts on)

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 44 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 312 stocks had trades.

## Results

Settings: `entries=value`, `exit_kind=video`, `htf_rsi_min=60`, `htf_reading=live`, `support=40`, `near_support=45`, `realert=on`, `min_rr=2.0`, `video_target=trail_1r`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 752 |
| Winners | 38.0% |
| Average | +0.24R per trade (likely range +0.07R to +0.41R) |
| Median | -0.69R |
| Profit factor | 1.33 |
| Average holding | 9 days |
| Stocks with a profit | 42% of those that traded; median stock -1.5% |
| Without the best 5 trades | +102.0R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 334.0 | 0.36 | 0.28 | 1.3 |
| confirm | 294.0 | 0.43 | 0.32 | 1.68 |
| final | 124.0 | 0.31 | -0.05 | 0.76 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| stop | 327.0 | -1.08 |
| trailing stop | 425.0 | 1.26 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7.6 | 7.1 | 35.4 | 15.6 | 27.3 | 41.6 | 52.1 | -2.9 | -3.0 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
