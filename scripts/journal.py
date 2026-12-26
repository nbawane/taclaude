"""Replay journal: every doubt, assumption or trade decision made while replaying, with a picture of the charts.

The picture is redrawn from the stored data (same instrument, strategy and replay day, with headless Chrome), so it
can always be reproduced. Entries go to docs/journal/journal.csv (one row each) and docs/journal/README.md (rewritten).

Usage:
  .venv/bin/python scripts/journal.py add --symbol "Nifty Bank" --strategy gfs --replay 2018-07-26 \\
      --kind trade --note "Weekly held 60, daily closed above 60 and broke the swing high: buy tomorrow" \\
      [--hover 2018-07-20] [--layout horizontal] [--answer "what we concluded"] [--logged 2026-12-13]
  .venv/bin/python scripts/journal.py index        # rewrite README.md from journal.csv
Kinds: doubt, assumption, trade, precaution.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from niftyta.backtest.portfolio import PortfolioConfig  # noqa: E402
from niftyta.data.store import DEFAULT_DB  # noqa: E402
from niftyta.pipeline import tester  # noqa: E402
from niftyta.reporting import mtf_chart  # noqa: E402
from niftyta.reporting.run_record import md_table  # noqa: E402
from niftyta.strategies import all_strategies  # noqa: E402

DIR = ROOT / "docs" / "journal"
IMAGES = DIR / "images"
LOG = DIR / "journal.csv"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
INDICES = ("Nifty 50", "Nifty Bank", "Nifty 500")
KINDS = ("doubt", "assumption", "trade", "precaution")


def bars(symbol: str) -> pd.DataFrame:
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as c:
        if symbol == "NSE:NIFTY1!":
            d = c.execute("SELECT date, open, high, low, close, close AS adj_close, volume FROM nse_futures_daily "
                          "WHERE symbol = ? ORDER BY date", [symbol]).df()
        elif symbol in INDICES:
            d = c.execute("SELECT date, open, high, low, close, close AS adj_close, volume FROM index_daily "
                          "WHERE index_name = ? ORDER BY date", [symbol]).df()
        else:
            d = c.execute("SELECT date, open, high, low, close, adj_close, volume FROM yfinance_prices_daily "
                          "WHERE symbol = ? ORDER BY date", [symbol]).df()
    if d.empty:
        raise SystemExit(f"no stored prices for {symbol}")
    return d.assign(date=pd.to_datetime(d["date"])).set_index("date").dropna(subset=["open", "high", "low", "close"])


def snapshot(symbol: str, key: str, replay: pd.Timestamp, hover: pd.Timestamp | None, layout: str,
             out: Path) -> None:
    s = all_strategies()[key]
    p = s.defaults()
    f = tester.prepare(s, bars(symbol), p)
    res, _ = tester.run({symbol: f}, PortfolioConfig(max_positions=1, max_position_pct=1.0, initial_cash=1e6),
                        f.index[0], f.index[-1], s, p)
    notes = s.annotate(f, p, res) if s.annotate else None
    panes = mtf_chart.chart_data(s, f, p, res.trades, None, True, notes)
    page = mtf_chart.html(panes, symbol, layout, focus={"date": replay, "replay": True, "on": True})
    if hover is not None:                       # point at a day, as the mouse did, after the charts are drawn
        t = int(hover.normalize().timestamp())
        page = page.replace("</body></html>", "<script>setTimeout(() => { const D = columns[columns.length - 1]; "
                            f"sync(D, D.charts[0].chart, {t}); }}, 600);</script></body></html>")
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "page.html"
        src.write_text(page)
        size = f"{2400 if layout == 'horizontal' else 1300},{mtf_chart.height(panes, layout) + 10}"
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", f"--user-data-dir={tmp}/profile",
                        f"--window-size={size}", "--virtual-time-budget=4000", f"--screenshot={out}",
                        src.as_uri()], check=True, capture_output=True)


def write_index() -> None:
    log = pd.read_csv(LOG, dtype=str, keep_default_na=False)
    rows = []
    for r in log.itertuples():
        r = r._replace(id=int(r.id))
        rows.append(f"### {r.id}. {r.kind.capitalize()}: {r.symbol}, replay day {r.replay_day}\n\n"
                    f"Logged {r.logged}, strategy `{r.strategy}`."
                    + (f" Pointing at {r.hover_day}." if isinstance(r.hover_day, str) and r.hover_day else "")
                    + f"\n\n**Note:** {r.note}\n\n"
                    + (f"**Discussion:** {r.answer}\n\n" if isinstance(r.answer, str) and r.answer else "")
                    + (f"**Outcome:** {r.outcome}\n\n" if isinstance(r.outcome, str) and r.outcome else "")
                    + f"![{r.symbol} {r.replay_day}](images/{r.image})\n")
    table = log[["id", "logged", "kind", "symbol", "strategy", "replay_day", "outcome"]]
    (DIR / "README.md").write_text(f"""# Replay journal

Every doubt, assumption and trade decision made while replaying the charts, with a picture of the charts at that
moment. Pictures are redrawn from the stored data by `scripts/journal.py`, so they show the same replay day.
Precautions that come out of these entries go to `docs/strategies/gfs_scenarios.md`.

{md_table(table, index=False)}

{chr(10).join(rows)}""")


def snap_file(image: str, slug: str, replay: pd.Timestamp) -> Path:
    """--image PATH, or 'latest': the newest Snap picture in ~/Downloads for this symbol and replay day (named like
    ICICIBANK_2020-12-18.png; the browser may add ' (1)'), else the newest for the symbol."""
    if image != "latest":
        return Path(image).expanduser()
    down = Path.home() / "Downloads"
    key = slug.replace("&", "_")
    found = sorted(down.glob(f"{key}_{replay:%Y-%m-%d}*.png"), key=lambda p: p.stat().st_mtime) or \
        sorted(down.glob(f"{key}_*.png"), key=lambda p: p.stat().st_mtime)
    if not found:
        raise SystemExit(f"no Snap picture for {slug} in {down}")
    return found[-1]


def add(a) -> None:
    IMAGES.mkdir(parents=True, exist_ok=True)
    log = pd.read_csv(LOG, dtype=str, keep_default_na=False) if LOG.exists() else pd.DataFrame()
    n = int(log["id"].astype(int).max()) + 1 if len(log) else 1
    replay = pd.Timestamp(a.replay)
    hover = pd.Timestamp(a.hover) if a.hover else None
    slug = a.symbol.replace("NSE:", "").replace("!", "").replace(" ", "_")
    image = f"{n:03d}_{slug}_{replay:%Y-%m-%d}_{a.kind}.png"
    if a.image:                                  # the user's own picture (the chart's Snap button) instead of a redraw
        src = snap_file(a.image, slug, replay)
        shutil.copy2(src, IMAGES / image)
        print(f"picture: {src}")
    else:
        snapshot(a.symbol, a.strategy, replay, hover, a.layout, IMAGES / image)
    row = {"id": n, "logged": a.logged or date.today().isoformat(), "kind": a.kind, "symbol": a.symbol,
           "strategy": a.strategy, "replay_day": replay.date().isoformat(),
           "hover_day": hover.date().isoformat() if hover is not None else "", "note": a.note,
           "answer": a.answer or "", "outcome": a.outcome or "", "image": image}
    pd.concat([log, pd.DataFrame([row])], ignore_index=True).to_csv(LOG, index=False)
    write_index()
    print(f"entry {n}: docs/journal/images/{image}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    x = sub.add_parser("add")
    x.add_argument("--symbol", required=True)
    x.add_argument("--strategy", default="gfs")
    x.add_argument("--replay", required=True, help="the replay day (YYYY-MM-DD)")
    x.add_argument("--hover", help="the day pointed at, if not the replay day")
    x.add_argument("--kind", choices=KINDS, required=True)
    x.add_argument("--note", required=True)
    x.add_argument("--answer", default="")
    x.add_argument("--outcome", default="")
    x.add_argument("--layout", default="horizontal", choices=list(mtf_chart.LAYOUTS))
    x.add_argument("--logged", default="")
    x.add_argument("--image", default="", help="use this picture instead of a redraw; 'latest' = newest Snap in ~/Downloads")
    sub.add_parser("index")
    a = ap.parse_args()
    add(a) if a.cmd == "add" else write_index()


if __name__ == "__main__":
    main()
