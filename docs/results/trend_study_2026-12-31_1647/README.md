# trend_study run of 31 Dec 2026 16:47: Weinstein vs our cup mix on today's 499 stocks (headline = most consistent: weinstein + w30 + candle)

- Rules tested: `rules/gfs_playbook.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 960ceb8 plus 8 uncommitted changed files (listed in settings.yaml))
- Files: `summary.csv`, `by_year.csv`, `trades.csv`

GFS entries x exits on every stored stock, one position per stock, costs, R from the first stop. In-sample 2017-2021, out-of-sample 2022-2026. Survivorship caveat: today's Nifty 500 list.

| entry | exit | stop | trades | win_rate | avg_R | median_R | total_R | R_without_top_20 | profit_factor | stocks_positive | avg_days | years_positive | worst_year_R | avg_R_2017_21 | avg_R_2022_26 | trades_2022_26 | both_halves | enough |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| weinstein | w30 | candle | 2852 | 0.488 | 1.04 | -0.03 | 2965.8 | 2413.4 | 4.62 | 0.82 | 197.4 | 0.82 | -44.8 | 0.94 | 1.216 | 1036 | True | True |
| weinstein | sma150_close | candle | 2891 | 0.481 | 0.993 | -0.06 | 2870.5 | 2331.3 | 4.61 | 0.82 | 188.7 | 0.82 | -43.6 | 0.896 | 1.164 | 1050 | True | True |
| cup_hilip | sma150_close | candle | 2096 | 0.253 | 1.727 | -1.02 | 3620.3 | 2257.1 | 3.24 | 0.53 | 89.0 | 0.76 | -53.8 | 1.429 | 2.202 | 808 | True | True |
| cup_hilip | w30 | candle | 2090 | 0.25 | 1.752 | -1.02 | 3662.6 | 2288.9 | 3.24 | 0.53 | 91.5 | 0.76 | -51.7 | 1.501 | 2.149 | 811 | True | True |

Total R by entry year:

| entry | exit | stop | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cup_hilip | sma150_close | candle | -5.0 | -39.0 | 57.0 | 339.0 | 536.0 | 15.0 | 56.0 | 304.0 | -54.0 | 45.0 | 511.0 | 78.0 | 175.0 | 1611.0 | -34.0 | 16.0 | 12.0 |
| cup_hilip | w30 | candle | -5.0 | -39.0 | 51.0 | 364.0 | 542.0 | 18.0 | 73.0 | 317.0 | -52.0 | 45.0 | 524.0 | 81.0 | 180.0 | 1587.0 | -44.0 | 10.0 | 10.0 |
| weinstein | sma150_close | candle | -44.0 | -8.0 | 75.0 | 281.0 | 435.0 | 12.0 | 120.0 | 196.0 | -39.0 | 30.0 | 495.0 | 95.0 | 221.0 | 860.0 | 42.0 | 62.0 | 38.0 |
| weinstein | w30 | candle | -45.0 | -9.0 | 72.0 | 300.0 | 425.0 | 10.0 | 119.0 | 204.0 | -41.0 | 90.0 | 485.0 | 96.0 | 248.0 | 861.0 | 60.0 | 62.0 | 28.0 |
