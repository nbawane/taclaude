# trend_study run of 30 Dec 2026 02:05: POLYCAB + ICICIBANK: ours (GFS 50 best, vs 50 wide, 60, 40), 8% stop, 150-SMA exit (headline = most consistent: gfs50 + sma150_close + pct8)

- Rules tested: `rules/gfs_playbook.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 1ddce51 plus 27 uncommitted changed files (listed in settings.yaml))
- Files: `summary.csv`, `by_year.csv`, `trades.csv`

GFS entries x exits on every stored stock, one position per stock, costs, R from the first stop. In-sample 2017-2021, out-of-sample 2022-2026. Survivorship caveat: today's Nifty 500 list.

| entry | exit | stop | trades | win_rate | avg_R | median_R | total_R | R_without_top_20 | profit_factor | stocks_positive | avg_days | years_positive | worst_year_R | avg_R_2017_21 | avg_R_2022_26 | trades_2022_26 | both_halves | enough |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gfs50 | sma150_close | pct8 | 19 | 0.368 | 1.116 | -0.72 | 21.2 | - | 3.1 | 1.0 | 144.5 | 0.5 | -2.0 | 1.65 | 0.522 | 9 | True | False |
| gfs50_any | sma150_close | pct8 | 25 | 0.28 | 0.73 | -0.98 | 18.2 | -5.1 | 2.15 | 1.0 | 126.4 | 0.45 | -2.6 | 1.412 | 0.099 | 13 | True | False |
| gfs60_any | sma150_close | pct8 | 21 | 0.286 | 0.986 | -0.27 | 20.7 | -1.0 | 3.25 | 1.0 | 153.3 | 0.42 | -1.7 | 1.637 | 0.394 | 11 | True | False |
| gfs40 | sma150_close | pct8 | 4 | 0.25 | -0.677 | -1.02 | -2.7 | - | 0.12 | 0.0 | 57.5 | 0.0 | -1.0 | -0.562 | -1.024 | 1 | False | False |

Total R by entry year:

| entry | exit | stop | 2012 | 2013 | 2014 | 2015 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gfs40 | sma150_close | pct8 | - | - | - | -1.0 | - | - | - | - | -1.0 | -1.0 | - | - | - | - |
| gfs50 | sma150_close | pct8 | - | -2.0 | 1.0 | - | -1.0 | 1.0 | - | 18.0 | - | 5.0 | -0.0 | 1.0 | -0.0 | -1.0 |
| gfs50_any | sma150_close | pct8 | -1.0 | -1.0 | 3.0 | - | -2.0 | 1.0 | - | 17.0 | - | 4.0 | -0.0 | 0.0 | -0.0 | -3.0 |
| gfs60_any | sma150_close | pct8 | -1.0 | - | -1.0 | - | -1.0 | 2.0 | -1.0 | 4.0 | 14.0 | -0.0 | 5.0 | 3.0 | -1.0 | -2.0 |
