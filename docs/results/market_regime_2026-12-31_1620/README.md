# market_regime run of 31 Dec 2026 16:20: market regime filter on VCP and GFS trades (headline = GFS 60 with breadth above 50%)

- Rules tested: `rules/vcp.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 115b302 plus 22 uncommitted changed files (listed in settings.yaml))
- Files: `summary.csv`, `regime_by_year.csv`

Market-regime filters on the VCP and GFS trades (regime known the day before entry; survivor bias).

| trades | regime | ON n | ON win% | ON avgR | ON totR | ON avgR w/o top10% | OFF n | OFF win% | OFF avgR | OFF totR | OFF avgR w/o top10% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VCP (150-SMA exit) | R1_above200 | 729 | 29 | 2.04 | 1485 | -0.18 | 112 | 31 | 2.79 | 312 | -0.39 |
| VCP (150-SMA exit) | R2_breadth50 | 612 | 30 | 2.14 | 1308 | -0.11 | 229 | 28 | 2.14 | 490 | -0.47 |
| VCP (150-SMA exit) | R3_stage2 | 679 | 30 | 2.08 | 1411 | -0.15 | 162 | 28 | 2.38 | 386 | -0.48 |
| gfs50 (8% stop, 150-SMA exit) | R1_above200 | 1400 | 33 | 1.5 | 2097 | -0.12 | 180 | 33 | 1.21 | 217 | -0.39 |
| gfs50 (8% stop, 150-SMA exit) | R2_breadth50 | 1229 | 35 | 1.6 | 1965 | -0.07 | 351 | 29 | 0.99 | 349 | -0.44 |
| gfs50 (8% stop, 150-SMA exit) | R3_stage2 | 1297 | 33 | 1.51 | 1958 | -0.11 | 283 | 33 | 1.26 | 356 | -0.36 |
| gfs60_any (8% stop, 150-SMA exit) | R1_above200 | 1759 | 33 | 1.45 | 2558 | -0.16 | 253 | 31 | 1.41 | 357 | -0.28 |
| gfs60_any (8% stop, 150-SMA exit) | R2_breadth50 | 1523 | 35 | 1.64 | 2497 | -0.06 | 489 | 27 | 0.85 | 417 | -0.46 |
| gfs60_any (8% stop, 150-SMA exit) | R3_stage2 | 1591 | 34 | 1.5 | 2382 | -0.15 | 421 | 30 | 1.26 | 532 | -0.3 |
| gfs40 (8% stop, 150-SMA exit) | R1_above200 | 301 | 39 | 1.34 | 402 | -0.05 | 24 | 29 | 0.07 | 2 | -0.63 |
| gfs40 (8% stop, 150-SMA exit) | R2_breadth50 | 276 | 40 | 1.51 | 417 | 0.07 | 49 | 27 | -0.26 | -13 | -0.72 |
| gfs40 (8% stop, 150-SMA exit) | R3_stage2 | 296 | 39 | 1.37 | 406 | -0.02 | 29 | 28 | -0.08 | -2 | -0.66 |
