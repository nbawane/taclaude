# gfs_behaviour run of 12 Dec 2026 23:05: first look: does GFS context make RSI 40 hold?

- Rules tested: `rules/gfs_behaviour.py`, `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 9fbee99 plus 37 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `episodes_stocks.csv`, `episodes_nifty1.csv`, `by_context.csv`, `by_context_depth.csv`, `zone_by_context.csv`, `zone_by_year_gfs.csv`, `nifty1_by_context.csv`, `nifty1_zone_by_context.csv`

# GFS behaviour study (no trade rules)

Run note: first look: does GFS context make RSI 40 hold?

Every daily RSI(14) pullback from 60 on 472 stocks (Yahoo, adjusted,
`yfinance_prices_daily`, today's Nifty 500 list) and NSE:NIFTY1!, 2018-02-01 to 2026-11-19. A pullback starts when daily RSI closes
below 60 and ends when it closes at or above 60 again (or after 120 days). Context = monthly and weekly RSI
of the last completed candles at the start. No entry, stop, target or reward-to-risk.

## Pullbacks by context (stocks)

| context | pullbacks | share | back_to_60 | median_days_to_60 | median_price_drop_to_low | median_ret_20d_after_60 | new_high_within_40d_of_60 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| monthly and weekly above 60 | 15743 | 41.7% | 99.3% | 5.0 | -5.6% | 1.3% | 67.2% |
| neither above 60 | 13559 | 35.9% | 99.0% | 5.0 | -5.3% | 0.5% | 7.6% |
| only one above 60 | 8448 | 22.4% | 99.4% | 5.0 | -5.5% | 1.3% | 26.8% |

## By context and depth (stocks)

| context | depth | pullbacks | share | back_to_60 | median_days_to_60 | median_price_drop_to_low | median_ret_20d_after_60 | new_high_within_40d_of_60 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| monthly and weekly above 60 | 30-40: broke 40 | 2182 | 13.9% | 99.9% | 32.0 | -14.5% | 1.4% | 58.2% |
| monthly and weekly above 60 | 40-45: took support at 40 | 1359 | 8.6% | 100.0% | 15.0 | -9.4% | 1.5% | 74.5% |
| monthly and weekly above 60 | 45-50: dipped toward 40 | 1886 | 12.0% | 100.0% | 9.0 | -7.1% | 1.5% | 76.4% |
| monthly and weekly above 60 | 50-60: shallow, held 50 | 8801 | 55.9% | 100.0% | 2.0 | -3.3% | 1.3% | 74.4% |
| monthly and weekly above 60 | below 30: broke 30 | 1515 | 9.6% | 93.3% | 58.0 | -26.0% | 0.4% | 20.7% |
| neither above 60 | 30-40: broke 40 | 1775 | 13.1% | 100.0% | 30.0 | -13.7% | 1.2% | 6.2% |
| neither above 60 | 40-45: took support at 40 | 1149 | 8.5% | 100.0% | 15.0 | -9.1% | 1.1% | 9.4% |
| neither above 60 | 45-50: dipped toward 40 | 1530 | 11.3% | 100.0% | 9.0 | -6.5% | 0.5% | 8.5% |
| neither above 60 | 50-60: shallow, held 50 | 7306 | 53.9% | 100.0% | 2.0 | -3.0% | 0.4% | 8.9% |
| neither above 60 | below 30: broke 30 | 1799 | 13.3% | 92.3% | 57.0 | -25.3% | 0.2% | 1.7% |
| only one above 60 | 30-40: broke 40 | 1117 | 13.2% | 100.0% | 30.0 | -13.6% | 2.1% | 24.2% |
| only one above 60 | 40-45: took support at 40 | 701 | 8.3% | 100.0% | 16.0 | -9.1% | 1.3% | 32.4% |
| only one above 60 | 45-50: dipped toward 40 | 906 | 10.7% | 100.0% | 9.0 | -6.7% | 0.3% | 29.6% |
| only one above 60 | 50-60: shallow, held 50 | 4674 | 55.3% | 100.0% | 2.0 | -3.1% | 1.2% | 30.5% |
| only one above 60 | below 30: broke 30 | 1050 | 12.4% | 95.0% | 58.0 | -26.1% | 1.1% | 7.0% |

## From the day RSI reaches 45 or lower (causal, stocks)

| context | reached_45 | held_40 | back_to_60 | held_40_and_back_to_60 | up_after_20d | median_ret_10d | median_ret_20d | median_ret_40d | median_max_gain_40d | median_max_drop_40d |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| monthly and weekly above 60 | 5056 | 26.9% | 98.0% | 26.9% | 56.0% | 1.2% | 1.4% | 3.0% | 11.4% | -7.4% |
| neither above 60 | 4723 | 24.3% | 97.1% | 24.3% | 50.4% | 0.2% | 0.1% | 0.8% | 10.0% | -8.1% |
| only one above 60 | 2868 | 24.4% | 98.2% | 24.4% | 50.4% | 0.4% | 0.1% | 0.7% | 10.1% | -8.2% |

## Same, monthly and weekly above 60, by year (stocks)

| year | reached_45 | held_40 | back_to_60 | held_40_and_back_to_60 | up_after_20d | median_ret_10d | median_ret_20d | median_ret_40d | median_max_gain_40d | median_max_drop_40d |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018 | 300 | 20.0% | 95.7% | 20.0% | 46.0% | -0.7% | -1.4% | -1.0% | 8.3% | -10.9% |
| 2019 | 256 | 29.3% | 99.6% | 29.3% | 58.6% | 1.0% | 1.4% | 2.4% | 8.7% | -5.8% |
| 2020 | 270 | 27.8% | 100.0% | 27.8% | 54.4% | 0.3% | 1.1% | 1.3% | 12.2% | -9.1% |
| 2021 | 894 | 29.8% | 98.0% | 29.8% | 55.9% | 1.8% | 1.3% | 4.6% | 13.5% | -6.8% |
| 2022 | 605 | 20.7% | 97.2% | 20.7% | 51.6% | 0.8% | 0.4% | 0.5% | 10.0% | -10.1% |
| 2023 | 635 | 34.3% | 99.7% | 34.3% | 65.4% | 2.1% | 2.8% | 8.6% | 14.3% | -4.9% |
| 2024 | 1184 | 26.4% | 97.4% | 26.4% | 57.6% | 1.9% | 1.8% | 3.9% | 12.7% | -7.9% |
| 2025 | 512 | 22.9% | 97.5% | 22.9% | 49.8% | 0.4% | -0.0% | -0.8% | 8.4% | -7.9% |
| 2026 | 400 | 27.8% | 98.0% | 27.8% | 58.1% | -0.0% | 2.2% | 1.4% | 11.4% | -7.7% |

## NSE:NIFTY1!

| context | pullbacks | share | back_to_60 | median_days_to_60 | median_price_drop_to_low | median_ret_20d_after_60 | new_high_within_40d_of_60 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| monthly and weekly above 60 | 68 | 62.4% | 100.0% | 4.0 | -1.7% | 0.7% | 75.0% |
| neither above 60 | 13 | 11.9% | 100.0% | 3.0 | -1.7% | 3.9% | 15.4% |
| only one above 60 | 28 | 25.7% | 100.0% | 3.0 | -1.9% | 1.6% | 60.7% |

| context | reached_45 | held_40 | back_to_60 | held_40_and_back_to_60 | up_after_20d | median_ret_10d | median_ret_20d | median_ret_40d | median_max_gain_40d | median_max_drop_40d |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| monthly and weekly above 60 | 25 | 24.0% | 100.0% | 24.0% | 52.0% | 0.8% | 0.5% | 2.1% | 4.1% | -3.5% |
| neither above 60 | 3 | 33.3% | 100.0% | 33.3% | 66.7% | 3.6% | 2.0% | -1.5% | 4.0% | -2.6% |
| only one above 60 | 7 | 28.6% | 100.0% | 28.6% | 85.7% | 2.2% | 5.0% | 7.3% | 8.6% | -1.5% |

Notes: "(hindsight)" measures such as the drop to the low use the pullback's lowest point. Survivorship bias: today's
Nifty 500 list. Overlapping pullbacks of different stocks in the same weeks are not independent.
