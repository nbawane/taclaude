# gfs_video run of 12 Dec 2026 18:17: video rules, default settings

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 9fbee99 plus 19 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

451 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-02-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 210 stocks had trades.

## Results

Settings: `htf_rsi_min=60`, `support=40`, `near_support=45`, `min_rr=3.0`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 299 |
| Winners | 28.1% |
| Average | +0.04R per trade (likely range -0.21R to +0.29R) |
| Median | -1.06R |
| Profit factor | 1.16 |
| Average holding | 9 days |
| Stocks with a profit | 32% of those that traded; median stock -2.5% |
| Without the best 5 trades | -33.3R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 141.0 | 0.23 | -0.2 | 0.8 |
| confirm | 117.0 | 0.35 | 0.39 | 1.75 |
| final | 41.0 | 0.24 | -0.11 | 0.88 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| stop | 209.0 | -1.1 |
| target | 2.0 | 1.87 |
| target (swing high) | 29.0 | 3.08 |
| trailing stop | 59.0 | 2.53 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| -8.3 | -5.0 | 9.9 | -6.3 | -18.9 | 16.4 | 29.2 | -1.6 | -2.9 |

### Sensitivity

| min_rr | trail_bars | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- | --- |
| 2.0 | 3 | 636 | 0.318 | 0.068 | 1.15 |
| 2.0 | 5 | 636 | 0.305 | 0.072 | 1.167 |
| 2.5 | 3 | 452 | 0.29 | -0.001 | 1.038 |
| 2.5 | 5 | 452 | 0.274 | -0.007 | 1.032 |
| 3.0 | 3 | 299 | 0.281 | 0.042 | 1.156 |
| 3.0 | 5 | 299 | 0.264 | 0.053 | 1.16 |
| 4.0 | 3 | 128 | 0.234 | -0.017 | 1.056 |
| 4.0 | 5 | 128 | 0.227 | 0.016 | 1.095 |

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
