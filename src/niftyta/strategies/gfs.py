"""GFS (docs/strategies/gfs_spec.md): the value buy from the lesson video (daily RSI pullback to 40) and the
advanced entry (daily RSI holds 57-63), with a choice of exits. The earlier spec is parked.
Entries also offer every researched GFS variant (gfs_video.VARIANTS: GFS 50, GFS 40-60, monthly GFS, ...), traded
with the chosen exit; the stop is always the confirmation candle's low (decided 2026-12-30)."""
import numpy as np
import pandas as pd

from ..backtest import gfs_advanced as ga
from ..backtest.engine import Result
from ..backtest.gfs import rsi_series
from ..backtest.gfs_video import VARIANTS, Setup, advanced_setups, setups, simulate, variant_signals
from .base import BLUE, ORANGE, PURPLE, Line, Param, Strategy, Timeframe, config

_C = config()["gfs_video"]
_TRAIL = tuple((n, f"Last {n} days' low") for n in (3, 4, 5))
_KEYS = ("htf_rsi_min", "htf_reading", "support", "near_support", "realert", "min_rr", "video_target", "trail_bars", "keep_order",
         "alert_valid_bars")
_READING = (("live", "Live: the week and month still forming (Malkan)"),
            ("completed", "Last completed week and month"))
_TARGET = (("target", "Book at the swing high; trail after RSI 60"), ("trail_1r", "No target: trail from +1R"))
_REALERT = (("on", "On: a new green turn after the order died"), ("off", "Off: one signal per pullback"))
WEAK_ABOVE = 2        # monthly or weekly RSI less than this above the minimum: setup weaker (can slip back by the close)
_ENTRIES = (("both", "Value (40) and advanced (60)"), ("value", "Value buy only: pullback to 40"),
            ("advanced", "Advanced only: daily RSI holds 57-63")) + tuple(VARIANTS.items())
_EXITS = (("weekly_60", "Hold until weekly RSI drops below 60"), ("rsi_40", "Daily RSI closes below 40"),
          ("rsi_55", "Daily RSI closes below 55"), ("trail_3", "Trail under the last 3 candles' low"),
          ("trail_5", "Trail under the last 5 candles' low"), ("target_2R", "Fixed target at 2x the risk"),
          ("sma150_close", "Close below the 150-day SMA"),
          ("video", "Video: swing-high target, 1:3 filter, trail after 60 (value/advanced; variants use the 150-day SMA)"))



def _settings(p: dict) -> dict:
    return {**_C, **{k: p[k] for k in _KEYS if k in p}}


def _variant(p: dict) -> str | None:
    """The chosen GFS variant (gfs_video.VARIANTS), or None for the value/advanced entries."""
    v = p.get("entries", "both")
    return v if v in VARIANTS else None


def _mode(p: dict) -> tuple[bool, bool, str]:
    """(use value entries, use advanced entries, exit). A variant is traded as the 'advanced' entry, and with the
    Video exit chosen it uses the 150-day SMA exit (the video rules are written for the value/advanced buys)."""
    exit_kind = p.get("exit_kind", "video")
    if _variant(p):
        return False, True, "sma150_close" if exit_kind == "video" else exit_kind
    entries = p.get("video_entries", "value") if exit_kind == "video" else p.get("entries", "both")
    return entries in ("both", "value"), entries in ("both", "advanced"), exit_kind


def compute(bars: pd.DataFrame, p: dict) -> pd.DataFrame:
    s = setups(bars, _settings(p))
    o, c = bars["open"].to_numpy(float), bars["close"].to_numpy(float)
    adv, adv_low = ga.advanced_state(s.rsi_day, o, c, s.htf_ok)
    cross = ga.cross_40_signals(s.rsi_day, o, c, s.htf_ok)
    out = pd.DataFrame({"rsi_day": s.rsi_day, "rsi_week": s.rsi_week, "rsi_month": s.rsi_month,
                        "gfs_target": s.target, "gfs_rr": s.rr, "gfs_signal": s.signal, "gfs_htf_ok": s.htf_ok,
                        "gfs_holding": s.holding, "gfs_low": s.pullback_low, "gfs_trigger": s.trigger,
                        "gfs_low_mark": s.low_mark, "gfs_realert": s.realert, "gfs_adv_signal": adv, "gfs_adv_low": adv_low, "gfs_cross40": cross},
                       index=bars.index)
    value, advanced, exit_kind = _mode(p)
    if _variant(p):                          # a GFS variant: its signals are the entries
        sig = variant_signals(bars, _settings(p), (_variant(p),))[0][_variant(p)][0]
        out["entry"] = out["gfs_adv_signal"] = sig
    elif exit_kind == "video":               # value and/or advanced entries under the video rules
        a = advanced_setups(o, bars["high"].to_numpy(float), bars["low"].to_numpy(float), c, s.rsi_day, s.htf_ok,
                            _settings(p), ga.ADV["top"], ga.ADV["low"])
        use_v, use_a = s.signal & value, a["signal"] & advanced & ~(s.signal & value)
        out["gfs_v_signal"] = use_v | use_a
        out["entry"] = (s.alert & use_v) | (a["alert"] & use_a)
        out["gfs_v_target"] = np.where(use_a, a["target"], s.target)
        out["gfs_v_rr"] = np.where(use_a, a["rr"], s.rr)
        if advanced:
            out["gfs_adv_signal"] = a["signal"]
    else:
        out["entry"] = ((s.signal | cross) & value) | (adv & advanced)
    out["gfs50_signal"] = variant_signals(bars, _settings(p), ("gfs50",))[0]["gfs50"][0]   # marked on the chart
    out["exit"] = False                      # exits are handled by execute()
    return out


def execute(frame: pd.DataFrame, p: dict, cash: float) -> Result:
    """Buy stop above the signal candle, stop below it, then the chosen exit (see gfs_spec.md)."""
    value, advanced, exit_kind = _mode(p)
    if exit_kind == "video":
        setup = Setup(frame["rsi_day"].to_numpy(), frame["rsi_week"].to_numpy(), frame["rsi_month"].to_numpy(),
                      frame["gfs_v_signal"].to_numpy(bool), frame["entry"].to_numpy(bool),
                      frame["gfs_v_target"].to_numpy(), frame["gfs_v_rr"].to_numpy())
        return simulate(frame, setup, _settings(p), initial_cash=cash)
    v = (frame["gfs_signal"].to_numpy(bool) | frame["gfs_cross40"].to_numpy(bool)) & value
    a = frame["gfs_adv_signal"].to_numpy(bool) & advanced
    stop = p.get("stop", "candle")
    name = _variant(p)
    return ga.simulate(frame, v, a, frame["rsi_day"].to_numpy(float), frame["rsi_week"].to_numpy(float), exit_kind,
                       initial_cash=cash, stop_pct=int(stop[3:]) / 100 if stop.startswith("pct") else 0.0,
                       labels=("value 40", name or "advanced 60"))


GOOD, BAD, NEUTRAL = "#089981", "#9598a1", "#2962ff"
WARN = "#f57c00"
SWING = 5             # a swing high is above the 5 candles on each side (as the chart's Highs lines)


def high_in_the_way(high: np.ndarray, i: int, risk_multiple: float = 3.0, low: np.ndarray | None = None,
                    k: int = SWING) -> tuple[int, float] | None:
    """The nearest unbroken high above the alert candle's high and inside its 3R line (entry + 3 x risk), using
    only candles up to i: swing highs confirmed by day i (k candles each side) and the highest high so far, as the
    chart's grey Highs lines. Returns (index, price) or None."""
    entry, stop = high[i], low[i]
    line = entry + risk_multiple * (entry - stop)
    h = high[:i + 1]
    after = np.maximum.accumulate(h[::-1])[::-1]               # highest high from each candle on
    cands = [int(np.argmax(h))] + [j for j in range(k, i - k + 1)
                                   if h[j] > max(h[j - k:j].max(), h[j + 1:j + k + 1].max())]
    best = None
    for j in cands:
        unbroken = j == i or after[j + 1] <= h[j]
        if unbroken and entry < h[j] < line and (best is None or h[j] < best[1]):
            best = (j, float(h[j]))
    return best


PURPLE_MARK = "#8e24aa"


def pullback_low(d: np.ndarray, i: int, top: float = 60.0) -> float:
    """Lowest daily RSI since the last close at or above `top`, as known on day i (NaN if none)."""
    up = np.flatnonzero(d[:i] >= top)
    return float(np.nanmin(d[up[-1] + 1:i + 1])) if len(up) and up[-1] + 1 <= i else float("nan")


def annotate(frame: pd.DataFrame, p: dict, result: Result) -> dict:
    """What the daily chart shows: a checklist per day, the pullback lows and each signal, shading, and the
    replay commentary. A marker never shows whether its order later filled: that appears as the buy arrow."""
    cfg = _settings(p)
    value, advanced, exit_kind = _mode(p)
    video = exit_kind == "video"
    f = frame
    m, w, d, low, rr, alow = (f[k].to_numpy(float) for k in ("rsi_month", "rsi_week", "rsi_day", "gfs_low", "gfs_rr",
                                                             "gfs_adv_low"))
    o, h, lo_, c = (f[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    green = c > o
    rising = np.r_[False, d[1:] > d[:-1]]
    holding, cross = f["gfs_holding"].to_numpy(bool), f["gfs_cross40"].to_numpy(bool)
    signal = f["gfs_signal"].to_numpy(bool) | (cross & (not video))
    adv_sig, htf = f["gfs_adv_signal"].to_numpy(bool), f["gfs_htf_ok"].to_numpy(bool)
    v = lambda x: "-" if np.isnan(x) else f"{x:.1f}"          # noqa: E731
    lim = cfg["htf_rsi_min"]
    checks = {"Monthly": [], "Weekly": [], "Value": [], "Advanced": [], "Candle": []}
    if video:
        checks["Reward"] = []
    live = cfg.get("htf_reading", "completed") == "live"
    tag = " (forming)" if live else " (last completed)"
    weak = lambda x: " weaker: just above" if lim < x < lim + WEAK_ABOVE else ""   # noqa: E731
    for i in range(len(f)):
        checks["Monthly"].append((m[i] > lim, f"Monthly RSI{tag} {v(m[i])} > {lim:g}{weak(m[i])}"))
        checks["Weekly"].append((w[i] > lim, f"Weekly RSI{tag} {v(w[i])} > {lim:g}{weak(w[i])}"))
        if np.isnan(low[i]):
            checks["Value"].append((False, "40: daily above 60" if d[i] >= cfg["reset_rsi"] else "40: no pullback"))
        elif low[i] < cfg["support"]:
            checks["Value"].append((False, f"40: broke {cfg['support']:g} (low {v(low[i])})"))
        else:
            ok = bool(holding[i])
            checks["Value"].append((ok, f"40 held (low {v(low[i])})" if ok else f"40: not near yet (low {v(low[i])})"))
        if np.isnan(alow[i]):
            checks["Advanced"].append((False, "60: daily above 63" if d[i] >= ga.ADV["top"] else "60: no dip from 63"))
        elif alow[i] < ga.ADV["low"]:
            checks["Advanced"].append((False, f"60: broke 57 (low {v(alow[i])})"))
        else:
            checks["Advanced"].append((True, f"60 held: dip to {v(alow[i])}"))
        checks["Candle"].append((bool(green[i] and rising[i]), "Green candle, RSI up" if green[i] and rising[i]
                                 else ("Red candle" if not green[i] else "RSI not rising")))
        if video:
            checks["Reward"].append((rr[i] >= cfg["min_rr"], f"Reward 1:{rr[i]:.1f}") if signal[i]
                                    else (None, "Reward: on a signal day"))

    status = {pd.Timestamp(x["date"]): x["status"] for x in result.signals}
    traded = {pd.Timestamp(t["signal_date"]): t for t in result.trades.to_dict("records")} \
        if len(result.trades) and "signal_date" in result.trades else {}
    markers, rows, notes = [], [], []
    lows = f.index[f["gfs_low_mark"].to_numpy(bool)]
    name = _variant(p)
    short = VARIANTS[name].split(":")[0] if name else None            # e.g. "GFS 50"
    days = [(day, "value 40") for day in f.index[signal & value]] + \
           [(day, short or "advanced 60") for day in f.index[adv_sig & advanced & ~(signal & value)]]
    if not name and p.get("mark_gfs50", "on") == "on" and "gfs50_signal" in f:      # GFS 50 on top of the chosen entries
        taken = {d_ for d_, _ in days}
        days += [(day, "GFS 50") for day in f.index[f["gfs50_signal"].to_numpy(bool)] if day not in taken]
    for day, setup in sorted(days):
        i = f.index.get_loc(day)
        st = status.get(day, "marked only: not one of the tested entries" if setup == "GFS 50" and not name
                        else "outside the tested dates")
        known = st.startswith("skipped")               # known on the day; a fill or a miss is only known later
        again = False
        if setup == "value 40":
            before = lows[lows <= day] if not cross[i] else lows[:0]
            if len(before):                            # the pullback's low is only known to be the low now
                markers.append({"time": before[-1], "reveal": day, "position": "below", "shape": "circle",
                                "color": NEUTRAL, "text": f"RSI {f.at[before[-1], 'rsi_day']:.0f}"})
            again = bool(f["gfs_realert"].iat[i]) if "gfs_realert" in f else False
            label = ("GFS 40 re-alert" if again else "GFS 40") + (f" 1:{rr[i]:.1f}" if video else "")
            dip = (f"daily RSI dipped under 40 and crossed back above it ({v(d[i - 1])} to {v(d[i])})" if cross[i]
                   else f"daily RSI pulled back to {v(low[i])} and held 40")
        elif setup == "advanced 60":
            label = "GFS 60"
            dip = f"daily RSI dipped to {v(alow[i - 1] if not np.isnan(alow[i - 1]) else alow[i])} and held 57-63"
        else:                                          # GFS 50 or another researched variant
            label = setup
            rule = VARIANTS["gfs50" if setup == "GFS 50" else name].split(": ", 1)[1]
            dip = f"daily RSI pulled back to {v(pullback_low(d, i))} ({rule})"
        block = high_in_the_way(h, i, cfg["min_rr"], lo_) if setup == "value 40" else None
        warn = ""
        if block and not known:                        # a high (the chart's grey lines) sits inside the 3R line
            label += " ⚠"
            near = (f". Warning: the {f.index[block[0]]:%d %b %Y} high {block[1]:.2f} is inside the {cfg['min_rr']:g}R line "
                    f"(1:{(block[1] - h[i]) / (h[i] - lo_[i]):.1f})")
            warn = near + (": expect resistance there; the trail from +1R manages it" if rr[i] >= cfg["min_rr"] else
                           f", and the pullback top gives only 1:{rr[i]:.1f}: skip by the playbook (needs 1:{cfg['min_rr']:g})")
        if known:
            label = ("skip 1:%.1f" % rr[i]) if "reward" in st else label + " (in a trade)"
        markers.append({"time": day, "position": "above", "shape": "square",
                        "color": BAD if known else (PURPLE_MARK if setup == "GFS 50" else (WARN if warn else GOOD)),
                        "text": label})
        notes.append({"time": day, "reveal": day, "pause": True,
                      "text": ("GFS VALUE re-alert (the earlier order in this pullback died; new levels from "
                               "this candle)" if setup == "value 40" and again else
                               f"GFS {setup.split()[0].upper()} signal") + f": monthly RSI {v(m[i])}, weekly {v(w[i])}, {dip}; "
                              f"green candle with RSI up to {v(d[i])}. Buy above {h[i]:.2f}, stop {lo_[i]:.2f}"
                              + (f" ({st})" if known else "") + warn
                              + (". Weaker: monthly or weekly RSI only just above 60 and still forming, so it can "
                                 "slip back by the close" if live and (weak(m[i]) or weak(w[i])) else "")})
        t = traded.get(day)
        rows.append({"date": day.date(), "setup": setup + (" re-alert" if again else ""), "status": st, "monthly_rsi": round(m[i], 1),
                     "weekly_rsi": round(w[i], 1), "daily_rsi": round(d[i], 1),
                     "pullback_low": round(low[i] if setup == "value 40" else
                                           (alow[i - 1] if setup == "advanced 60" else pullback_low(d, i)), 1),
                     "planned_reward": round(rr[i], 2) if setup == "value 40" else None,
                     "R": round(t["R"], 2) if t else None, "return": t["return"] if t else None,
                     "exit": t["reason"] if t else None})
    # the higher timeframes switching on and off
    for i in range(1, len(f)):
        if htf[i] != htf[i - 1] and not (np.isnan(m[i]) or np.isnan(w[i])):
            notes.append({"time": f.index[i], "reveal": f.index[i], "pause": False,
                          "text": (f"GFS conditions ON: monthly RSI {v(m[i])} and weekly {v(w[i])} both above 60"
                                   if htf[i] else f"GFS conditions OFF: monthly RSI {v(m[i])}, weekly {v(w[i])}")})
    # yellow: monthly and weekly RSI above 60; green: daily RSI at or above 60 as well
    shade = pd.Series(np.where(htf, np.where(d >= cfg["reset_rsi"], 2, 1), 0), index=f.index)
    return {"checks": [{"label": k, "data": x} for k, x in checks.items()], "markers": markers, "shade": shade,
            "shade_colors": {1: "rgba(255,193,7,0.16)", 2: "rgba(8,153,129,0.16)"}, "notes": notes,
            "signals": pd.DataFrame(rows, columns=["date", "setup", "status", "monthly_rsi", "weekly_rsi", "daily_rsi",
                                                   "pullback_low", "planned_reward", "R", "return", "exit"]),
            "legend": "Background: yellow = monthly and weekly RSI above 60 (" + ("the candles still forming, as "
                      "at each day's close" if live else "last completed candles") + "); green = daily "
                      "RSI at or above 60 as well. Green square = a signal: GFS 40 (value buy, daily RSI held 40) or "
                      "GFS 60 (advanced, daily RSI held 57-63); purple square = GFS 50 (daily RSI held 50-55, the best "
                      "variant in the strategy lab); \"re-alert\" = a new green turn in the same "
                      "pullback after the earlier order died (cancelled, expired or stopped); grey = skipped (a trade was open, or reward below "
                      "1:3 in video mode). The buy arrow shows whether the order filled. Blue dot = the 40 "
                      "pullback's RSI low. Hover on a day for the checklist; during a replay the box above the charts "
                      "explains each signal and trade."}


def _higher(column: str, color: str):
    """RSI on that timeframe's own candles (the rules use completed candles only)."""
    def values(bars: pd.DataFrame, p: dict) -> pd.DataFrame:
        return pd.DataFrame({column: rsi_series(bars, _C["rsi_period"])}, index=bars.index)
    return values, (), (Line(column, "RSI", color, good_above=_C["htf_rsi_min"]),)


STRATEGY = Strategy(
    key="gfs", name="GFS (month, week, day RSI)", order=5,
    rules="Monthly and weekly RSI above 60, read live from the candles still forming (Malkan's way) or from the last "
          "completed ones (setting). Two entries: value buy = daily RSI falls back to "
          "near 40 and holds (no close below 40), or dips under 40 (not below 38) and crosses back above 40; advanced = daily RSI dips from 63 to between 57 and 63 and holds. "
          "Buy above the first green candle where daily RSI turns up (buy stop, live 2 days); stoploss below that "
          "candle. Re-alert (value buy, setting): if that order dies, the next green turn in the same pullback is a new "
          "signal with its own levels. Exit as chosen: by default hold until weekly RSI drops below 60. The video's own exit (swing-high "
          "target, skip below 1:3, trail after RSI 60) is available for the value buy.",
    params=(Param("entries", "Entries", "both", 0, 0, _ENTRIES),
            Param("exit_kind", "Exit", "weekly_60", 0, 0, _EXITS),
            Param("htf_rsi_min", "Monthly and weekly RSI above", _C["htf_rsi_min"], 1, 99),
            Param("htf_reading", "Monthly and weekly RSI read from", _C.get("htf_reading", "live"), 0, 0, _READING),
            Param("support", "Value buy: daily RSI support (no close below)", _C["support"], 1, 99),
            Param("near_support", "Value buy: daily RSI must dip to at most", _C["near_support"], 1, 99),
            Param("video_entries", "Video exit: entries", "value", 0, 0, _ENTRIES),
            Param("mark_gfs50", "Also mark GFS 50 signals (purple)", "on", 0, 0, (("on", "On"), ("off", "Off"))),
            Param("realert", "Value buy: re-alerts in the same pullback", "on" if _C.get("realert") else "off", 0, 0,
                  _REALERT),
            Param("min_rr", "Video exit: minimum reward to risk", _C["min_rr"], 0.5, 20.0),
            Param("video_target", "Video exit: target", _C.get("video_target", "target"), 0, 0, _TARGET),
            Param("trail_bars", "Video exit: trailing stop after RSI 60", _C["trail_bars"], 3, 5, _TRAIL)),
    compute=compute, execute=execute, rsi_panel=True, annotate=annotate,
    panel=(Line("rsi_day", "Daily RSI", BLUE, good_above=_C["reset_rsi"]),),
    timeframes=(Timeframe("1M", "Monthly", "rsi_month", *_higher("rsi_month", ORANGE)),
                Timeframe("1W", "Weekly", "rsi_week", *_higher("rsi_week", PURPLE))))
