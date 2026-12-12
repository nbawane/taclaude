# Saved backtest runs

Every run of a test script is saved here in its own folder with the rules it tested (`rules/`), its exact settings
and code version (`settings.yaml`) and its results. `runs.csv` has one row per run for comparison; this page is
rewritten after each run.

## How to compare without fooling yourself

- **Choose on `build` (2018 to 2022) and `confirm` (2023 to 2024).** A change should help in both.
- **Look at `final` (2025 onward) only to check the choice, not to make it.** If you pick the run with the best
  `final`, that period stops being a fair test.
- **Every row is a try.** The more variants tried, the more likely the best one is luck. Prefer changes with a
  reason, and settings whose neighbours give similar results.
- `avg_R` is the average trade in units of its planned risk; `avg_R_low`/`avg_R_high` are a rough 95% range. If it
  includes 0, the difference may be noise.

## All runs (3)

| run | strategy | label | time | stocks | trades | win_rate | avg_R | avg_R_low | avg_R_high | profit_factor | total_R | R_without_best_5 | build_trades | confirm_trades | final_trades | build_avg_R | confirm_avg_R | final_avg_R | pullbacks | gfs_reached_45 | gfs_held_40 | gfs_back_to_60 | gfs_up_after_20d | gfs_median_ret_20d | advanced_60_rsi_40_avg_R | advanced_60_rsi_55_avg_R | advanced_60_target_2R_avg_R | advanced_60_trail_3_avg_R | advanced_60_trail_5_avg_R | advanced_60_weekly_60_avg_R | value_40_rsi_40_avg_R | value_40_rsi_55_avg_R | value_40_target_2R_avg_R | value_40_trail_3_avg_R | value_40_trail_5_avg_R | value_40_weekly_60_avg_R |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gfs_video_2026-12-12_1817 | gfs_video | video rules, default settings | 2026-12-12T18:17 | 451.0 | 299.0 | 0.281 | 0.042 | -0.21 | 0.294 | 1.156 | 12.57 | -33.264 | 141.0 | 117.0 | 41.0 | -0.203 | 0.39 | -0.108 | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - |
| gfs_behaviour_2026-12-12_2305 | gfs_behaviour | first look: does GFS context make RSI 40 hold? | 2026-12-12T23:05 | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 37750.0 | 5056.0 | 0.269 | 0.98 | 0.56 | 0.014 | - | - | - | - | - | - | - | - | - | - | - | - |
| gfs_exits_2026-12-13_0231 | gfs_exits | advanced GFS = daily RSI dip held 57-63; exits compared | 2026-12-13T02:31 | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | - | 1.116 | 0.541 | 0.223 | 0.213 | 0.236 | 1.374 | 1.154 | 0.127 | 0.195 | 0.197 | 0.205 | 0.851 |
