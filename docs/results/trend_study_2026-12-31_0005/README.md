# trend_study run of 31 Dec 2026 00:05: cup rules round 4: confirm on the 205-stock bucket (headline = most consistent: cup_hilip + sma150_close + candle)

- Rules tested: `rules/gfs_playbook.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 61d7c49 plus 23 uncommitted changed files (listed in settings.yaml))
- Files: `summary.csv`, `by_year.csv`, `trades.csv`

GFS entries x exits on every stored stock, one position per stock, costs, R from the first stop. In-sample 2017-2021, out-of-sample 2022-2026. Survivorship caveat: today's Nifty 500 list.

| entry | exit | stop | trades | win_rate | avg_R | median_R | total_R | R_without_top_20 | profit_factor | stocks_positive | avg_days | years_positive | worst_year_R | avg_R_2017_21 | avg_R_2022_26 | trades_2022_26 | both_halves | enough |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cup_hilip | sma150_close | candle | 1234 | 0.241 | 1.508 | -1.03 | 1860.3 | 845.7 | 2.93 | 0.59 | 88.0 | 0.65 | -38.7 | 1.426 | 1.691 | 380 | True | True |
| cup_h22_hi_tt | sma150_close | candle | 397 | 0.212 | 1.222 | -1.03 | 485.2 | -66.8 | 2.52 | 0.32 | 81.7 | 0.62 | -20.0 | 1.273 | 1.136 | 148 | True | True |
| cup_hilip_tt | sma150_close | candle | 401 | 0.209 | 1.201 | -1.03 | 481.5 | -70.5 | 2.49 | 0.32 | 81.2 | 0.62 | -20.0 | 1.247 | 1.122 | 149 | True | True |
| cup_d3_hi_tt | sma150_close | candle | 353 | 0.204 | 1.127 | -1.03 | 397.9 | -89.1 | 2.4 | 0.3 | 80.6 | 0.62 | -15.1 | 1.247 | 0.899 | 122 | True | True |
| cup | sma150_close | candle | 458 | 0.225 | 1.238 | -1.03 | 566.8 | -4.9 | 2.57 | 0.39 | 83.8 | 0.38 | -20.5 | 0.749 | 2.073 | 169 | True | True |

Total R by entry year:

| entry | exit | stop | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cup | sma150_close | candle | - | -9.0 | -1.0 | 26.0 | 84.0 | -5.0 | 29.0 | 142.0 | -12.0 | -21.0 | -6.0 | -12.0 | -11.0 | 390.0 | 1.0 | -16.0 | -14.0 |
| cup_d3_hi_tt | sma150_close | candle | - | -3.0 | 3.0 | 105.0 | 41.0 | -11.0 | 46.0 | 85.0 | -7.0 | -15.0 | 7.0 | 37.0 | 20.0 | 98.0 | -12.0 | 13.0 | -9.0 |
| cup_h22_hi_tt | sma150_close | candle | - | -4.0 | 2.0 | 104.0 | 75.0 | -8.0 | 49.0 | 85.0 | -10.0 | -17.0 | 8.0 | 33.0 | 15.0 | 177.0 | -17.0 | 13.0 | -20.0 |
| cup_hilip | sma150_close | candle | -6.0 | -31.0 | 31.0 | 322.0 | 371.0 | 18.0 | 57.0 | 152.0 | -39.0 | -37.0 | 384.0 | -4.0 | 34.0 | 629.0 | 1.0 | 9.0 | -30.0 |
| cup_hilip_tt | sma150_close | candle | - | -5.0 | 2.0 | 104.0 | 75.0 | -8.0 | 48.0 | 85.0 | -10.0 | -19.0 | 8.0 | 33.0 | 14.0 | 177.0 | -17.0 | 13.0 | -20.0 |
