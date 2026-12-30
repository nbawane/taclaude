# trend_study run of 30 Dec 2026 23:58: cup rules round 1: each rule alone, candle-low stop, 150 SMA exit (headline = most consistent: cup_hilip + sma150_close + candle)

- Rules tested: `rules/gfs_playbook.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 61d7c49 plus 19 uncommitted changed files (listed in settings.yaml))
- Files: `summary.csv`, `by_year.csv`, `trades.csv`

GFS entries x exits on every stored stock, one position per stock, costs, R from the first stop. In-sample 2017-2021, out-of-sample 2022-2026. Survivorship caveat: today's Nifty 500 list.

| entry | exit | stop | trades | win_rate | avg_R | median_R | total_R | R_without_top_20 | profit_factor | stocks_positive | avg_days | years_positive | worst_year_R | avg_R_2017_21 | avg_R_2022_26 | trades_2022_26 | both_halves | enough |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cup_hilip | sma150_close | candle | 2093 | 0.253 | 1.731 | -1.02 | 3623.3 | 2260.2 | 3.24 | 0.53 | 89.0 | 0.76 | -53.8 | 1.433 | 2.206 | 807 | True | True |
| cup_nohandle | sma150_close | candle | 1786 | 0.261 | 1.81 | -1.02 | 3233.3 | 1938.5 | 3.38 | 0.51 | 91.9 | 0.71 | -48.5 | 1.534 | 2.266 | 675 | True | True |
| cup_loose | sma150_close | candle | 1016 | 0.244 | 1.485 | -1.03 | 1508.6 | 611.4 | 2.92 | 0.42 | 87.1 | 0.62 | -39.3 | 0.777 | 2.477 | 423 | True | True |
| cup | sma150_close | candle | 730 | 0.236 | 1.388 | -1.03 | 1013.1 | 242.3 | 2.76 | 0.37 | 85.1 | 0.56 | -27.8 | 0.589 | 2.434 | 316 | True | True |
| cup_drift | sma150_close | candle | 709 | 0.234 | 1.415 | -1.03 | 1003.1 | 225.7 | 2.79 | 0.36 | 84.7 | 0.56 | -26.7 | 0.571 | 2.482 | 313 | True | True |
| cup_h22 | sma150_close | candle | 700 | 0.24 | 1.454 | -1.03 | 1018.0 | 247.3 | 2.85 | 0.38 | 85.9 | 0.5 | -26.7 | 0.614 | 2.575 | 300 | True | True |
| cup_vol | sma150_close | candle | 522 | 0.272 | 1.379 | -1.02 | 719.6 | 187.2 | 2.85 | 0.38 | 96.9 | 0.5 | -15.2 | 0.747 | 2.087 | 246 | True | True |
| cup_d3 | sma150_close | candle | 504 | 0.244 | 1.709 | -1.03 | 861.4 | 143.2 | 3.15 | 0.36 | 89.1 | 0.5 | -18.4 | 0.593 | 3.185 | 217 | True | True |
| cup_tt | sma150_close | candle | 171 | 0.269 | 1.317 | -1.02 | 225.1 | -80.9 | 2.6 | 0.31 | 94.5 | 0.44 | -12.0 | 0.953 | 1.828 | 71 | True | True |
| cup_mkt | sma150_close | candle | 327 | 0.235 | 1.686 | -1.03 | 551.5 | -39.4 | 3.19 | 0.32 | 85.3 | 0.4 | -28.0 | 0.046 | 3.076 | 177 | True | True |
| cup_m200 | sma150_close | candle | 412 | 0.228 | 1.686 | -1.03 | 694.5 | -6.0 | 3.08 | 0.31 | 82.9 | 0.4 | -21.2 | -0.156 | 2.573 | 278 | False | True |

Total R by entry year:

| entry | exit | stop | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cup | sma150_close | candle | - | -12.0 | 3.0 | 24.0 | 100.0 | 0.0 | 31.0 | 139.0 | -18.0 | -28.0 | -10.0 | 15.0 | -16.0 | 803.0 | 8.0 | -19.0 | -8.0 |
| cup_d3 | sma150_close | candle | - | -10.0 | 4.0 | 33.0 | 45.0 | -2.0 | 33.0 | 103.0 | -14.0 | -18.0 | 1.0 | -4.0 | 5.0 | 706.0 | -3.0 | -17.0 | -0.0 |
| cup_drift | sma150_close | candle | - | -9.0 | 4.0 | 25.0 | 89.0 | 0.0 | 26.0 | 132.0 | -16.0 | -27.0 | -9.0 | 11.0 | -14.0 | 809.0 | 8.0 | -18.0 | -8.0 |
| cup_h22 | sma150_close | candle | - | -11.0 | -5.0 | 25.0 | 101.0 | 1.0 | 32.0 | 140.0 | -19.0 | -27.0 | -9.0 | 17.0 | -12.0 | 799.0 | 7.0 | -11.0 | -10.0 |
| cup_hilip | sma150_close | candle | -5.0 | -39.0 | 57.0 | 339.0 | 536.0 | 15.0 | 56.0 | 305.0 | -54.0 | 46.0 | 511.0 | 78.0 | 176.0 | 1611.0 | -34.0 | 16.0 | 12.0 |
| cup_loose | sma150_close | candle | - | -21.0 | 45.0 | 16.0 | 166.0 | -12.0 | 30.0 | 140.0 | -22.0 | -39.0 | 97.0 | 61.0 | 30.0 | 1010.0 | -2.0 | -5.0 | 15.0 |
| cup_m200 | sma150_close | candle | - | - | - | - | - | - | - | 7.0 | -11.0 | -21.0 | -10.0 | 15.0 | -17.0 | 755.0 | 8.0 | -11.0 | -20.0 |
| cup_mkt | sma150_close | candle | - | - | - | - | - | - | - | 18.0 | -9.0 | -9.0 | -9.0 | 16.0 | -28.0 | 585.0 | -1.0 | -13.0 | 2.0 |
| cup_nohandle | sma150_close | candle | -5.0 | -33.0 | 43.0 | 349.0 | 505.0 | 12.0 | 22.0 | 319.0 | -48.0 | -42.0 | 481.0 | 101.0 | 182.0 | 1332.0 | -14.0 | 4.0 | 27.0 |
| cup_tt | sma150_close | candle | - | -3.0 | -1.0 | 21.0 | 13.0 | -2.0 | 11.0 | 70.0 | -9.0 | -12.0 | -4.0 | 11.0 | 3.0 | 140.0 | -7.0 | -2.0 | -4.0 |
| cup_vol | sma150_close | candle | - | -6.0 | 8.0 | -10.0 | 100.0 | 14.0 | -9.0 | 131.0 | -9.0 | -15.0 | -15.0 | 17.0 | -2.0 | 515.0 | 3.0 | -4.0 | 1.0 |
