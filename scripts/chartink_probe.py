"""Probe: Chartink adjusted close N candles ago for all cash stocks. Usage: chartink_probe.py N [N ...]"""
import json, sys
from playwright.sync_api import sync_playwright
sys.path.insert(0, "scripts")
from chartink_scan import CHROME, PAGE, FETCH_JS
ns = [int(a) for a in sys.argv[1:]]
cols = ", ".join(f"Daily \"{n} candles ago close\" as 'c{n}'" for n in ns) + ", Daily Close as 'close'"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, headless=True)
    pg = b.new_page(); pg.goto(PAGE, wait_until="networkidle", timeout=60000)
    res = pg.evaluate(FETCH_JS, ["( {cash} ( latest close > 0 ) )", cols])
    print(res["status"], res["body"][:150])
    if res["status"] == 200:
        d = json.loads(res["body"]).get("data", [])
        print(len(d)); print([r for r in d if r["nsecode"] in ("JSWSTEEL", "RELIANCE")])
    b.close()
