# gfs_video run of 28 Dec 2026 23:30: re-alerts on (GFS 40, same pullback after the order died)

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 32 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 230 stocks had trades.

## Results

Settings: `entries=value`, `exit_kind=video`, `htf_rsi_min=60`, `htf_reading=live`, `support=40`, `near_support=45`, `realert=on`, `min_rr=3.0`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 373 |
| Winners | 32.4% |
| Average | +0.23R per trade (likely range -0.02R to +0.48R) |
| Median | -1.06R |
| Profit factor | 1.29 |
| Average holding | 8 days |
| Stocks with a profit | 37% of those that traded; median stock -1.9% |
| Without the best 5 trades | +23.3R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 172.0 | 0.3 | 0.11 | 1.04 |
| confirm | 142.0 | 0.37 | 0.4 | 1.75 |
| final | 59.0 | 0.29 | 0.16 | 1.1 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| stop | 245.0 | -1.11 |
| target | 2.0 | 3.57 |
| target (swing high) | 34.0 | 3.26 |
| trailing stop | 92.0 | 2.6 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| -0.9 | -1.5 | 22.8 | -2.6 | 0.6 | 18.9 | 38.4 | 9.0 | 0.4 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
