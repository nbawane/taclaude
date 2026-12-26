# gfs_variants run of 13 Dec 2026 03:50: 38 floor, 40 cross, Friday fix, breakout entry, profit locks

- Rules tested: `rules/gfs_advanced.py`, `rules/gfs_spec.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 614f1ce plus 16 uncommitted changed files (listed in settings.yaml))
- Files: `trades.csv.gz`, `signals.csv`, `stocks.csv`, `stocks_final_2025_on.csv`, `indices.csv`

# GFS rule variants compared

Run note: 38 floor, 40 cross, Friday fix, breakout entry, profit locks

Variants: A = baseline (value buy holds 40);
B = value-buy floor 38; C = also the 40-cross value buy (dip under 40, not below 38, close back above 40 on a green
candle); D = Friday fix (a week or month counts from its own last close); E = B + C + D. Entries: value (40),
advanced (daily RSI holds 57-63), breakout (monthly, weekly and daily RSI all turn above 60 on a green candle). All
need monthly and weekly RSI above 60; buy stop above the signal candle (2 days), first stop below it. Exits:
`trail_3` = stop under the lowest low of the last 3 candles (video); `trail_5` = stop under the lowest low of the last 5 candles (video); `rsi_55` = daily RSI closes below 55; `rsi_40` = daily RSI closes below 40; `weekly_60` = weekly RSI (last completed) below 60; `target_2R` = fixed target at 2x the risk; `lock2R_weekly_60` = weekly RSI below 60, and the stop moves to the entry price once the trade is +2R; `lock2R_rsi_55` = daily RSI below 55, and the stop moves to the entry price once the trade is +2R; `trail3_after_1R` = first stop until the trade is +1R, then the 3-candle trail. Each signal traded on its own, costs
included. 443 stocks plus Nifty 50, Nifty Bank, NSE:NIFTY1!.

## Signals per variant (stocks)

| entry_type | A_baseline | B_floor_38 | C_cross_40 | D_friday | E_all_three |
| --- | --- | --- | --- | --- | --- |
| advanced_60 | 7171 | 7171 | 7171 | 7350 | 7350 |
| breakout | 13088 | 13088 | 13088 | 13837 | 13837 |
| value_40 | 1911 | 2297 | 2417 | 1764 | 2235 |

### value_40: average return per trade (%), stocks

| exit_kind | A_baseline | B_floor_38 | C_cross_40 | D_friday | E_all_three |
| --- | --- | --- | --- | --- | --- |
| lock2R_rsi_55 | 0.29 | 0.36 | 0.32 | 0.3 | 0.35 |
| lock2R_weekly_60 | 3.28 | 3.12 | 2.95 | 3.4 | 3.19 |
| rsi_40 | 4.74 | 4.48 | 4.63 | 4.78 | 4.75 |
| rsi_55 | 0.3 | 0.37 | 0.33 | 0.3 | 0.35 |
| target_2R | 0.72 | 0.63 | 0.57 | 0.7 | 0.65 |
| trail3_after_1R | 0.97 | 0.86 | 0.9 | 0.97 | 0.93 |
| trail_3 | 0.64 | 0.55 | 0.5 | 0.61 | 0.47 |
| trail_5 | 0.75 | 0.75 | 0.69 | 0.71 | 0.66 |
| weekly_60 | 3.54 | 3.36 | 3.25 | 3.68 | 3.49 |

### value_40: profit factor, stocks

| exit_kind | A_baseline | B_floor_38 | C_cross_40 | D_friday | E_all_three |
| --- | --- | --- | --- | --- | --- |
| lock2R_rsi_55 | 1.233 | 1.289 | 1.256 | 1.234 | 1.272 |
| lock2R_weekly_60 | 2.28 | 2.203 | 2.13 | 2.289 | 2.19 |
| rsi_40 | 2.472 | 2.382 | 2.428 | 2.474 | 2.455 |
| rsi_55 | 1.236 | 1.29 | 1.258 | 1.236 | 1.274 |
| target_2R | 1.252 | 1.214 | 1.195 | 1.243 | 1.217 |
| trail3_after_1R | 1.434 | 1.377 | 1.396 | 1.43 | 1.402 |
| trail_3 | 1.433 | 1.366 | 1.332 | 1.408 | 1.311 |
| trail_5 | 1.471 | 1.467 | 1.422 | 1.443 | 1.401 |
| weekly_60 | 2.219 | 2.155 | 2.115 | 2.241 | 2.173 |

### value_40: profit factor from 2025 on, stocks

| exit_kind | A_baseline | B_floor_38 | C_cross_40 | D_friday | E_all_three |
| --- | --- | --- | --- | --- | --- |
| lock2R_rsi_55 | 0.751 | 0.755 | 0.746 | 0.794 | 0.769 |
| lock2R_weekly_60 | 0.525 | 0.493 | 0.483 | 0.452 | 0.403 |
| rsi_40 | 0.584 | 0.513 | 0.497 | 0.624 | 0.535 |
| rsi_55 | 0.739 | 0.743 | 0.735 | 0.781 | 0.756 |
| target_2R | 0.941 | 0.848 | 0.87 | 0.938 | 0.872 |
| trail3_after_1R | 0.968 | 0.901 | 1.079 | 1.039 | 1.162 |
| trail_3 | 0.705 | 0.74 | 0.735 | 0.716 | 0.744 |
| trail_5 | 0.633 | 0.637 | 0.61 | 0.663 | 0.633 |
| weekly_60 | 0.544 | 0.512 | 0.502 | 0.459 | 0.41 |

### advanced_60: average return per trade (%), stocks

| exit_kind | A_baseline | B_floor_38 | C_cross_40 | D_friday | E_all_three |
| --- | --- | --- | --- | --- | --- |
| lock2R_rsi_55 | 1.66 | 1.66 | 1.66 | 1.62 | 1.62 |
| lock2R_weekly_60 | 4.6 | 4.6 | 4.6 | 4.59 | 4.59 |
| rsi_40 | 4.11 | 4.11 | 4.11 | 4.07 | 4.07 |
| rsi_55 | 1.73 | 1.73 | 1.73 | 1.69 | 1.69 |
| target_2R | 0.76 | 0.76 | 0.76 | 0.72 | 0.72 |
| trail3_after_1R | 0.72 | 0.72 | 0.72 | 0.69 | 0.69 |
| trail_3 | 0.38 | 0.38 | 0.38 | 0.37 | 0.37 |
| trail_5 | 0.46 | 0.46 | 0.46 | 0.45 | 0.45 |
| weekly_60 | 5.31 | 5.31 | 5.31 | 5.23 | 5.23 |

### advanced_60: profit factor, stocks

| exit_kind | A_baseline | B_floor_38 | C_cross_40 | D_friday | E_all_three |
| --- | --- | --- | --- | --- | --- |
| lock2R_rsi_55 | 1.743 | 1.743 | 1.743 | 1.723 | 1.723 |
| lock2R_weekly_60 | 2.803 | 2.803 | 2.803 | 2.795 | 2.795 |
| rsi_40 | 2.358 | 2.358 | 2.358 | 2.339 | 2.339 |
| rsi_55 | 1.728 | 1.728 | 1.728 | 1.707 | 1.707 |
| target_2R | 1.304 | 1.304 | 1.304 | 1.288 | 1.288 |
| trail3_after_1R | 1.342 | 1.342 | 1.342 | 1.33 | 1.33 |
| trail_3 | 1.254 | 1.254 | 1.254 | 1.248 | 1.248 |
| trail_5 | 1.284 | 1.284 | 1.284 | 1.282 | 1.282 |
| weekly_60 | 2.73 | 2.73 | 2.73 | 2.716 | 2.716 |

### advanced_60: profit factor from 2025 on, stocks

| exit_kind | A_baseline | B_floor_38 | C_cross_40 | D_friday | E_all_three |
| --- | --- | --- | --- | --- | --- |
| lock2R_rsi_55 | 1.02 | 1.02 | 1.02 | 0.989 | 0.989 |
| lock2R_weekly_60 | 0.901 | 0.901 | 0.901 | 0.84 | 0.84 |
| rsi_40 | 0.893 | 0.893 | 0.893 | 0.898 | 0.898 |
| rsi_55 | 1.022 | 1.022 | 1.022 | 0.989 | 0.989 |
| target_2R | 0.975 | 0.975 | 0.975 | 0.978 | 0.978 |
| trail3_after_1R | 0.914 | 0.914 | 0.914 | 0.901 | 0.901 |
| trail_3 | 0.916 | 0.916 | 0.916 | 0.879 | 0.879 |
| trail_5 | 0.857 | 0.857 | 0.857 | 0.829 | 0.829 |
| weekly_60 | 0.87 | 0.87 | 0.87 | 0.801 | 0.801 |

### breakout: average return per trade (%), stocks

| exit_kind | A_baseline | B_floor_38 | C_cross_40 | D_friday | E_all_three |
| --- | --- | --- | --- | --- | --- |
| lock2R_rsi_55 | 1.42 | 1.42 | 1.42 | 1.47 | 1.47 |
| lock2R_weekly_60 | 4.51 | 4.51 | 4.51 | 4.56 | 4.56 |
| rsi_40 | 4.49 | 4.49 | 4.49 | 4.53 | 4.53 |
| rsi_55 | 1.5 | 1.5 | 1.5 | 1.57 | 1.57 |
| target_2R | 0.75 | 0.75 | 0.75 | 0.8 | 0.8 |
| trail3_after_1R | 0.61 | 0.61 | 0.61 | 0.64 | 0.64 |
| trail_3 | 0.2 | 0.2 | 0.2 | 0.22 | 0.22 |
| trail_5 | 0.29 | 0.29 | 0.29 | 0.31 | 0.31 |
| weekly_60 | 5.28 | 5.28 | 5.28 | 5.26 | 5.26 |

### breakout: profit factor, stocks

| exit_kind | A_baseline | B_floor_38 | C_cross_40 | D_friday | E_all_three |
| --- | --- | --- | --- | --- | --- |
| lock2R_rsi_55 | 1.58 | 1.58 | 1.58 | 1.61 | 1.61 |
| lock2R_weekly_60 | 2.492 | 2.492 | 2.492 | 2.535 | 2.535 |
| rsi_40 | 2.295 | 2.295 | 2.295 | 2.315 | 2.315 |
| rsi_55 | 1.591 | 1.591 | 1.591 | 1.623 | 1.623 |
| target_2R | 1.252 | 1.252 | 1.252 | 1.27 | 1.27 |
| trail3_after_1R | 1.25 | 1.25 | 1.25 | 1.268 | 1.268 |
| trail_3 | 1.122 | 1.122 | 1.122 | 1.134 | 1.134 |
| trail_5 | 1.167 | 1.167 | 1.167 | 1.179 | 1.179 |
| weekly_60 | 2.504 | 2.504 | 2.504 | 2.541 | 2.541 |

### breakout: profit factor from 2025 on, stocks

| exit_kind | A_baseline | B_floor_38 | C_cross_40 | D_friday | E_all_three |
| --- | --- | --- | --- | --- | --- |
| lock2R_rsi_55 | 1.109 | 1.109 | 1.109 | 1.175 | 1.175 |
| lock2R_weekly_60 | 0.828 | 0.828 | 0.828 | 0.813 | 0.813 |
| rsi_40 | 0.96 | 0.96 | 0.96 | 0.963 | 0.963 |
| rsi_55 | 1.113 | 1.113 | 1.113 | 1.175 | 1.175 |
| target_2R | 0.891 | 0.891 | 0.891 | 0.912 | 0.912 |
| trail3_after_1R | 0.89 | 0.89 | 0.89 | 0.928 | 0.928 |
| trail_3 | 0.858 | 0.858 | 0.858 | 0.86 | 0.86 |
| trail_5 | 0.834 | 0.834 | 0.834 | 0.84 | 0.84 |
| weekly_60 | 0.812 | 0.812 | 0.812 | 0.787 | 0.787 |

Full tables (win rate, median, days, indices): `stocks.csv`, `stocks_final_2025_on.csv`, `indices.csv`.
Notes: signals overlap in time; today's Nifty 500 list (survivorship bias).
