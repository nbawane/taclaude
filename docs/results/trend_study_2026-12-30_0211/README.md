# trend_study run of 30 Dec 2026 02:11: Pharma + Auto + IT stocks: Malkan literal (1:3, book at swing high, candle stop) (headline = most consistent: gfs60_lit + malkan + candle)

- Rules tested: `rules/gfs_playbook.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 1ddce51 plus 30 uncommitted changed files (listed in settings.yaml))
- Files: `summary.csv`, `by_year.csv`, `trades.csv`

GFS entries x exits on every stored stock, one position per stock, costs, R from the first stop. In-sample 2017-2021, out-of-sample 2022-2026. Survivorship caveat: today's Nifty 500 list.

| entry | exit | stop | trades | win_rate | avg_R | median_R | total_R | R_without_top_20 | profit_factor | stocks_positive | avg_days | years_positive | worst_year_R | avg_R_2017_21 | avg_R_2022_26 | trades_2022_26 | both_halves | enough |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gfs60_lit | malkan | candle | 113 | 0.372 | 0.089 | -0.41 | 10.0 | -43.2 | 1.19 | 0.39 | 8.4 | 0.53 | -5.2 | 0.063 | 0.115 | 55 | True | True |
| gfs40_lit | malkan | candle | 76 | 0.316 | 0.144 | -1.06 | 11.0 | -53.7 | 1.19 | 0.31 | 7.1 | 0.57 | -4.2 | 0.245 | -0.049 | 26 | False | True |

Total R by entry year:

| entry | exit | stop | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gfs40_lit | malkan | candle | - | 1.0 | 3.0 | 10.0 | -2.0 | -2.0 | 0.0 | 3.0 | 2.0 | -4.0 | 2.0 | -3.0 | 5.0 | -4.0 | -1.0 |
| gfs60_lit | malkan | candle | 1.0 | 4.0 | -1.0 | 3.0 | -4.0 | 0.0 | 3.0 | -1.0 | 3.0 | -3.0 | -1.0 | 15.0 | -4.0 | -5.0 | 2.0 |
