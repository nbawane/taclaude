# gfs_video run of 28 Dec 2026 23:38: exit: no target, 3-candle trail from +1R (re-alerts on)

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 40 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 230 stocks had trades.

## Results

Settings: `entries=value`, `exit_kind=video`, `htf_rsi_min=60`, `htf_reading=live`, `support=40`, `near_support=45`, `realert=on`, `min_rr=3.0`, `video_target=trail_1r`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 373 |
| Winners | 35.7% |
| Average | +0.29R per trade (likely range +0.03R to +0.55R) |
| Median | -1.01R |
| Profit factor | 1.44 |
| Average holding | 8 days |
| Stocks with a profit | 40% of those that traded; median stock -1.2% |
| Without the best 5 trades | +35.4R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 172.0 | 0.34 | 0.26 | 1.22 |
| confirm | 142.0 | 0.42 | 0.42 | 2.04 |
| final | 59.0 | 0.27 | 0.08 | 0.96 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| stop | 167.0 | -1.1 |
| trailing stop | 206.0 | 1.41 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| -0.9 | -1.2 | 24.9 | 3.6 | 17.8 | 17.1 | 42.5 | 8.3 | -3.8 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
