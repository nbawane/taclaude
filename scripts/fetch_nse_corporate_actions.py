"""Download every equity corporate action from NSE's website API, month by month, and write it in the
same layout as NSE's own CSV export so scripts/import_corporate_actions.py can read it.

Usage: .venv/bin/python scripts/fetch_nse_corporate_actions.py [--from 2016-11-01] [--to 2026-12-31]
Output: data/reference/nse_corporate_actions/CF-CA-equities-ALL.csv  (raw JSON per month in data/raw/nse_ca_json/)
Public data; a browser-like session (cookies from the NSE site) is required by the API.
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "nse_ca_json"
OUT = ROOT / "data" / "reference" / "nse_corporate_actions" / "CF-CA-equities-ALL.csv"
PAGE = "https://www.nseindia.com/companies-listing/corporate-filings-actions"
API = "https://www.nseindia.com/api/corporates-corporateActions"
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/124 Safari/537.36",
           "Accept": "application/json,text/plain,*/*", "Accept-Language": "en-US,en;q=0.9", "Referer": PAGE}


def new_session() -> requests.Session:
    s = requests.Session()
    s.headers.update(HEADERS)
    s.get(PAGE, timeout=30)
    return s


def fetch_month(s: requests.Session, start: pd.Timestamp, end: pd.Timestamp) -> list[dict]:
    path = RAW / f"{start:%Y-%m}.json"
    current = end >= pd.Timestamp.today().normalize()
    if path.exists() and not current:
        return json.loads(path.read_text())
    for attempt in range(4):
        r = s.get(API, params={"index": "equities", "from_date": f"{start:%d-%m-%Y}",
                               "to_date": f"{end:%d-%m-%Y}"}, timeout=60)
        if r.ok and "json" in r.headers.get("content-type", ""):
            data = r.json()
            RAW.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(data))
            return data
        time.sleep(3 * (attempt + 1))
        s = new_session()
    raise RuntimeError(f"NSE refused {start:%Y-%m} (status {r.status_code})")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from", dest="start", default="2016-11-01")
    ap.add_argument("--to", dest="end", default=str(pd.Timestamp.today().date() + pd.Timedelta(days=60)))
    args = ap.parse_args()
    s = new_session()
    rows: list[dict] = []
    for ms in pd.date_range(args.start, args.end, freq="MS"):
        me = ms + pd.offsets.MonthEnd(0)
        data = fetch_month(s, ms, me)
        rows += data
        print(f"{ms:%Y-%m}: {len(data)}", flush=True)
        time.sleep(0.7)
    df = pd.DataFrame(rows)
    out = pd.DataFrame({"SYMBOL": df["symbol"], "COMPANY NAME": df["comp"], "SERIES": df["series"],
                        "PURPOSE": df["subject"], "FACE VALUE": df["faceVal"], "EX-DATE": df["exDate"],
                        "RECORD DATE": df["recDate"], "BOOK CLOSURE START DATE": df["bcStartDate"],
                        "BOOK CLOSURE END DATE": df["bcEndDate"]})
    out = out[out["EX-DATE"].notna() & (out["EX-DATE"] != "-")].drop_duplicates()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False, quoting=1)
    print(f"{len(out)} events, {out['SYMBOL'].nunique()} symbols -> {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
