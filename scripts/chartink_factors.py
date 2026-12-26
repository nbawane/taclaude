"""Infer split/bonus factors for unexplained price jumps from Chartink's split-adjusted history.

For each jump in data/reference/corporate_actions_unexplained.csv, read Chartink's adjusted close on the
session before the jump and divide by our raw close that day: that is the price factor for bars before ex-date.
Writes data/reference/chartink_factors.csv. Does NOT change corporate_actions.csv.
Responses are cached in data/raw/chartink_cache/, so re-runs make no requests.
Usage: python3 scripts/chartink_factors.py [OFFSET, default 0; 16 matched Chartink's latest candle]   (system python3: needs Playwright + Chrome; reads DuckDB via .venv)
"""
import csv, hashlib, json, subprocess, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from chartink_scan import CHROME, PAGE, FETCH_JS

jobs = json.loads(subprocess.check_output([str(ROOT / ".venv/bin/python"), "-c", """
import duckdb, pandas as pd, json
c = duckdb.connect('data/niftyta.duckdb', read_only=True)
u = pd.read_csv('data/reference/corporate_actions_unexplained.csv', parse_dates=['date'])
cal = [d.strftime('%Y-%m-%d') for d in pd.to_datetime(c.execute("select date from trading_days where status='traded' order by 1").df().date)]
px = c.execute("select symbol,date,close from prices_daily").df(); px['date'] = px.date.astype(str).str[:10]
raw = {(s, d): v for s, d, v in px.itertuples(index=False)}
out = []
for s, d in zip(u.symbol, u.date.dt.strftime('%Y-%m-%d')):
    i = cal.index(d) if d in cal else None
    if i is None: continue
    prev = max((x for (ss, x) in raw if False), default=None) if False else cal[i-1]
    out.append(dict(symbol=s, date=d, prev=prev, raw_prev=raw.get((s, prev)), raw_ex=raw.get((s, d)),
                    prev_i=i-1, ex_i=i))
print(json.dumps(dict(cal=cal, jobs=out)))
"""], cwd=ROOT))
cal, jobs = jobs["cal"], jobs["jobs"]
LAST_OFFSET = int(sys.argv[1]) if len(sys.argv) > 1 else 0   # candles between our last bar and Chartink's latest
n_after = len(cal) - 1
offs = sorted({LAST_OFFSET + n_after - j["prev_i"] for j in jobs} | {LAST_OFFSET + n_after - j["ex_i"] for j in jobs})
rows = {}
CACHE = ROOT / "data" / "raw" / "chartink_cache"   # one file per column batch; delete to force a refresh
CACHE.mkdir(parents=True, exist_ok=True)
PAUSE = 5   # seconds between live requests, to stay polite to Chartink


def cached(chunk):
    f = CACHE / (hashlib.md5(",".join(map(str, chunk)).encode()).hexdigest() + ".json")
    return f if f.exists() else None


def cache_path(chunk):
    return CACHE / (hashlib.md5(",".join(map(str, chunk)).encode()).hexdigest() + ".json")


def absorb(data):
    for r in data:
        rows.setdefault(r["nsecode"], {}).update({k2: v for k2, v in r.items() if k2.startswith("c")})


chunks = [offs[k:k + 40] for k in range(0, len(offs), 40)]
todo = [c for c in chunks if not cached(c)]
for c in chunks:
    if cached(c):
        absorb(json.loads(cached(c).read_text()))
print(f"{len(chunks) - len(todo)} batches from cache, {len(todo)} to fetch")
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, headless=True)
    pg = b.new_page(); pg.goto(PAGE, wait_until="networkidle", timeout=60000)
    for chunk in todo:
        cols = ", ".join(f"Daily \"{n} candles ago close\" as 'c{n}'" for n in chunk)
        res = pg.evaluate(FETCH_JS, ["( {cash} ( latest close > 0 ) )", cols])
        if res["status"] != 200:
            sys.exit(f"Chartink HTTP {res['status']}: {res['body'][:200]}")
        data = json.loads(res["body"])["data"]
        cache_path(chunk).write_text(json.dumps(data))
        absorb(data)
        time.sleep(PAUSE)
    b.close()
out = ROOT / "data/reference/chartink_factors.csv"
with out.open("w", newline="") as f:
    w = csv.writer(f); w.writerow(["symbol", "ex_date", "raw_prev", "ck_prev", "factor", "raw_ex", "ck_ex", "ratio_check"])
    for j in jobs:
        r = rows.get(j["symbol"])
        if not r or not j["raw_prev"]: w.writerow([j["symbol"], j["date"], j["raw_prev"], "", "", "", "", "no_chartink"]); continue
        kp, ke = LAST_OFFSET + n_after - j["prev_i"], LAST_OFFSET + n_after - j["ex_i"]
        cp, ce = r.get(f"c{kp}"), r.get(f"c{ke}")
        if not cp or not ce: w.writerow([j["symbol"], j["date"], j["raw_prev"], cp, "", j["raw_ex"], ce, "no_history"]); continue
        w.writerow([j["symbol"], j["date"], j["raw_prev"], cp, round(cp / j["raw_prev"], 6), j["raw_ex"], ce,
                    round((ce / j["raw_ex"]) / (cp / j["raw_prev"]), 4)])
print("written", out)
