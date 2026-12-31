# market_regime run of 31 Dec 2026 16:31: market regime filter on VCP and GFS trades (headline = GFS 60 with breadth above 50%)

- Rules tested: `rules/vcp.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 115b302 plus 26 uncommitted changed files (listed in settings.yaml))
- Files: `summary.csv`, `regime_by_year.csv`

Market-regime filters on the VCP and GFS trades (regime known the day before entry; survivor bias).

| trades | regime | ON n | ON win% | ON avgR | ON totR | ON avgR w/o top10% | OFF n | OFF win% | OFF avgR | OFF totR | OFF avgR w/o top10% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VCP (150-SMA exit) | R1_above200 | 729 | 29 | 2.04 | 1485 | -0.18 | 112 | 31 | 2.79 | 312 | -0.39 |
| VCP (150-SMA exit) | R2_breadth50 | 612 | 30 | 2.14 | 1308 | -0.11 | 229 | 28 | 2.14 | 490 | -0.47 |
| VCP (150-SMA exit) | R3_stage2 | 679 | 30 | 2.08 | 1411 | -0.15 | 162 | 28 | 2.38 | 386 | -0.48 |
| VCP (150-SMA exit) | F1_breadth_rising | 458 | 32 | 3.21 | 1472 | 0.14 | 383 | 26 | 0.85 | 326 | -0.51 |
| VCP (150-SMA exit) | F2_idx_wrsi60 | 517 | 33 | 2.35 | 1217 | 0.08 | 324 | 24 | 1.79 | 580 | -0.6 |
| VCP (150-SMA exit) | F3_wrsi50 | 731 | 29 | 2.04 | 1491 | -0.21 | 110 | 32 | 2.78 | 306 | -0.26 |
| VCP (150-SMA exit) | F4_breadth50_or_rising5 | 664 | 31 | 2.56 | 1698 | -0.05 | 177 | 24 | 0.56 | 99 | -0.66 |
| gfs50 (8% stop, 150-SMA exit) | R1_above200 | 1400 | 33 | 1.5 | 2097 | -0.12 | 180 | 33 | 1.21 | 217 | -0.39 |
| gfs50 (8% stop, 150-SMA exit) | R2_breadth50 | 1229 | 35 | 1.6 | 1965 | -0.07 | 351 | 29 | 0.99 | 349 | -0.44 |
| gfs50 (8% stop, 150-SMA exit) | R3_stage2 | 1297 | 33 | 1.51 | 1958 | -0.11 | 283 | 33 | 1.26 | 356 | -0.36 |
| gfs50 (8% stop, 150-SMA exit) | F1_breadth_rising | 702 | 36 | 2.05 | 1440 | 0.07 | 878 | 31 | 1.0 | 874 | -0.32 |
| gfs50 (8% stop, 150-SMA exit) | F2_idx_wrsi60 | 1101 | 36 | 1.63 | 1796 | 0.02 | 479 | 27 | 1.08 | 518 | -0.5 |
| gfs50 (8% stop, 150-SMA exit) | F3_wrsi50 | 1403 | 33 | 1.52 | 2127 | -0.15 | 177 | 36 | 1.06 | 187 | -0.27 |
| gfs50 (8% stop, 150-SMA exit) | F4_breadth50_or_rising5 | 1302 | 34 | 1.61 | 2101 | -0.11 | 278 | 30 | 0.77 | 214 | -0.39 |
| gfs60_any (8% stop, 150-SMA exit) | R1_above200 | 1759 | 33 | 1.45 | 2558 | -0.16 | 253 | 31 | 1.41 | 357 | -0.28 |
| gfs60_any (8% stop, 150-SMA exit) | R2_breadth50 | 1523 | 35 | 1.64 | 2497 | -0.06 | 489 | 27 | 0.85 | 417 | -0.46 |
| gfs60_any (8% stop, 150-SMA exit) | R3_stage2 | 1591 | 34 | 1.5 | 2382 | -0.15 | 421 | 30 | 1.26 | 532 | -0.3 |
| gfs60_any (8% stop, 150-SMA exit) | F1_breadth_rising | 1209 | 33 | 1.61 | 1947 | -0.12 | 803 | 33 | 1.2 | 967 | -0.27 |
| gfs60_any (8% stop, 150-SMA exit) | F2_idx_wrsi60 | 1341 | 36 | 1.79 | 2395 | 0.01 | 671 | 28 | 0.77 | 520 | -0.46 |
| gfs60_any (8% stop, 150-SMA exit) | F3_wrsi50 | 1798 | 33 | 1.45 | 2606 | -0.15 | 214 | 31 | 1.44 | 308 | -0.38 |
| gfs60_any (8% stop, 150-SMA exit) | F4_breadth50_or_rising5 | 1684 | 34 | 1.61 | 2712 | -0.1 | 328 | 27 | 0.62 | 202 | -0.5 |
| gfs40 (8% stop, 150-SMA exit) | R1_above200 | 301 | 39 | 1.34 | 402 | -0.05 | 24 | 29 | 0.07 | 2 | -0.63 |
| gfs40 (8% stop, 150-SMA exit) | R2_breadth50 | 276 | 40 | 1.51 | 417 | 0.07 | 49 | 27 | -0.26 | -13 | -0.72 |
| gfs40 (8% stop, 150-SMA exit) | R3_stage2 | 296 | 39 | 1.37 | 406 | -0.02 | 29 | 28 | -0.08 | -2 | -0.66 |
| gfs40 (8% stop, 150-SMA exit) | F1_breadth_rising | 96 | 38 | 1.44 | 138 | -0.17 | 229 | 38 | 1.16 | 266 | -0.05 |
| gfs40 (8% stop, 150-SMA exit) | F2_idx_wrsi60 | 251 | 41 | 1.36 | 340 | 0.09 | 74 | 26 | 0.86 | 64 | -0.66 |
| gfs40 (8% stop, 150-SMA exit) | F3_wrsi50 | 294 | 39 | 1.38 | 404 | -0.02 | 31 | 29 | -0.01 | 0 | -0.65 |
| gfs40 (8% stop, 150-SMA exit) | F4_breadth50_or_rising5 | 277 | 40 | 1.5 | 416 | 0.06 | 48 | 27 | -0.25 | -12 | -0.71 |
