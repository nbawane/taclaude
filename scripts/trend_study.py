"""GFS only: which GFS entry, initial stop and exit give the most CONSISTENT result? One position at a time per
stock, costs included, R measured from the first stop. Other methods are parked for another day (2026-12-29; a local
copy of the old all-methods version is in reports/later/, git-ignored).

Entries: every GFS variant in niftyta.backtest.gfs_video.VARIANTS (gfs40, gfs40_lit, gfs50, gfs50_any, gfs60,
  gfs60_any, gfs60_lit, gfs_4060, gfsm_40, gfsm_any; rules there and in docs/strategies/gfs_playbook.md section 7),
  cup / cup_hl = O'Neil cup-with-handle breakout (scripts/cup_scan.py): buy above the breakout candle, stop at its low
  (cup) or at the handle low (cup_hl; pass --stops candle);
  cup rule variants (stop at the breakout candle's low): cup_h22, cup_d3, cup_drift, cup_loose (CUP_RULES), cup_vol,
  cup_hilip, cup_nohandle, cup_m200 (see cup_signals);
  cup_bk, cup_bk_deep (cup up to 50% deep), cup_bk_h22 (handle <= 22 days) = Bulkowski: buy at the close above the right
  rim, stop at the handle low; _cl versions stop at the breakout candle low; exit "target" = his measure rule;
  cup_on (handle drifting down) / cup_on_nodrift = O'Neil: prior rise >= 30%, cup 12-33% deep, handle >= 5 days, dip
  <= 15%, upper half; breakout close above the handle high on volume >= 1.4x the 50-day average and within 5% of
  it; buy next day at the breakout close, stop 8% below; exits oneil20 / oneil25 = take profit at +20% / +25%, but
  if +20% comes within 3 weeks hold 8 weeks then sell;
  darvas / turtle_s1 / turtle_s2 / weinstein = other authors (niftyta.patterns.authors; their first stop is in the
  signal, pass --stops candle); exits darvas (box trail), turtle10 / turtle20 (10/20-day low), w30 (weekly close
  below the 30-week SMA);
  --universe nse = every NSE stock (prices_daily, incl. delisted), adjusted, cut at unexplained >40% jumps;
  --top-n 1000 = with nse: only signals in the top 1000 stocks by average daily value traded in the year before;
  --min-value = skip signals below this 50-day average value traded (nse default ₹1 crore);
  vcp / vcp_cl = Minervini VCP breakout with his trend template (niftyta.patterns.minervini), stop at the breakout
  candle's low (vcp) or the last contraction's low (vcp_cl); cup_tt = cup breakout only when the trend template holds;
  each also with "_mkt" = only when Nifty 500 weekly RSI (live) is above 60 on the signal day.
Exits (stop at the signal candle's low until the exit takes over):
  trail3_1R  3-candle-low trail once +1R is reached (trailN_1R: any N, e.g. trail5_1R)
  low20      trail under the lowest low of the last 20 candles (from the entry)
  rsi_55     sell next open after daily RSI closes below 55
  rsi_40     sell next open after daily RSI closes below 40
  weekly_60  sell next open after weekly RSI (live) closes below 60
  ema50      sell next open after a close below the 50-day EMA
  sma20_close  sell next open after a close below the 20-day SMA
  sma20_trail  stop trails at the 20-day SMA (raised only), hit intraday
  rsi_after70  once daily RSI has reached 70, sell next open after it closes below 60; before that, below 40
  be2R_rsi40   rsi_40, and the stop moves to the entry price once the trade is +2R
  chandelier3  stop = highest high since entry - 3 x ATR(22) (Chuck LeBeau), raised only
  low10        stop trails under the lowest low of the last 10 days (Turtle system 1 exit)
  sma150_close sell next open after a close below the 150-day SMA (Weinstein's 30-week average)
  rsi40_or_chand  whichever comes first: daily RSI < 40 or the chandelier stop
  rsi40_or_sma150 whichever comes first: daily RSI < 40 or a close below the 150-day SMA
  sma50_close  sell next open after a close below the 50-day SMA (O'Neil / Minervini)
  weekly_50    sell next open after weekly RSI (live) closes below 50
  malkan       Malkan: book at the swing high (target); once daily RSI >= 60, trail under the last 3 candle lows
Initial stop (--stops): candle = the signal candle's low; swing5 = lowest low of the 5 candles up to the signal;
  atr2 = entry - 2 x ATR(20) (Turtle); pctN = N% below the entry (pct5, pct8: O'Neil's 7-8%); atr3 = entry - 3 x ATR(20);
  swing10 = lowest low of the 10 candles up to the signal
Universe (--universe): bucket (default) = the clean 10-year stocks in data/reference/backtest_bucket.csv; all; liquid2017 = the 250 stocks with the highest traded value in 2017 (stocks
  that were already big then)
Ranking (combos with >= --min-trades, default 50): consistency first: positive in the build (2011-20) AND test (2021-26) periods, then the share of positive entry years, the share of
  positive stocks, profit factor. Also shown: R without the 20 best trades and the worst year.
Log: every saved run is also summarised in docs/research/strategy_lab.md by hand (round, idea, result).

Results are split by entry date: build 2011-2020 (tune here) and test 2021-2026 (run once, rules frozen), so a rule must hold up in
both. Caveat: the stock list is today's Nifty 500, which flatters trend-following (stocks that rose a lot got in).

Usage: .venv/bin/python scripts/trend_study.py [--entries gfs40,gfs60_mkt] [--exits rsi_40,sma20_close]
       [--stops candle,swing5] [--symbols LAURUSLABS,ICICIBANK] [--label "..."] [--no-save]
  Defaults: all entries, exits and stops below; all stocks; saved as a run.
trades.csv also has rs126 (the stock's 6-month return at the signal) for ranking in portfolio_sim.py.
Output: reports/trend_study/ and a saved run in docs/results/trend_study_<date>_<time>/ (runs.csv).
"""
from __future__ import annotations

import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.append(str(ROOT / "scripts"))      # after src: scripts/niftyta.py must not shadow the package

from niftyta.backtest.costs import buy_cost_rate, load_costs, sell_cost_rate  # noqa: E402
from niftyta.backtest.gfs_video import VARIANTS, setups, variant_signals  # noqa: E402
from niftyta.data.store import DEFAULT_DB  # noqa: E402
from niftyta.reporting.run_record import md_table, save_run  # noqa: E402
from niftyta.strategies.base import config  # noqa: E402

OUT = ROOT / "reports" / "trend_study"
ENTRIES = tuple(VARIANTS)
EXITS = ("malkan", "trail3_1R", "low20", "rsi_55", "rsi_40", "weekly_60", "ema50", "sma20_close", "sma20_trail",
         "rsi_after70", "be2R_rsi40", "chandelier3", "low10", "sma150_close", "rsi40_or_chand", "rsi40_or_sma150",
         "sma50_close", "weekly_50", "target", "oneil20", "oneil25", "darvas", "turtle10", "turtle20", "w30")
STOPS = ("candle", "swing5", "atr2", "pct5", "pct8", "atr3", "swing10")
from niftyta.backtest.periods import TEST_START as SPLIT  # noqa: E402  build 2011-20 / test 2021-26
VALID = 2


def signals(d: pd.DataFrame, cfg: dict, mkt: np.ndarray | None = None, rs: np.ndarray | None = None,
            m200: np.ndarray | None = None, want: set | None = None) -> dict:
    """GFS signals only (rules in niftyta.backtest.gfs_video.VARIANTS). Each signal = (candle index, buy-stop price,
    candle low, swing-high target or NaN)."""
    h, l = d["high"].to_numpy(float), d["low"].to_numpy(float)
    var, s = variant_signals(d, cfg)
    out = {name: [(t, h[t], l[t], tgt[t]) for t in np.flatnonzero(sig)] for name, (sig, tgt) in var.items()}
    if "volume" in d:                          # cup-with-handle breakouts (scripts/cup_scan.py rules)
        out.update(cup_signals(d, m200, want))
        if want is None or want & {"darvas", "turtle_s1", "turtle_s2", "weinstein"}:
            from niftyta.patterns import authors as au
            o_, c_ = d["open"].to_numpy(float), d["close"].to_numpy(float)
            out["darvas"], s_box = au.darvas(h, l)
            out["turtle_s1"], out["turtle_s2"] = au.turtle(h, l, c_, 20), au.turtle(h, l, c_, 55)
            out["weinstein"], s_w30 = au.weinstein(d)
            out["_extra"] = {"box_bottoms": s_box, "w30_below": s_w30}
        if want is None or any(e.startswith(("vcp", "cup_tt")) or e.endswith("_tt") for e in want):
            out.update(minervini_signals(d, out["cup"], rs, {k: out[k] for k in out if k.endswith(("_hi", "_hilip", "_hi_vol", "_hilip_vol"))}))
    if mkt is not None:                       # market filter: Nifty 500 weekly RSI (live) above 60 on the signal day
        for name in [k for k in out if k != "_extra"]:
            out[name + "_mkt"] = [x for x in out[name] if mkt[x[0]] > 60]
    return out, s


CUP_RULES = {    # research variants of the cup rules (docs/research/cup_variations.md, "Rule tests")
    "cup": {}, "cup_h22": {"handle_max": 22}, "cup_d3": {"handle_frac": 1 / 3}, "cup_drift": {"drift": True},
    "cup_loose": {"handle_max": 50, "pull_max": 0.20, "handle_frac": 0.6, "floor_frac": 0.4},
}


BULKOWSKI = {    # name: (max cup depth, max handle days). Bulkowski: no prior-rise rule, cup 7-65 weeks, handle >= 1 week with
    # no maximum in the upper half of the cup, rims near the same price, buy on a close above the right rim, stop at
    # the handle low, target = rim + 61% of the cup height. Depth is not given on his page: 35% as ours, or 50%.
    "cup_bk": (0.35, 10 ** 6), "cup_bk_deep": (0.50, 10 ** 6), "cup_bk_h22": (0.35, 22),
}


ONEIL = {"cup_on": True, "cup_on_nodrift": False}   # name: handle must drift down


def cup_signals(d: pd.DataFrame, m200: np.ndarray | None = None, want: set | None = None) -> dict:
    """O'Neil cup-with-handle breakouts: the first close above the pivot the day after a valid handle.
    cup = buy above the breakout candle, stop at its low; cup_hl = the same buy, stop at the handle low.
    Variants (all stop at the breakout candle's low): CUP_RULES (handle rules), cup_vol (breakout volume >= 1.5x the
    50-day average), cup_hilip (pivot = the higher of the two lips), cup_nohandle (first close above the left lip of a
    valid cup, no handle needed), cup_m200 (Nifty 500 above its 200-day SMA; index data from Nov 2016).
    Every CUP_RULES set X also gives X_hi (pivot = higher lip, handle optional; cup_hilip for the base rules), and any of
    these + _vol (breakout volume rule) or + _m200 (market filter); the _hi entries (and _hi_vol) + _tt = with the
    Minervini trend template (e.g. cup_hilip_tt, cup_d3_hi_tt)."""
    from niftyta.patterns import cup as cs
    o, h, l, c, v = (d[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))
    piv, top20 = cs.pivot_highs(h), pd.Series(h).shift(1).rolling(20).max().to_numpy()
    vol50 = pd.Series(v).rolling(50).mean().shift(1).to_numpy()
    out = {k: [] for k in ["cup_hl", "cup_nohandle", *BULKOWSKI, *(k + "_cl" for k in BULKOWSKI), *ONEIL]}
    rules = {k: kw for k, kw in CUP_RULES.items()
             if want is None or any(e == k or e.startswith(k + "_") for e in want) or (k == "cup" and want & {
                 "cup_hl", "cup_nohandle", "cup_hilip", "cup_tt", "vcp", "vcp_cl"})}
    for name in CUP_RULES:
        hi = "cup_hilip" if name == "cup" else name + "_hi"
        for k in (name, name + "_vol", name + "_m200", hi, hi + "_vol", hi + "_m200"):
            out[k] = []
    for t in np.flatnonzero(c > top20):
        for name, drift in ONEIL.items():                  # O'Neil (How to Make Money in Stocks, secondary sources)
            if want is not None and name not in want:
                continue
            po = cs.stage(h, l, c, v, piv, t - 1, 0.33, 0.30, handle_max=10 ** 6, handle_frac=1.0, pull_max=0.15,
                          floor_frac=0.5, drift=drift)
            if (po and po["stage"] == "handle" and c[t] > po["pivot"] >= c[t - 1] and v[t] >= 1.4 * vol50[t]
                    and c[t] <= po["pivot"] * 1.05):       # volume >= 40% above average; within 5% of the buy point
                out[name].append((t, c[t], c[t] * 0.92, np.nan))     # buy next day at the breakout close, 8% stop
        for name, (md, hmax) in BULKOWSKI.items():
            if want is not None and not any(e.startswith(name) for e in want):
                continue          # Bulkowski's own guidelines (cup_variations.md)
            pb = cs.stage(h, l, c, v, piv, t - 1, md, 0.0, handle_max=hmax, handle_frac=1.0, pull_max=1.0,
                          floor_frac=0.5)
            if pb and pb["stage"] == "handle" and c[t] > pb["pivot"] >= c[t - 1]:
                rim = pb["pivot"]
                tgt = rim + (rim - l[pb["cup_low"]]) * 0.61          # his measure rule
                out[name].append((t, c[t], pb["handle_low"], tgt))   # buy at the breakout close, stop handle low
                out[name + "_cl"].append((t, c[t], l[t], tgt))      # same, stop at the breakout candle's low
        for name, kw in rules.items():
            prev = cs.stage(h, l, c, v, piv, t - 1, 0.35, 0.30, **kw)
            if not prev:
                continue
            x = (t, h[t], l[t], np.nan)
            lip = h[prev["left_lip"]]
            keys = []
            if prev["stage"] == "handle" and c[t] > prev["pivot"]:
                keys.append(name)
                if name == "cup":
                    out["cup_hl"].append((t, h[t], prev["handle_low"], np.nan))
            if c[t] > max(lip, prev["pivot"]) >= c[t - 1]:        # pivot = the higher lip, handle optional
                keys.append("cup_hilip" if name == "cup" else name + "_hi")
            if name == "cup" and c[t] > lip >= c[t - 1]:
                out["cup_nohandle"].append(x)
            for k in keys:
                out[k].append(x)
                if v[t] >= 1.5 * vol50[t]:
                    out[k + "_vol"].append(x)
                if m200 is not None and m200[t]:
                    out[k + "_m200"].append(x)
    return out


def minervini_signals(d: pd.DataFrame, cups: list, rs: np.ndarray | None, more: dict | None = None) -> dict:
    """Minervini (niftyta.patterns.minervini): vcp = VCP breakout with the trend template, stop at the breakout candle's
    low; vcp_cl = same, stop at the last contraction's low; cup_tt = our cup breakout only when the trend template holds."""
    from niftyta.patterns import minervini as mv
    h, l, c = (d[k].to_numpy(float) for k in ("high", "low", "close"))
    tt = mv.trend_template(c, rs)
    found = mv.vcp_breakouts(h, l, c, tt)
    return {"vcp": [(x["t"], h[x["t"]], l[x["t"]], np.nan) for x in found],
            "vcp_cl": [(x["t"], h[x["t"]], x["contraction_low"], np.nan) for x in found],
            "cup_tt": [x for x in cups if tt[x[0]]], **{k + "_tt": [x for x in v if tt[x[0]]] for k, v in (more or {}).items()}}


def run(d: pd.DataFrame, sigs: list, exit_kind: str, rsi: np.ndarray, week: np.ndarray, ema: np.ndarray,
        cost: tuple, stop: str = "candle", sma: np.ndarray | None = None, atr: np.ndarray | None = None,
        sma150: np.ndarray | None = None, sma50: np.ndarray | None = None, extra: dict | None = None) -> list:
    buy_r, sell_r, slip = cost
    o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    n, trades, free_from = len(o), [], 0
    for t, entry, sl0, tgt in sigs:
        if stop == "swing5":
            sl0 = l[max(0, t - 4):t + 1].min()
        elif stop == "atr2" and not np.isnan(atr[t]):
            sl0 = entry - 2 * atr[t]
        elif stop.startswith("pct"):          # pct5, pct8: a fixed % below the buy-stop price
            sl0 = entry * (1 - int(stop[3:]) / 100)
        elif stop == "atr3" and not np.isnan(atr[t]):
            sl0 = entry - 3 * atr[t]
        elif stop == "swing10":
            sl0 = l[max(0, t - 9):t + 1].min()
        if t < free_from or entry <= sl0:
            continue
        k, fill = t + 1, None
        while k < n and k <= t + VALID:
            if o[k] >= entry:
                fill = o[k]
            elif l[k] <= sl0:
                break
            elif h[k] >= entry:
                fill = entry
            if fill is not None:
                break
            k += 1
        if fill is None:
            continue
        px = fill * (1 + slip)
        risk = px - sl0
        sl, on, out_px, j, hot, top, hold8 = sl0, False, None, k, False, px, None
        while j < n:
            if j > k and o[j] <= sl:
                out_px = o[j]; break
            if l[j] <= sl:
                out_px = sl; break
            if exit_kind == "malkan":          # book at the swing high; trail 3 candle lows once RSI >= 60
                if not np.isnan(tgt) and tgt > px and h[j] >= tgt:
                    out_px = o[j] if j > k and o[j] >= tgt else tgt; break
                on = on or rsi[j] >= 60
                if on and j >= 2:
                    sl = max(sl, l[j - 2:j + 1].min())
            elif exit_kind == "darvas":         # Darvas: stop raised to each newer box's bottom (after today)
                bb = extra["box_bottoms"][j]
                if bb == bb and bb > sl and j > k:
                    sl = bb
            elif exit_kind in ("turtle10", "turtle20"):     # Turtle: out when the price breaks the 10/20-day low
                nb = 10 if exit_kind == "turtle10" else 20
                if j >= nb:
                    lvl = l[j - nb:j].min()
                    if l[j] <= lvl:
                        out_px = min(o[j], lvl) if j > k else lvl; break
            elif exit_kind == "w30":            # Weinstein: weekly close below the 30-week SMA, sell next open
                if extra["w30_below"][j] and j + 1 < n:
                    j += 1
                    out_px = o[j]; break
            elif exit_kind in ("oneil20", "oneil25"):   # O'Neil: take profit at +20/25%; if +20% within 3 weeks,
                tp = px * (1.20 if exit_kind == "oneil20" else 1.25)   # hold at least 8 weeks, then sell
                if hold8 is None and h[j] >= px * 1.20 and j - k < 15:
                    hold8 = k + 40
                elif hold8 is None and h[j] >= tp:
                    out_px = o[j] if j > k and o[j] >= tp else tp; break
                if hold8 is not None and j >= hold8 and j + 1 < n:
                    j += 1
                    out_px = o[j]; break
            elif exit_kind == "target":       # book at the signal's target (Bulkowski's measure rule), else the stop
                if not np.isnan(tgt) and h[j] >= tgt:
                    out_px = o[j] if j > k and o[j] >= tgt else tgt; break
            elif exit_kind.startswith("trail") and exit_kind.endswith("_1R"):   # trail3_1R, trail5_1R, ...
                nb = int(exit_kind[5:-3])
                on = on or h[j] >= px + risk
                if on and j >= nb - 1:
                    sl = max(sl, l[j - nb + 1:j + 1].min())
            elif exit_kind in ("chandelier3", "rsi40_or_chand"):
                top = max(top, h[j])
                if not np.isnan(atr[j]):
                    sl = max(sl, top - 3 * atr[j])
                if exit_kind == "rsi40_or_chand" and rsi[j] < 40 and j + 1 < n:
                    j += 1
                    out_px = o[j]; break
            elif exit_kind == "low10":
                sl = max(sl, l[max(k, j - 9):j + 1].min()) if j - k >= 1 else sl
            elif exit_kind == "sma20_trail":
                if j > k and not np.isnan(sma[j]):
                    sl = max(sl, sma[j])
            elif exit_kind == "be2R_rsi40" and h[j] >= px + 2 * risk:
                sl = max(sl, px)
                if rsi[j] < 40 and j + 1 < n:
                    j += 1
                    out_px = o[j]; break
            elif exit_kind == "low20":
                sl = max(sl, l[max(k, j - 19):j + 1].min()) if j - k >= 1 else sl
            else:
                hot = hot or rsi[j] >= 70
                hit = {"rsi_55": rsi[j] < 55, "rsi_40": rsi[j] < 40, "be2R_rsi40": rsi[j] < 40,
                       "weekly_60": not np.isnan(week[j]) and week[j] < 60, "ema50": c[j] < ema[j],
                       "sma20_close": not np.isnan(sma[j]) and c[j] < sma[j],
                       "rsi_after70": rsi[j] < (60 if hot else 40),
                       "sma150_close": not np.isnan(sma150[j]) and c[j] < sma150[j],
                       "sma50_close": not np.isnan(sma50[j]) and c[j] < sma50[j],
                       "weekly_50": not np.isnan(week[j]) and week[j] < 50,
                       "rsi40_or_sma150": rsi[j] < 40 or (not np.isnan(sma150[j]) and c[j] < sma150[j])}[exit_kind]
                if hit and j + 1 < n:
                    j += 1
                    out_px = o[j]; break
            j += 1
        if out_px is None:
            out_px, j = c[-1], n - 1
        sell = out_px * (1 - slip)
        ret = (sell * (1 - sell_r)) / (px * (1 + buy_r)) - 1
        r = (sell * (1 - sell_r) - px * (1 + buy_r)) / risk
        trades.append({"entry_date": d.index[k], "exit_date": d.index[j], "R": r, "return": ret,
                       "risk_pct": risk / px, "days": (d.index[j] - d.index[k]).days,
                       "rs126": c[t] / c[t - 126] - 1 if t >= 126 else np.nan})
        free_from = j + 1
    return trades


def nse_segments(px: pd.DataFrame, jump: float = 0.40, min_bars: int = 400) -> pd.DataFrame:
    """Every NSE stock adjusted for the known corporate actions (data/reference/corporate_actions.csv); a stock's
    history is then cut at every remaining one-day close move above `jump` (likely an unadjusted split or bonus), and
    each piece of >= min_bars days is a separate series named SYMBOL, SYMBOL~2, ..."""
    from niftyta.data.corporate_actions import adjust_bars, load_actions
    acts = load_actions()
    out = []
    for sym, d in px.groupby("symbol"):
        d = d.set_index("date").dropna(subset=["open", "high", "low", "close"])
        d = d[(d[["open", "high", "low", "close"]] > 0).all(axis=1)]
        if len(d) < min_bars:
            continue
        d, _ = adjust_bars(d, acts, sym)
        r = d["close"].pct_change().abs()
        cut = np.r_[0, np.flatnonzero(r.to_numpy() > jump), len(d)]
        for i, (a, b) in enumerate(zip(cut, cut[1:])):
            if b - a >= min_bars:
                out.append(d.iloc[a:b].assign(symbol=sym if i == 0 else f"{sym}~{i + 1}").reset_index())
    print(f"nse universe: {px.symbol.nunique()} symbols -> {len(out)} series", flush=True)
    return pd.concat(out, ignore_index=True)


def stats(x: pd.DataFrame) -> dict:
    if x.empty:
        return {"trades": 0}
    r = x.R
    win, loss = r[r > 0].sum(), -r[r < 0].sum()
    by_stock = x.groupby("symbol").R.sum()
    by_year = x.groupby(x.entry_date.dt.year).R.sum()
    return {"trades": len(r), "win_rate": round((r > 0).mean(), 3), "avg_R": round(r.mean(), 3),
            "median_R": round(r.median(), 2), "total_R": round(r.sum(), 1),
            "R_without_top_20": round(r.sort_values().iloc[:-20].sum(), 1) if len(r) > 20 else np.nan,
            "profit_factor": round(win / loss, 2) if loss else np.nan,
            "stocks_positive": round((by_stock > 0).mean(), 2), "avg_days": round(x.days.mean(), 1),
            "years_positive": round((by_year > 0).mean(), 2), "worst_year_R": round(by_year.min(), 1)}


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--entries", default=",".join(ENTRIES))
    ap.add_argument("--exits", default=",".join(EXITS))
    ap.add_argument("--stops", default="candle")
    ap.add_argument("--symbols", default="")
    ap.add_argument("--label", default="")
    ap.add_argument("--no-save", action="store_true")
    ap.add_argument("--universe", default="bucket", choices=["all", "liquid2017", "bucket", "nse"],
                    help="nse = every stock in the NSE bhavcopy table (prices_daily, ~4,500 incl. delisted), "
                         "adjusted for known splits/bonuses, history cut at unexplained >40%% one-day jumps")
    ap.add_argument("--top-n", type=int, default=0,
                    help="nse: each year keep only the N stocks with the highest average daily value traded in the "
                         "previous year (a point-in-time stand-in for the top N by market cap; no share data stored)")
    ap.add_argument("--min-value", type=float, default=None,
                    help="skip signals whose 50-day average value traded is below this (rupees; nse default 1e7)")
    ap.add_argument("--min-trades", type=int, default=50, help="fewer trades than this rank last")
    ap.add_argument("--top", type=int, default=0, help="print only the N most consistent rows")
    opt = ap.parse_args()
    entries, exits, stops = opt.entries.split(","), opt.exits.split(","), opt.stops.split(",")
    only = set(opt.symbols.split(",")) if opt.symbols else None
    cfg = dict(config()["gfs_video"])
    c_ = load_costs()
    cost = (buy_cost_rate(c_), sell_cost_rate(c_), c_["slippage_per_side"])
    table_name = "prices_daily" if opt.universe == "nse" else "yfinance_prices_daily"
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as con:
        px = con.execute("SELECT symbol, date, open, high, low, close, adj_close, volume "
                         f"FROM {table_name} ORDER BY symbol, date").df()
    px["date"] = pd.to_datetime(px["date"])
    members = None
    if opt.universe == "nse" and opt.top_n:
        val = px.assign(year=px.date.dt.year + 1, value=px.close * px.volume).groupby(["year", "symbol"]).value.mean()
        members = {y: set(g.nlargest(opt.top_n).index.get_level_values("symbol")) for y, g in val.groupby(level=0)}
    if opt.universe == "nse":
        px = nse_segments(px)
    min_value = opt.min_value if opt.min_value is not None else (1e7 if opt.universe == "nse" else 0.0)
    want = set(entries)
    if opt.universe == "liquid2017":
        y17 = px[px.date.dt.year == 2017]
        keep = (y17.close * y17.volume).groupby(y17.symbol).sum().nlargest(250).index
        px = px[px.symbol.isin(keep)]
    elif opt.universe == "bucket":
        b = pd.read_csv(ROOT / "data" / "reference" / "backtest_bucket.csv")
        px = px[px.symbol.isin(b[b.in_bucket].symbol)]
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as con:
        n5 = con.execute("SELECT date, open, high, low, close FROM index_daily WHERE index_name = 'Nifty 500' "
                         "ORDER BY date").df()
    n5 = n5.assign(date=pd.to_datetime(n5.date)).set_index("date")
    n5_week = pd.Series(setups(n5, cfg).rsi_week, index=n5.index)
    n5_200 = (n5.close > n5.close.rolling(200).mean()).astype(float)     # Nifty 500 above its 200-day SMA
    closes = px.pivot_table(index="date", columns="symbol", values="close")
    rs_rank = closes.pct_change(252, fill_method=None).rank(axis=1, pct=True)   # Minervini RS: 12-month return rank
    rows = []
    for sym, d in px.groupby("symbol"):
        if only and sym not in only:
            continue
        d = d.set_index("date").dropna(subset=["open", "high", "low", "close"])
        if len(d) < 400:
            continue
        sig, s = signals(d, cfg, n5_week.reindex(d.index).ffill().to_numpy(),
                         rs_rank[sym].reindex(d.index).to_numpy() if sym in rs_rank else None,
                         n5_200.reindex(d.index).ffill().fillna(0).astype(bool).to_numpy(), want)
        if members is not None:               # top N by value traded in the previous year
            yrs, base = d.index.year, sym.split("~")[0]
            sig = {k: (v_ if k == "_extra" else [x for x in v_ if base in members.get(yrs[x[0]], ())])
                   for k, v_ in sig.items()}
        if min_value > 0:                     # liquidity: 50-day average value traded at the signal
            val50 = (d["close"] * d["volume"]).rolling(50).mean().to_numpy()
            sig = {k: (v_ if k == "_extra" else [x for x in v_ if val50[x[0]] >= min_value]) for k, v_ in sig.items()}
        if len(s.rsi_day) != len(d):
            continue
        ema = d["close"].ewm(span=50, adjust=False).mean().to_numpy()
        sma = d["close"].rolling(20).mean().to_numpy()
        sma150 = d["close"].rolling(150).mean().to_numpy()
        sma50 = d["close"].rolling(50).mean().to_numpy()
        tr = np.maximum(d["high"] - d["low"], np.maximum((d["high"] - d["close"].shift()).abs(),
                                                           (d["low"] - d["close"].shift()).abs()))
        atr = tr.rolling(20).mean().to_numpy()
        for e in entries:
            for x in exits:
                for st in stops:
                    for trd in run(d, sig[e], x, s.rsi_day, s.rsi_week, ema, cost, st, sma, atr, sma150, sma50,
                                   sig.get("_extra")):
                        rows.append({"symbol": sym, "entry": e, "exit": x, "stop": st, **trd})
    t = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    t.to_csv(OUT / "trades.csv", index=False)
    table = []
    for (e, x, st), g in t.groupby(["entry", "exit", "stop"]):
        a, b = g[g.entry_date < SPLIT], g[g.entry_date >= SPLIT]
        sa, sb, sall = stats(a), stats(b), stats(g)
        table.append({"entry": e, "exit": x, "stop": st, **{k: sall.get(k) for k in ("trades", "win_rate", "avg_R", "median_R",
                                                                          "total_R", "R_without_top_20",
                                                                          "profit_factor", "stocks_positive",
                                                                          "avg_days", "years_positive",
                                                                          "worst_year_R")},
                      "avg_R_build": sa.get("avg_R"), "avg_R_test": sb.get("avg_R"),
                      "trades_test": sb.get("trades")})
    table = pd.DataFrame(table).sort_values(["entry", "exit"])
    years = t.assign(year=t.entry_date.dt.year).groupby(["entry", "exit", "stop", "year"]).R.sum().unstack().round(0)
    table.to_csv(OUT / "summary.csv", index=False)
    years.to_csv(OUT / "by_year.csv")
    # consistency first: both halves positive, then share of positive years, positive stocks, profit factor
    table["both_halves"] = (table.avg_R_build > 0) & (table.avg_R_test > 0)
    table["enough"] = table.trades >= opt.min_trades
    table = table.sort_values(["enough", "both_halves", "years_positive", "stocks_positive", "profit_factor"],
                              ascending=False)
    cols = ["entry", "exit", "stop", "trades", "win_rate", "avg_R", "R_without_top_20", "profit_factor",
            "stocks_positive", "years_positive", "worst_year_R", "avg_days", "avg_R_build", "avg_R_test"]
    shown = table.head(opt.top) if opt.top else table
    print(shown[cols].to_string(index=False))
    if opt.top:
        pass
    elif only:
        print(t.groupby(["symbol", "entry", "exit", "stop"]).R.agg(["count", "sum"]).round(1).unstack("symbol")
              .to_string())
    else:
        print(years.to_string())
    if opt.no_save:
        return
    best = table.iloc[0]
    summary = ("GFS entries x exits on every stored stock, one position per stock, costs, R from the first stop. "
               "Build 2011-2020, test 2021-2026 (rules frozen). Survivorship caveat: today's Nifty 500 list.\n\n"
               + md_table(table, index=False) + "\n\nTotal R by entry year:\n\n" + md_table(years.reset_index(),
                                                                                         index=False) + "\n")
    (OUT / "README.md").write_text(summary)
    save_run("trend_study", {f: OUT / f for f in ("summary.csv", "by_year.csv", "trades.csv")},
             [ROOT / "docs" / "strategies" / "gfs_playbook.md"],
             {"parameters": {**cfg, "entries": entries, "exits": exits, "stops": stops, 
                             "valid_days": VALID, "split": str(SPLIT.date())}},
             summary, headline={"trades": int(best.trades), "win_rate": best.win_rate, "avg_R": best.avg_R,
                                "total_R": best.total_R, "profit_factor": best.profit_factor},
             label=(opt.label or "trend study: entries x exits") + f" (headline = most consistent: {best.entry} + {best.exit} + {best.stop})")


if __name__ == "__main__":
    main()
