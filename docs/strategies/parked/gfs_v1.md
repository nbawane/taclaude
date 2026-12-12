# GFS strategy: where to find things

> **PARKED on 2026-12-12.** Replaced by the video rules in `docs/strategies/gfs_spec.md`. Kept for reference; the tester no longer uses it. The scripts `scripts/gfs.py`, `scripts/gfs_all.py` and the GFS Pine template still follow it.

- **Rules (the truth):** `gfs_spec_v1.md`
- **Implementation choices where the spec is open:** `gfs_interpretation_v1.md`
- **Parameters:** `config/strategies.yaml` under `gfs`
- **Code:** `src/niftyta/backtest/gfs.py` (signals and simulator), `src/niftyta/pipeline/gfs_run.py` (runner)
- **Run:** `.venv/bin/python scripts/gfs.py RELIANCE`
