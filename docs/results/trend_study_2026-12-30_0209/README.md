# trend_study run of 30 Dec 2026 02:09: Pharma + Auto + IT stocks: ours (GFS 50 / 50 wide / 60 / 40), 8% stop, 150-SMA exit (headline = most consistent: gfs60_any + sma150_close + pct8)

- Rules tested: `rules/gfs_playbook.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 1ddce51 plus 29 uncommitted changed files (listed in settings.yaml))
- Files: `summary.csv`, `by_year.csv`, `trades.csv`

GFS entries x exits on every stored stock, one position per stock, costs, R from the first stop. In-sample 2017-2021, out-of-sample 2022-2026. Survivorship caveat: today's Nifty 500 list.

| entry | exit | stop | trades | win_rate | avg_R | median_R | total_R | R_without_top_20 | profit_factor | stocks_positive | avg_days | years_positive | worst_year_R | avg_R_2017_21 | avg_R_2022_26 | trades_2022_26 | both_halves | enough |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gfs60_any | sma150_close | pct8 | 816 | 0.371 | 1.956 | -0.88 | 1595.8 | 884.8 | 4.41 | 0.86 | 135.0 | 0.88 | -15.9 | 2.224 | 1.56 | 330 | True | True |
| gfs50_any | sma150_close | pct8 | 926 | 0.37 | 2.045 | -0.79 | 1893.8 | 1076.6 | 4.57 | 0.85 | 134.2 | 0.75 | -24.4 | 2.3 | 1.643 | 359 | True | True |
| gfs50 | sma150_close | pct8 | 657 | 0.358 | 1.886 | -0.8 | 1239.1 | 629.4 | 4.21 | 0.77 | 131.8 | 0.69 | -24.0 | 2.198 | 1.394 | 255 | True | True |
| gfs40 | sma150_close | pct8 | 142 | 0.423 | 1.376 | -0.55 | 195.4 | -10.1 | 3.56 | 0.57 | 121.8 | 0.5 | -5.1 | 1.563 | 1.062 | 53 | True | True |

Total R by entry year:

| entry | exit | stop | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gfs40 | sma150_close | pct8 | -1.0 | -3.0 | 7.0 | 97.0 | -2.0 | 10.0 | 4.0 | -3.0 | -0.0 | 4.0 | 27.0 | -2.0 | 53.0 | -3.0 | -5.0 | 14.0 |
| gfs50 | sma150_close | pct8 | -13.0 | 80.0 | 116.0 | 311.0 | -22.0 | 62.0 | 62.0 | -24.0 | -1.0 | 222.0 | 92.0 | 34.0 | 240.0 | -2.0 | 14.0 | 69.0 |
| gfs50_any | sma150_close | pct8 | -6.0 | 96.0 | 400.0 | 282.0 | -21.0 | 75.0 | 58.0 | -24.0 | -5.0 | 346.0 | 103.0 | 64.0 | 352.0 | 33.0 | 60.0 | 81.0 |
| gfs60_any | sma150_close | pct8 | 0.0 | 75.0 | 215.0 | 336.0 | -16.0 | 69.0 | 61.0 | -11.0 | 4.0 | 261.0 | 88.0 | 51.0 | 340.0 | 20.0 | 54.0 | 50.0 |
