# gfs_video run of 28 Dec 2026 23:49: GFS 40 band 38-45 (trail from +1R, 1:2.5, re-alerts)

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 46 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 303 stocks had trades.

## Results

Settings: `entries=value`, `exit_kind=video`, `htf_rsi_min=60`, `htf_reading=live`, `support=38`, `near_support=45`, `realert=on`, `min_rr=2.5`, `video_target=trail_1r`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 702 |
| Winners | 38.0% |
| Average | +0.29R per trade (likely range +0.11R to +0.47R) |
| Median | -0.73R |
| Profit factor | 1.45 |
| Average holding | 8 days |
| Stocks with a profit | 42% of those that traded; median stock -1.1% |
| Without the best 5 trades | +126.2R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 310.0 | 0.35 | 0.27 | 1.35 |
| confirm | 285.0 | 0.44 | 0.39 | 1.75 |
| final | 107.0 | 0.32 | 0.1 | 1.07 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| stop | 308.0 | -1.09 |
| trailing stop | 394.0 | 1.37 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2.9 | 1.8 | 41.1 | 10.3 | 28.0 | 35.2 | 74.9 | 4.6 | 6.6 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
