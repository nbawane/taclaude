# trend_study run of 30 Dec 2026 02:06: POLYCAB + ICICIBANK: Malkan literal (1:3, book at swing high, candle stop) (headline = most consistent: gfs60_lit + malkan + candle)

- Rules tested: `rules/gfs_playbook.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 1ddce51 plus 28 uncommitted changed files (listed in settings.yaml))
- Files: `summary.csv`, `by_year.csv`, `trades.csv`

GFS entries x exits on every stored stock, one position per stock, costs, R from the first stop. In-sample 2017-2021, out-of-sample 2022-2026. Survivorship caveat: today's Nifty 500 list.

| entry | exit | stop | trades | win_rate | avg_R | median_R | total_R | R_without_top_20 | profit_factor | stocks_positive | avg_days | years_positive | worst_year_R | avg_R_2017_21 | avg_R_2022_26 | trades_2022_26 | both_halves | enough |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gfs60_lit | malkan | candle | 6 | 0.333 | 0.028 | -0.57 | 0.2 | - | 1.06 | 0.5 | 9.5 | 0.5 | -1.4 | 1.147 | -0.196 | 5 | False | False |
| gfs40_lit | malkan | candle | 2 | 0.0 | -1.074 | -1.07 | -2.1 | - | 0.0 | 0.0 | 2.0 | 0.0 | -1.1 | -1.082 | -1.067 | 1 | False | False |

Total R by entry year:

| entry | exit | stop | 2014 | 2019 | 2022 | 2024 | 2025 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gfs40_lit | malkan | candle | -1.0 | - | - | -1.0 | - |
| gfs60_lit | malkan | candle | - | 1.0 | -1.0 | 1.0 | -1.0 |
