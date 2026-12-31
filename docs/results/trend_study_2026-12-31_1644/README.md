# trend_study run of 31 Dec 2026 16:44: our cup mix (cup_hilip) on NSE top 1000, to compare with the authors (headline = most consistent: cup_hilip + sma150_close + candle)

- Rules tested: `rules/gfs_playbook.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 960ceb8 plus 4 uncommitted changed files (listed in settings.yaml))
- Files: `summary.csv`, `by_year.csv`, `trades.csv`

GFS entries x exits on every stored stock, one position per stock, costs, R from the first stop. In-sample 2017-2021, out-of-sample 2022-2026. Survivorship caveat: today's Nifty 500 list.

| entry | exit | stop | trades | win_rate | avg_R | median_R | total_R | R_without_top_20 | profit_factor | stocks_positive | avg_days | years_positive | worst_year_R | avg_R_2017_21 | avg_R_2022_26 | trades_2022_26 | both_halves | enough |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cup_hilip | sma150_close | candle | 3517 | 0.225 | 1.03 | -1.02 | 3621.1 | 2436.9 | 2.32 | 0.36 | 78.5 | 0.47 | -112.3 | 0.756 | 1.401 | 1493 | True | True |

Total R by entry year:

| entry | exit | stop | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cup_hilip | sma150_close | candle | -20.0 | -49.0 | -31.0 | 200.0 | 596.0 | -89.0 | -13.0 | 75.0 | -112.0 | -109.0 | 830.0 | 252.0 | 201.0 | 2007.0 | -109.0 | -18.0 | 11.0 |
