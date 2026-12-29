# gfs_video run of 29 Dec 2026 00:07: GFS 60 own rules: no R:R filter, exit rsi_40

- Rules tested: `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 52 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades.csv`, `by_symbol.csv`, `sensitivity.csv`

## Data and method

453 stocks from `yfinance_prices_daily` (Yahoo, adjusted), 2018-01-01 to
2026-11-20, today's Nifty 500 list. Each stock on its own all-in account of INR 100,000, one trade at a
time, costs and slippage included. 434 stocks had trades.

## Results

Settings: `entries=advanced`, `exit_kind=rsi_40`, `htf_rsi_min=60`, `htf_reading=live`, `support=40`, `near_support=43`, `video_entries=value`, `realert=on`, `min_rr=2.5`, `video_target=trail_1r`, `trail_bars=3`

| | |
| --- | --- |
| Trades | 3340 |
| Winners | 23.0% |
| Average | +0.96R per trade (likely range +0.69R to +1.22R) |
| Median | -1.04R |
| Profit factor | 2.38 |
| Average holding | 39 days |
| Stocks with a profit | 53% of those that traded; median stock +1.5% |
| Without the best 5 trades | +2564.3R in total |

### By period (choose on build and confirm; final only checks)

| index | trades | win_rate | avg_R | profit_factor |
| --- | --- | --- | --- | --- |
| build | 1569.0 | 0.21 | 0.74 | 2.04 |
| confirm | 1182.0 | 0.3 | 1.74 | 3.48 |
| final | 589.0 | 0.15 | -0.02 | 1.28 |

### By exit

| exit_type | trades | avg_R |
| --- | --- | --- |
| daily RSI closed below 40 | 932.0 | 6.29 |
| stop | 2195.0 | -1.06 |
| stop (gap) | 213.0 | -1.56 |

### By entry year (total R)

| 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| -104.8 | -26.6 | 631.9 | 540.3 | 113.0 | 1787.8 | 270.8 | 114.6 | -126.2 |

### Sensitivity

Skipped (--quick).

Full tables and interactive charts: `report.html`. Interpretation belongs in the conversation or a note added below,
not in the numbers above.
