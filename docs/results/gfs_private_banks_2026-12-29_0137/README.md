# gfs_private_banks run of 29 Dec 2026 01:37: GFS 40 on private banks: cancel-on-low (now) vs keep the order 5 days

- Rules tested: `rules/gfs_playbook.md` (copied at run time)
- Settings, command and code version: `settings.yaml` (commit 47fef0a plus 57 uncommitted changed files (listed in settings.yaml))
- Files: `banks.csv`

Private banks (13), Jan 2018 - Nov 2026, one stock at a time, costs.

| rules | setups | trades | wins | total_R | avg_R |
| --- | --- | --- | --- | --- | --- |
| keep 5d | 16 | 11 | 1 | -2.6499999999999995 | -0.24 |
| now | 16 | 7 | 1 | 1.6000000000000005 | 0.23 |

Per bank: banks.csv
