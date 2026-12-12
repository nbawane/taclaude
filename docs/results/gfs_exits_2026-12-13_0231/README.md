# gfs_exits run of 13 Dec 2026 02:31: advanced GFS = daily RSI dip held 57-63; exits compared

- Rules tested: `rules/gfs_advanced.py`, `rules/gfs_spec.md`, `rules/gfs_related_videos.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 9fbee99 plus 47 uncommitted changed files (listed in settings.yaml))
- Files: `report.html`, `trades_stocks.csv`, `trades_indices.csv`, `stocks_by_exit.csv`, `stocks_by_exit_period.csv`, `indices_by_exit.csv`, `signals.csv`

# GFS exits compared (value 40 and advanced 60 entries, no reward-to-risk filter)

Run note: advanced GFS = daily RSI dip held 57-63; exits compared

Entries: **value** = daily RSI pullback to about 40
that holds (basic GFS); **advanced** = daily RSI was at or above 63, dips to a low between 57 and 63 without closing
below 57. Both need monthly and weekly RSI above 60 (last completed candles) and a green candle with RSI turning up;
buy stop above it (2 days), first stop below it. Every signal traded on its own with each exit; costs and slippage
included in returns (R is before costs). 441 stocks (Yahoo, adjusted) plus Nifty 50, Nifty Bank and
NSE:NIFTY1!.

Exits: `trail_3` = stop under the lowest low of the last 3 candles (video); `trail_5` = stop under the lowest low of the last 5 candles (video); `rsi_55` = daily RSI closes below 55; `rsi_40` = daily RSI closes below 40; `weekly_60` = weekly RSI (last completed) below 60; `target_2R` = fixed target at 2x the risk. The first stop is always active.

## Signals

| entry_type | signals | filled |
| --- | --- | --- |
| advanced_60 | 7174 | 0.653 |
| value_40 | 1911 | 0.672 |

## Stocks, by entry and exit

| entry_type | exit_kind | trades | win_rate | avg_R | median_R | avg_return | median_return | profit_factor | avg_days | best_R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| advanced_60 | rsi_40 | 4664 | 22.34% | 1.12 | -1.0 | 4.11% | -2.83% | 2.36 | 25.4 | 190.8 |
| advanced_60 | rsi_55 | 4675 | 29.71% | 0.54 | -1.0 | 1.73% | -2.18% | 1.73 | 11.5 | 68.0 |
| advanced_60 | target_2R | 4676 | 40.4% | 0.22 | -1.0 | 0.76% | -2.24% | 1.3 | 6.9 | 7.2 |
| advanced_60 | trail_3 | 4679 | 27.91% | 0.21 | -0.34 | 0.38% | -1.28% | 1.25 | 3.9 | 46.6 |
| advanced_60 | trail_5 | 4679 | 24.04% | 0.24 | -0.38 | 0.46% | -1.41% | 1.28 | 5.1 | 45.1 |
| advanced_60 | weekly_60 | 4665 | 22.55% | 1.37 | -1.0 | 5.31% | -2.86% | 2.73 | 28.6 | 182.4 |
| value_40 | rsi_40 | 1284 | 24.61% | 1.15 | -1.0 | 4.74% | -2.96% | 2.47 | 27.1 | 170.8 |
| value_40 | rsi_55 | 1284 | 44.0% | 0.13 | -0.03 | 0.3% | -0.33% | 1.24 | 3.6 | 14.8 |
| value_40 | target_2R | 1284 | 40.03% | 0.2 | -1.0 | 0.72% | -2.61% | 1.25 | 9.2 | 6.5 |
| value_40 | trail_3 | 1284 | 28.74% | 0.2 | -0.28 | 0.64% | -1.26% | 1.43 | 4.2 | 18.2 |
| value_40 | trail_5 | 1284 | 25.62% | 0.2 | -0.33 | 0.75% | -1.4% | 1.47 | 5.3 | 23.3 |
| value_40 | weekly_60 | 1284 | 28.97% | 0.85 | -1.0 | 3.54% | -2.63% | 2.22 | 22.7 | 155.6 |

## Stocks, by period (build up to 2022, confirm 2023-24, final 2025 on)

| entry_type | exit_kind | period | trades | win_rate | avg_R | median_R | avg_return | median_return | profit_factor | avg_days | best_R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| advanced_60 | rsi_40 | build | 1996 | 20.29% | 0.89 | -1.0 | 3.33% | -2.95% | 2.05 | 24.2 | 136.9 |
| advanced_60 | rsi_40 | confirm | 1952 | 27.2% | 1.74 | -1.0 | 6.53% | -2.6% | 3.29 | 29.1 | 190.8 |
| advanced_60 | rsi_40 | final | 716 | 14.8% | 0.04 | -1.0 | -0.33% | -2.93% | 0.89 | 18.5 | 148.9 |
| advanced_60 | rsi_55 | build | 1996 | 27.51% | 0.35 | -1.0 | 1.07% | -2.33% | 1.42 | 10.8 | 60.0 |
| advanced_60 | rsi_55 | confirm | 1952 | 33.86% | 0.91 | -0.76 | 3.03% | -1.96% | 2.38 | 12.9 | 68.0 |
| advanced_60 | rsi_55 | final | 727 | 24.62% | 0.1 | -1.0 | 0.05% | -2.29% | 1.02 | 9.6 | 66.4 |
| advanced_60 | target_2R | build | 1996 | 37.88% | 0.14 | -1.0 | 0.44% | -2.46% | 1.16 | 6.9 | 6.1 |
| advanced_60 | target_2R | confirm | 1952 | 45.39% | 0.38 | -1.0 | 1.39% | -1.88% | 1.61 | 6.8 | 7.2 |
| advanced_60 | target_2R | final | 728 | 33.93% | 0.01 | -1.0 | -0.06% | -2.51% | 0.98 | 7.0 | 6.0 |
| advanced_60 | trail_3 | build | 1996 | 25.55% | 0.14 | -0.36 | 0.07% | -1.39% | 1.04 | 3.7 | 46.6 |
| advanced_60 | trail_3 | confirm | 1952 | 31.4% | 0.34 | -0.29 | 0.89% | -1.17% | 1.64 | 4.2 | 26.3 |
| advanced_60 | trail_3 | final | 731 | 25.03% | 0.08 | -0.35 | -0.12% | -1.29% | 0.92 | 3.8 | 20.1 |
| advanced_60 | trail_5 | build | 1996 | 21.69% | 0.12 | -0.4 | 0.02% | -1.51% | 1.01 | 4.6 | 45.1 |
| advanced_60 | trail_5 | confirm | 1952 | 27.77% | 0.42 | -0.35 | 1.17% | -1.31% | 1.78 | 5.6 | 25.1 |
| advanced_60 | trail_5 | final | 731 | 20.52% | 0.06 | -0.41 | -0.23% | -1.41% | 0.86 | 4.9 | 32.4 |
| advanced_60 | weekly_60 | build | 1996 | 20.49% | 0.88 | -1.0 | 3.55% | -2.97% | 2.1 | 26.2 | 70.0 |
| advanced_60 | weekly_60 | confirm | 1952 | 27.05% | 2.37 | -1.0 | 9.2% | -2.63% | 4.18 | 34.6 | 182.4 |
| advanced_60 | weekly_60 | final | 717 | 16.04% | 0.03 | -1.0 | -0.41% | -2.93% | 0.87 | 18.9 | 154.5 |
| value_40 | rsi_40 | build | 584 | 24.32% | 0.96 | -1.0 | 4.58% | -3.05% | 2.39 | 28.1 | 103.5 |
| value_40 | rsi_40 | confirm | 504 | 28.17% | 1.93 | -1.0 | 7.3% | -2.76% | 3.33 | 29.2 | 170.8 |
| value_40 | rsi_40 | final | 196 | 16.33% | -0.26 | -1.0 | -1.35% | -3.04% | 0.58 | 18.5 | 20.1 |
| value_40 | rsi_55 | build | 584 | 43.32% | 0.13 | -0.03 | 0.32% | -0.38% | 1.24 | 3.7 | 10.8 |
| value_40 | rsi_55 | confirm | 504 | 45.04% | 0.18 | -0.01 | 0.51% | -0.25% | 1.4 | 3.8 | 14.8 |
| value_40 | rsi_55 | final | 196 | 43.37% | -0.01 | -0.05 | -0.3% | -0.41% | 0.74 | 3.0 | 6.4 |
| value_40 | target_2R | build | 584 | 39.04% | 0.17 | -1.0 | 0.61% | -2.75% | 1.21 | 9.1 | 3.9 |
| value_40 | target_2R | confirm | 504 | 43.65% | 0.3 | -1.0 | 1.18% | -2.3% | 1.43 | 9.9 | 6.5 |
| value_40 | target_2R | final | 196 | 33.67% | -0.01 | -1.0 | -0.16% | -2.71% | 0.94 | 8.1 | 2.7 |
| value_40 | trail_3 | build | 584 | 27.91% | 0.22 | -0.3 | 0.63% | -1.4% | 1.4 | 4.2 | 18.0 |
| value_40 | trail_3 | confirm | 504 | 30.75% | 0.26 | -0.27 | 1.06% | -1.16% | 1.73 | 4.4 | 18.2 |
| value_40 | trail_3 | final | 196 | 26.02% | -0.02 | -0.26 | -0.39% | -1.13% | 0.7 | 3.5 | 8.0 |
| value_40 | trail_5 | build | 584 | 24.83% | 0.23 | -0.35 | 0.79% | -1.51% | 1.47 | 5.4 | 14.9 |
| value_40 | trail_5 | confirm | 504 | 28.37% | 0.28 | -0.3 | 1.24% | -1.25% | 1.81 | 5.7 | 23.3 |
| value_40 | trail_5 | final | 196 | 20.92% | -0.06 | -0.34 | -0.59% | -1.41% | 0.63 | 4.3 | 10.2 |
| value_40 | weekly_60 | build | 584 | 28.25% | 0.58 | -1.0 | 2.81% | -2.8% | 1.94 | 22.1 | 40.4 |
| value_40 | weekly_60 | confirm | 504 | 31.15% | 1.58 | -1.0 | 6.26% | -2.45% | 3.17 | 26.6 | 155.6 |
| value_40 | weekly_60 | final | 196 | 25.51% | -0.21 | -1.0 | -1.25% | -2.59% | 0.54 | 14.8 | 20.5 |

## Indices and NIFTY1!

| symbol | entry_type | exit_kind | trades | win_rate | avg_R | median_R | avg_return | median_return | profit_factor | avg_days | best_R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NSE:NIFTY1! | advanced_60 | rsi_40 | 25 | 16.0% | -0.38 | -1.0 | -0.57% | -1.22% | 0.49 | 17.4 | 5.0 |
| NSE:NIFTY1! | advanced_60 | rsi_55 | 25 | 16.0% | -0.34 | -1.0 | -0.64% | -1.07% | 0.38 | 8.6 | 5.8 |
| NSE:NIFTY1! | advanced_60 | target_2R | 25 | 44.0% | 0.24 | -1.0 | -0.05% | -0.94% | 0.94 | 4.6 | 2.2 |
| NSE:NIFTY1! | advanced_60 | trail_3 | 25 | 24.0% | 0.03 | -0.2 | -0.26% | -0.54% | 0.54 | 3.0 | 2.8 |
| NSE:NIFTY1! | advanced_60 | trail_5 | 25 | 16.0% | -0.16 | -0.28 | -0.44% | -0.57% | 0.29 | 3.6 | 3.8 |
| NSE:NIFTY1! | advanced_60 | weekly_60 | 25 | 12.0% | -0.54 | -1.0 | -0.75% | -1.22% | 0.37 | 16.2 | 5.5 |
| NSE:NIFTY1! | value_40 | rsi_40 | 10 | 20.0% | -0.11 | -1.0 | -0.49% | -1.05% | 0.56 | 19.6 | 4.0 |
| NSE:NIFTY1! | value_40 | rsi_55 | 10 | 20.0% | -0.23 | -0.3 | -0.55% | -0.58% | 0.13 | 2.5 | 0.5 |
| NSE:NIFTY1! | value_40 | target_2R | 10 | 40.0% | 0.2 | -1.0 | 0.18% | -1.01% | 1.18 | 8.7 | 2.0 |
| NSE:NIFTY1! | value_40 | trail_3 | 10 | 20.0% | 0.34 | -0.14 | 0.16% | -0.41% | 1.34 | 4.6 | 5.0 |
| NSE:NIFTY1! | value_40 | trail_5 | 10 | 20.0% | 0.39 | -0.14 | 0.2% | -0.41% | 1.43 | 5.5 | 5.8 |
| NSE:NIFTY1! | value_40 | weekly_60 | 10 | 40.0% | -0.18 | -1.0 | -0.41% | -1.01% | 0.6 | 10.8 | 1.9 |
| Nifty 50 | advanced_60 | rsi_40 | 26 | 11.54% | -0.46 | -1.0 | -0.79% | -1.23% | 0.37 | 17.8 | 8.8 |
| Nifty 50 | advanced_60 | rsi_55 | 26 | 19.23% | -0.34 | -1.0 | -0.74% | -1.12% | 0.3 | 7.7 | 5.8 |
| Nifty 50 | advanced_60 | target_2R | 26 | 34.62% | -0.04 | -1.0 | -0.42% | -1.12% | 0.58 | 5.0 | 2.4 |
| Nifty 50 | advanced_60 | trail_3 | 26 | 15.38% | -0.2 | -0.29 | -0.56% | -0.61% | 0.23 | 2.7 | 2.8 |
| Nifty 50 | advanced_60 | trail_5 | 26 | 11.54% | -0.24 | -0.42 | -0.59% | -0.65% | 0.23 | 3.2 | 3.9 |
| Nifty 50 | advanced_60 | weekly_60 | 26 | 11.54% | -0.44 | -1.0 | -0.8% | -1.2% | 0.34 | 16.5 | 8.8 |
| Nifty 50 | value_40 | rsi_40 | 9 | 22.22% | -0.17 | -1.0 | -0.53% | -1.35% | 0.56 | 21.4 | 3.6 |
| Nifty 50 | value_40 | rsi_55 | 9 | 33.33% | 0.04 | -0.07 | -0.19% | -0.3% | 0.41 | 2.8 | 0.8 |
| Nifty 50 | value_40 | target_2R | 9 | 33.33% | 0.0 | -1.0 | -0.23% | -1.29% | 0.79 | 11.4 | 2.0 |
| Nifty 50 | value_40 | trail_3 | 9 | 44.44% | 0.2 | 0.06 | 0.08% | -0.16% | 1.31 | 5.0 | 1.6 |
| Nifty 50 | value_40 | trail_5 | 9 | 22.22% | 0.53 | -0.01 | 0.4% | -0.24% | 2.36 | 7.4 | 5.2 |
| Nifty 50 | value_40 | weekly_60 | 9 | 22.22% | -0.32 | -1.0 | -0.65% | -1.22% | 0.37 | 14.6 | 1.8 |
| Nifty Bank | advanced_60 | rsi_40 | 20 | 5.0% | -0.89 | -1.0 | -1.47% | -1.51% | 0.09 | 7.6 | 2.5 |
| Nifty Bank | advanced_60 | rsi_55 | 20 | 10.0% | -0.78 | -1.0 | -1.28% | -1.37% | 0.05 | 5.1 | 1.0 |
| Nifty Bank | advanced_60 | target_2R | 20 | 15.0% | -0.57 | -1.0 | -1.22% | -1.51% | 0.18 | 5.2 | 2.2 |
| Nifty Bank | advanced_60 | trail_3 | 20 | 5.0% | -0.46 | -0.43 | -0.82% | -0.74% | 0.04 | 2.6 | 0.4 |
| Nifty Bank | advanced_60 | trail_5 | 20 | 5.0% | -0.52 | -0.56 | -0.94% | -0.88% | 0.01 | 3.4 | 0.4 |
| Nifty Bank | advanced_60 | weekly_60 | 20 | 0.0% | -1.03 | -1.0 | -1.65% | -1.51% | 0.0 | 7.7 | -0.4 |
| Nifty Bank | value_40 | rsi_40 | 8 | 0.0% | -1.05 | -1.0 | -2.09% | -2.19% | 0.0 | 5.8 | -1.0 |
| Nifty Bank | value_40 | rsi_55 | 8 | 0.0% | -0.62 | -0.7 | -1.1% | -0.94% | 0.0 | 2.8 | 0.0 |
| Nifty Bank | value_40 | target_2R | 8 | 0.0% | -1.05 | -1.0 | -2.09% | -2.19% | 0.0 | 5.8 | -1.0 |
| Nifty Bank | value_40 | trail_3 | 8 | 12.5% | -0.59 | -0.62 | -0.99% | -0.99% | 0.1 | 2.9 | 0.3 |
| Nifty Bank | value_40 | trail_5 | 8 | 12.5% | -0.62 | -0.62 | -1.08% | -0.99% | 0.02 | 2.9 | 0.1 |
| Nifty Bank | value_40 | weekly_60 | 8 | 0.0% | -0.85 | -1.0 | -1.54% | -1.23% | 0.0 | 2.2 | -0.0 |

Notes: signals overlap in time across stocks and within a stock (each is traded on its own), so the numbers describe
the setups and exits, not an account. Survivorship bias: today's Nifty 500 list.
