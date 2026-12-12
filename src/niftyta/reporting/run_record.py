"""Save every backtest run with the rules it tested, so results can always be traced back to their rules.

Each run gets its own dated folder under docs/results/ (tracked by git) holding:
- the result files the script produced,
- rules/: a copy of each spec file as it was at run time,
- settings.yaml: the exact parameters, command and code version (git commit, and whether there were uncommitted
  changes),
- README.md: what was run, the headline numbers and where everything is.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "docs" / "results"
LOG = RESULTS / "runs.csv"           # one row per run: the comparison table
INDEX = RESULTS / "README.md"


def md_table(df: pd.DataFrame, index: bool = True) -> str:
    """A Markdown table without extra packages."""
    df = df.reset_index() if index else df
    cell = lambda v: "-" if v is None or (isinstance(v, float) and pd.isna(v)) else str(v)   # noqa: E731
    rows = [" | ".join(map(str, df.columns)), " | ".join("---" for _ in df.columns)]
    rows += [" | ".join(cell(v) for v in r) for r in df.itertuples(index=False)]
    return "\n".join("| " + r + " |" for r in rows)


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def code_version() -> dict:
    changed = [line[3:] for line in _git("status", "--porcelain").splitlines() if line.strip()]
    return {"commit": _git("rev-parse", "--short", "HEAD") or "unknown",
            "uncommitted_changes": changed}


def save_run(name: str, files: dict[str, Path], rules: list[Path], settings: dict, summary: str,
             headline: dict | None = None, label: str = "", when: datetime | None = None) -> Path:
    """name: short run name, e.g. 'gfs_video'. files: {file name in the folder: source path}.
    rules: spec files to copy. settings: parameters and data description. summary: Markdown for README.md.
    headline: the numbers that go into the comparison table (docs/results/runs.csv). label: what this run tried."""
    when = when or datetime.now()
    folder = RESULTS / f"{name}_{when:%Y-%m-%d_%H%M}"
    folder.mkdir(parents=True, exist_ok=False)
    for target, source in files.items():
        shutil.copy2(source, folder / target)
    (folder / "rules").mkdir()
    for spec in rules:
        shutil.copy2(spec, folder / "rules" / spec.name)
    version = code_version()
    record = {"run": name, "time": when.isoformat(timespec="seconds"),
              "command": " ".join([Path(sys.executable).name, *sys.argv]), "code": version, **settings}
    (folder / "settings.yaml").write_text(yaml.safe_dump(record, sort_keys=False, allow_unicode=True))
    dirty = (f" plus {len(version['uncommitted_changes'])} uncommitted changed files (listed in settings.yaml)"
             if version["uncommitted_changes"] else "")
    header = (f"# {name} run of {when:%d %b %Y %H:%M}" + (f": {label}" if label else "") + "\n\n"
              f"- Rules tested: {', '.join('`rules/' + s.name + '`' for s in rules)} (copied at run time)\n"
              f"- Settings, command and code version: `settings.yaml` (commit {version['commit']}{dirty})\n"
              f"- Files: {', '.join('`' + f + '`' for f in files)}\n\n")
    (folder / "README.md").write_text(header + summary)
    if headline is not None:
        log(folder, name, label, when, version, settings.get("parameters", {}), headline)
    return folder


def log(folder: Path, name: str, label: str, when: datetime, version: dict, params: dict, headline: dict) -> None:
    row = {"run": folder.name, "strategy": name, "label": label, "time": when.isoformat(timespec="minutes"),
           "commit": version["commit"] + ("+changes" if version["uncommitted_changes"] else ""),
           "parameters": "; ".join(f"{k}={v}" for k, v in params.items()), **headline}
    runs = pd.concat([pd.read_csv(LOG), pd.DataFrame([row])], ignore_index=True) if LOG.exists() \
        else pd.DataFrame([row])
    runs.to_csv(LOG, index=False)
    write_index(runs)


def write_index(runs: pd.DataFrame) -> None:
    shown = runs.drop(columns=["parameters", "commit"], errors="ignore").round(3)
    INDEX.write_text(f"""# Saved backtest runs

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

## All runs ({len(runs)})

{md_table(shown, index=False)}
""")
