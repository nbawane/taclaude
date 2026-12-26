# gfs_video run of 26 Dec 2026 18:08: monthly/weekly RSI read: live (Malkan reads live, decided 2026-12-26)

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 6b6e198 plus 84 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 159 stocks had trades.

## Results

Settings: `entries=value`, `exit_kind=video`, `htf_rsi_min=60`, `htf_reading=live`, `support=40`, `near_support=45`, `min_rr=3.0`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 197 |
| Winners | 32.0% |
| Average | +0.18R per trade (likely range -0.15R to +0.50R) |
| Median | -1.05R |
| Profit factor | 1.33 |
| Average holding | 9 days |
| Stocks with a profit | 35% of those that traded; median stock -2.2% |
| Without the best 5 trades | -8.4R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 83.0 | 0.24 | -0.21 | 0.79 |
| confirm | 81.0 | 0.4 | 0.59 | 2.13 |
| final | 33.0 | 0.33 | 0.11 | 1.22 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| stop | 131.0 | -1.09 |
| target | 1.0 | 3.77 |
| target (swing high) | 20.0 | 3.27 |
| trailing stop | 45.0 | 2.41 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| -7.9 | 1.7 | 4.5 | -11.4 | -4.2 | 21.8 | 26.2 | 0.1 | 3.6 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
