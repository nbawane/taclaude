"""Run saved GFS scans on Chartink (futures segment) with headless Chrome.

Chartink builds the screener in the browser, so a plain download gets nothing.
This opens a Chartink page in headless Chrome and posts the scan from inside it,
the same request the site's "Run Scan" button sends. No login is needed to run
a scan. Saving a scan on Chartink itself needs a login, so the scans live here.

Usage:
    python3 scripts/chartink_scan.py                 # run every scan
    python3 scripts/chartink_scan.py value_buy       # run one scan
    python3 scripts/chartink_scan.py gfs40_signal gfs50_signal gfs60_signal    # the GFS signals (the /gfs-scan skill)
    python3 scripts/chartink_scan.py gfs50_signal --segment fo                 # F&O stocks only (default: Nifty 500)
    python3 scripts/chartink_scan.py --list          # show the scans

Results go to docs/results/chartink/<scan>_<YYYY-MM-DD>.csv.
Needs Playwright (system python3 has it) and Google Chrome.
"""
import csv
import datetime as dt
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
PAGE = "https://chartink.com/screener/gfs-strategy-9"  # any screener page works
SEGMENTS = {"n500": "{57960}", "fo": "{33489}", "all": "{cash}"}   # Nifty 500 (497), F&O stocks (229), all NSE cash (3000)
SEGMENT = SEGMENTS["n500"]
OUT_DIR = Path(__file__).resolve().parents[1] / "docs" / "results" / "chartink"

# Base GFS (Jay Nagda on Chartink): monthly RSI(14) > 60, weekly RSI(14) > 60, daily RSI(14) > 30.
# Each scan keeps the monthly and weekly filters and changes the daily one.
BASE = ["monthly rsi( 14 ) > 60", "weekly rsi( 14 ) > 60"]
SCANS = {
    "gfs_base": {
        "about": "Original Chartink GFS: daily RSI(14) above 30",
        "daily": ["daily rsi( 14 ) > 30"],
    },
    "value_buy": {
        "about": "Pullback: daily RSI(14) between 38 and 44",
        "daily": ["daily rsi( 14 ) >= 38", "daily rsi( 14 ) <= 44"],
    },
    "advanced_buy": {
        "about": "GFS 60 zone: daily RSI(14) between 57 and 63 (our advanced GFS band)",
        "daily": ["daily rsi( 14 ) >= 57", "daily rsi( 14 ) <= 63"],
    },
    # Signal scans: the zone AND the turn candle. Chartink reads the weekly and monthly candles still forming (live),
    # as Malkan and our rules do. "First turn" = yesterday's RSI was not rising. The pullback must have come from
    # 60+ (63+ for GFS 60) within the last 25 days, and its RSI low (last 15 days) must sit in the band.
    "gfs40_signal": {
        "about": "GFS 40 signal (ours): pullback low 38-43, green candle, daily RSI turning up",
        "daily": ["max( 25 , daily rsi( 14 ) ) >= 60", "min( 15 , daily rsi( 14 ) ) >= 38", "min( 15 , daily rsi( 14 ) ) <= 43",
                  "daily close > daily open", "daily rsi( 14 ) > 1 day ago rsi( 14 )",
                  "1 day ago rsi( 14 ) <= 2 days ago rsi( 14 )"],
    },
    "gfs50_signal": {
        "about": "GFS 50 signal: pullback low 50-55, green candle, daily RSI turning up",
        "daily": ["max( 25 , daily rsi( 14 ) ) >= 60", "min( 15 , daily rsi( 14 ) ) >= 50", "min( 15 , daily rsi( 14 ) ) <= 55",
                  "daily close > daily open", "daily rsi( 14 ) > 1 day ago rsi( 14 )",
                  "1 day ago rsi( 14 ) <= 2 days ago rsi( 14 )"],
    },
    "gfs60_signal": {
        "about": "GFS 60 signal: dip from 63+ with low 57-63, green candle, daily RSI turning up",
        "daily": ["max( 25 , daily rsi( 14 ) ) >= 63", "min( 15 , daily rsi( 14 ) ) >= 57", "min( 15 , daily rsi( 14 ) ) <= 63",
                  "daily close > daily open", "daily rsi( 14 ) > 1 day ago rsi( 14 )",
                  "1 day ago rsi( 14 ) <= 2 days ago rsi( 14 )"],
    },
    "momentum_buy": {
        "about": "Strength: daily RSI(14) above 58",
        "daily": ["daily rsi( 14 ) > 58"],
    },
}

COLUMNS = (
    "Daily Close as 'close', Daily High as 'high', Daily Low as 'low', "
    "Daily rsi( 14 ) as 'd_rsi', Weekly rsi( 14 ) as 'w_rsi', Monthly rsi( 14 ) as 'm_rsi', "
    "Daily \"close - 1 candle ago close / 1 candle ago close * 100\" as 'pct_change', "
    "Daily Volume as 'volume'"
)
FIELDS = ["nsecode", "name", "close", "high", "low", "pct_change", "d_rsi", "w_rsi", "m_rsi", "volume"]

FETCH_JS = """async ([clause, cols]) => {
  const token = document.querySelector('meta[name="csrf-token"]')?.content;
  const r = await fetch('/screener/process', {
    method: 'POST',
    headers: {'content-type': 'application/json', 'x-requested-with': 'XMLHttpRequest',
              'x-csrf-token': token},
    body: JSON.stringify({scan_clause: clause, column_clause: cols}),
  });
  return {status: r.status, body: await r.text()};
}"""


def clause(name: str, segment: str = SEGMENT) -> str:
    return f"( {segment} ( {' and '.join(BASE + SCANS[name]['daily'])} ) )"


def run(names: list[str], segment: str = SEGMENT) -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, headless=True)
        page = browser.new_page()
        page.goto(PAGE, wait_until="networkidle", timeout=60000)
        for name in names:
            res = page.evaluate(FETCH_JS, [clause(name, segment), COLUMNS])
            if res["status"] != 200:
                print(f"{name}: Chartink answered HTTP {res['status']}: {res['body'][:200]}")
                continue
            rows = sorted(json.loads(res["body"]).get("data", []), key=lambda r: r["d_rsi"])
            out = OUT_DIR / f"{name}_{today}.csv"
            with out.open("w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
                w.writeheader()
                for r in rows:
                    w.writerow({k: round(v, 2) if isinstance(v, float) else v for k, v in r.items()})
            print(f"\n{name} ({SCANS[name]['about']}): {len(rows)} stocks -> {out.relative_to(OUT_DIR.parents[2])}")
            print(f"  {clause(name, segment)}")
            for r in rows:
                print(f"  {r['nsecode']:12} close {r['close']:>10}  buy above {r['high']:>9}  stop {r['low']:>9}  "
                      f"dRSI {r['d_rsi']:5.1f}  wRSI {r['w_rsi']:5.1f}  mRSI {r['m_rsi']:5.1f}")
        browser.close()


if __name__ == "__main__":
    args = sys.argv[1:]
    seg = SEGMENT
    if "--segment" in args:
        i = args.index("--segment")
        key = args[i + 1] if i + 1 < len(args) else ""
        if key not in SEGMENTS:
            sys.exit(f"--segment must be one of: {', '.join(SEGMENTS)}")
        seg = SEGMENTS[key]
        args = args[:i] + args[i + 2:]
    if "--list" in args:
        for n, s in SCANS.items():
            print(f"{n:14} {s['about']}\n{'':14} {clause(n)}")
        sys.exit()
    unknown = [a for a in args if a not in SCANS]
    if unknown:
        sys.exit(f"Unknown scan(s): {', '.join(unknown)}. Known: {', '.join(SCANS)}")
    run(args or list(SCANS), seg)
