# gfs60_no_green run of 30 Dec 2026 01:51: GFS 60 turn candle: green vs close up vs any colour; no reward check and 1:3 (both versions)

- Rules tested: `rules/gfs_playbook.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 1ddce51 plus 24 uncommitted changed files (listed in settings.yaml))
- Files: `summary.csv`, `trades.csv`

GFS 60 turn candle: green vs close up vs any colour. Every stored stock, one position per stock, costs. Split 2017-21 / 2022-26.

| turn | reward | exit | trades | win_rate | avg_R | total_R | R_without_top_20 | profit_factor | stocks_positive | avg_R_2017_21 | avg_R_2022_26 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| any | no reward check | rsi_40 | 5121 | 0.225 | 0.957 | 4900.5 | 3155.5 | 2.16 | 0.6 | 0.939 | 0.982 |
| green | no reward check | rsi_40 | 4986 | 0.228 | 0.948 | 4728.2 | 3010.3 | 2.17 | 0.6 | 0.938 | 0.963 |
| up | no reward check | rsi_40 | 5119 | 0.225 | 0.965 | 4938.2 | 3193.3 | 2.17 | 0.6 | 0.952 | 0.983 |
| any | reward 1:3 | rsi_40 | 375 | 0.253 | 0.677 | 253.9 | -82.7 | 1.85 | 0.32 | 0.626 | 0.737 |
| green | reward 1:3 | rsi_40 | 397 | 0.259 | 0.95 | 377.0 | -53.8 | 2.2 | 0.31 | 0.63 | 1.327 |
| up | reward 1:3 | rsi_40 | 374 | 0.254 | 0.682 | 255.0 | -81.7 | 1.85 | 0.32 | 0.634 | 0.737 |
| any | no reward check | trail3_1R | 7039 | 0.391 | 0.124 | 875.4 | 545.6 | 1.22 | 0.53 | 0.093 | 0.168 |
| green | no reward check | trail3_1R | 6839 | 0.396 | 0.113 | 769.8 | 448.3 | 1.2 | 0.51 | 0.077 | 0.16 |
| up | no reward check | trail3_1R | 7038 | 0.391 | 0.127 | 893.2 | 563.4 | 1.22 | 0.53 | 0.097 | 0.169 |
| any | reward 1:3 | trail3_1R | 389 | 0.411 | 0.043 | 16.9 | -92.8 | 1.07 | 0.42 | 0.01 | 0.083 |
| green | reward 1:3 | trail3_1R | 412 | 0.405 | 0.014 | 5.9 | -95.1 | 1.02 | 0.42 | 0.031 | -0.006 |
| up | reward 1:3 | trail3_1R | 388 | 0.412 | 0.046 | 17.7 | -92.0 | 1.08 | 0.42 | 0.014 | 0.083 |
