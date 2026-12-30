# trend_study run of 30 Dec 2026 01:41: round 9 GFS only (bucket): all variants, 8% stop, 150-SMA exit, for top stocks (headline = most consistent: gfsm_any + sma150_close + pct8)

- Rules tested: `rules/gfs_playbook.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 1ddce51 plus 18 uncommitted changed files (listed in settings.yaml))
- Files: `summary.csv`, `by_year.csv`, `trades.csv`

GFS entries x exits on every stored stock, one position per stock, costs, R from the first stop. In-sample 2017-2021, out-of-sample 2022-2026. Survivorship caveat: today's Nifty 500 list.

| entry | exit | stop | trades | win_rate | avg_R | median_R | total_R | R_without_top_20 | profit_factor | stocks_positive | avg_days | years_positive | worst_year_R | avg_R_2017_21 | avg_R_2022_26 | trades_2022_26 | both_halves | enough |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gfsm_any | sma150_close | pct8 | 3878 | 0.306 | 0.964 | -0.39 | 3736.8 | 2500.4 | 2.99 | 0.88 | 89.0 | 0.75 | -105.1 | 0.992 | 0.908 | 1305 | True | True |
| gfs_4060 | sma150_close | pct8 | 2540 | 0.324 | 1.369 | -1.02 | 3476.4 | 2311.9 | 3.21 | 0.86 | 120.6 | 0.69 | -90.9 | 1.398 | 1.308 | 837 | True | True |
| gfs50_any | sma150_close | pct8 | 2286 | 0.326 | 1.448 | -1.02 | 3310.6 | 2155.8 | 3.35 | 0.84 | 122.6 | 0.69 | -67.9 | 1.504 | 1.337 | 766 | True | True |
| gfs60_any | sma150_close | pct8 | 2012 | 0.331 | 1.449 | -1.02 | 2914.5 | 1893.0 | 3.35 | 0.8 | 124.1 | 0.69 | -48.2 | 1.54 | 1.272 | 687 | True | True |
| gfs50 | sma150_close | pct8 | 1580 | 0.334 | 1.465 | -1.02 | 2314.2 | 1409.8 | 3.38 | 0.75 | 123.0 | 0.69 | -51.7 | 1.506 | 1.385 | 544 | True | True |
| gfs40 | sma150_close | pct8 | 325 | 0.378 | 1.243 | -0.89 | 404.0 | 52.9 | 3.15 | 0.49 | 118.1 | 0.69 | -5.7 | 1.125 | 1.501 | 102 | True | True |
| gfsm_40 | sma150_close | pct8 | 1671 | 0.328 | 0.928 | -0.4 | 1550.3 | 730.3 | 2.88 | 0.69 | 91.2 | 0.62 | -35.6 | 0.898 | 0.985 | 564 | True | True |

Total R by entry year:

| entry | exit | stop | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gfs40 | sma150_close | pct8 | -2.0 | 1.0 | 9.0 | 156.0 | 13.0 | 7.0 | 30.0 | -3.0 | -6.0 | 4.0 | 43.0 | 60.0 | 69.0 | 24.0 | -1.0 | -0.0 |
| gfs50 | sma150_close | pct8 | -9.0 | 133.0 | 279.0 | 456.0 | -52.0 | 86.0 | 252.0 | -37.0 | -34.0 | 383.0 | 103.0 | 46.0 | 698.0 | 16.0 | -9.0 | 4.0 |
| gfs50_any | sma150_close | pct8 | -8.0 | 137.0 | 627.0 | 496.0 | -68.0 | 203.0 | 349.0 | -39.0 | -52.0 | 514.0 | 126.0 | 32.0 | 967.0 | 22.0 | 8.0 | -5.0 |
| gfs60_any | sma150_close | pct8 | -2.0 | 125.0 | 455.0 | 502.0 | -48.0 | 176.0 | 359.0 | -36.0 | -47.0 | 432.0 | 124.0 | 47.0 | 813.0 | 36.0 | 13.0 | -35.0 |
| gfs_4060 | sma150_close | pct8 | -12.0 | 154.0 | 623.0 | 514.0 | -91.0 | 232.0 | 348.0 | -35.0 | -48.0 | 547.0 | 149.0 | 78.0 | 1003.0 | 14.0 | -4.0 | 4.0 |
| gfsm_40 | sma150_close | pct8 | -0.0 | 24.0 | 131.0 | 463.0 | -36.0 | 70.0 | 149.0 | -23.0 | -13.0 | 142.0 | 89.0 | 202.0 | 369.0 | -20.0 | 21.0 | -16.0 |
| gfsm_any | sma150_close | pct8 | -33.0 | 197.0 | 689.0 | 510.0 | -105.0 | 255.0 | 438.0 | -67.0 | -50.0 | 561.0 | 156.0 | 136.0 | 1003.0 | 18.0 | 27.0 | 2.0 |
