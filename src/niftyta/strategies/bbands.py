"""Bollinger Bands as taught in the video course, with the books' rules where they differ
(docs/strategies/bbands_spec.md). The earlier rules (buy back above the lower band, sell back below the upper band)
are parked: docs/strategies/parked/bbands_v1.md."""
from types import SimpleNamespace

import numpy as np
import pandas as pd

from ..backtest.bbands_video import DEFAULTS, SETUPS, bands, setups, simulate
from ..backtest.engine import Result
from ..backtest.gfs import rsi_series
from .base import BLUE, GREY, ORANGE, Line, Param, Strategy, Timeframe, config

_C = {**DEFAULTS, **config()["bbands_video"]}
_USE = (("all", "All three setups"), ("squeeze", "Squeeze breakout only"), ("w_bottom", "W bottom only"),
        ("dual", "Dual band only"))
_EXIT = (("band", "First close back inside the band"), ("rsi", "Daily RSI closes below 60"))
_CMF = ((0, "Off"), (1, "Money flow (CMF 20) above 0"))
_KEYS = ("volume_ratio", "cmf_filter", "exit_mode")


def _settings(p: dict) -> dict:
    return {**_C, **{k: p[k] for k in _KEYS if k in p}}


def _use(p: dict) -> tuple:
    return SETUPS if p.get("setups", "all") == "all" else (p["setups"],)


def compute(bars: pd.DataFrame, p: dict) -> pd.DataFrame:
    s = setups(bars, _settings(p), _use(p))
    out = pd.DataFrame({"upper": s.upper, "middle": s.middle, "lower": s.lower, "rsi": s.rsi,
                        "bandwidth": s.bandwidth, "squeeze": s.squeeze_low, "squeeze_recent": s.squeeze_recent,
                        "vol_ratio": s.vol_ratio, "cmf": s.cmf, "w_middle": s.w_middle, "w_close": s.w_close,
                        "w_low": s.w_low, "w_rising": s.w_rising, "bb_kind": s.kind, "bb_stop": s.stop,
                        "bb_target": s.target}, index=bars.index)
    out["entry"] = s.alert
    out["exit"] = False                      # exits are handled by execute()
    return out


def execute(frame: pd.DataFrame, p: dict, cash: float) -> Result:
    """Orders and exits per setup (see bbands_spec.md). Uses the columns compute() wrote, so the warm-up before the
    test window still counts."""
    s = SimpleNamespace(upper=frame["upper"].to_numpy(float), rsi=frame["rsi"].to_numpy(float),
                        w_middle=frame["w_middle"].to_numpy(float), w_close=frame["w_close"].to_numpy(float),
                        alert=frame["entry"].to_numpy(bool), kind=frame["bb_kind"].to_numpy(object),
                        stop=frame["bb_stop"].to_numpy(float), target=frame["bb_target"].to_numpy(float))
    return simulate(frame, s, _settings(p), initial_cash=cash)


GOOD, BAD, SHORT, INFO = "#089981", "#9598a1", ORANGE, BLUE
NAMES = {"squeeze": "Squeeze breakout", "w_bottom": "W bottom", "dual": "Dual band"}
PAUSE = {"squeeze_alert", "squeeze_skip", "squeeze_down", "w_confirm", "m_confirm", "dual"}
SIGNAL_EVENT = {"squeeze_alert": "squeeze", "w_confirm": "w_bottom", "dual": "dual"}


def annotate(frame: pd.DataFrame, p: dict, result: Result) -> dict:
    """Every pattern as it appears (markers revealed only once the pattern is known), a checklist per day, squeeze
    shading, the signals table and a day-by-day commentary for the replay."""
    cfg = _settings(p)
    f = frame
    s = setups(f, cfg, _use(p))
    idx = f.index
    status = {(pd.Timestamp(x["date"]), x["setup"]): x["status"] for x in result.signals}
    traded = {}
    if len(result.trades) and "signal_date" in result.trades:
        traded = {(pd.Timestamp(t["signal_date"]), t["setup"]): t for t in result.trades.to_dict("records")}

    markers, rows, notes = [], [], []
    for i, reveal, name, text, is_long in s.events:
        day, shown = idx[i], idx[reveal]
        setup = SIGNAL_EVENT.get(name)
        if setup and s.kind[i] != setup:
            setup = None                   # another setup took that day (squeeze, then W bottom, then dual)
        st = status.get((day, setup), "") if setup else ""
        if setup and "entry" in f and not f["entry"].iat[i]:
            continue                       # before the indicators are ready: not a signal the tester traded
        if setup and setup in _use(p):
            st = st or "outside the tested dates"
            t = traded.get((day, setup))
            busy = st.startswith("skipped")       # known on the day; a fill or a miss is not, so it is not shown
            label = {"squeeze": "Squeeze", "w_bottom": "W", "dual": "Dual"}[setup]
            markers.append({"time": day, "position": "above", "shape": "square", "color": BAD if busy else GOOD,
                            "text": label + (" (in a trade)" if busy else "")})
            rows.append({"date": day.date(), "setup": NAMES[setup], "status": st,
                         "stop": round(s.stop[i], 2) if not np.isnan(s.stop[i]) else None,
                         "target": round(s.target[i], 2) if not np.isnan(s.target[i]) else None,
                         "rsi": round(s.rsi[i], 1), "volume_x": None if np.isnan(s.vol_ratio[i])
                         else round(s.vol_ratio[i], 2),
                         "R": round(t["R"], 2) if t else None, "return": t["return"] if t else None,
                         "exit": t["reason"] if t else None})
            text += ". Not taken: already in a trade" if busy else ""
        elif name == "squeeze":
            markers.append({"time": day, "position": "below", "shape": "circle", "color": INFO, "text": "squeeze"})
        elif name in ("squeeze_skip", "dual", "w_confirm", "squeeze_alert"):
            markers.append({"time": day, "position": "above", "shape": "square", "color": BAD,
                            "text": {"squeeze_skip": "skip", "dual": "Dual (off)", "w_confirm": "W (off)",
                                     "squeeze_alert": "Squeeze (off)"}[name]})
        elif name == "squeeze_down":
            markers.append({"time": day, "position": "below", "shape": "square", "color": SHORT, "text": "Squeeze down"})
        elif name in ("w_low1", "w_low2"):
            markers.append({"time": day, "reveal": shown, "position": "below", "shape": "circle", "color": INFO,
                            "text": "W1" if name == "w_low1" else "W2"})
        elif name in ("m_high1", "m_high2"):
            markers.append({"time": day, "reveal": shown, "position": "above", "shape": "circle", "color": SHORT,
                            "text": "M1" if name == "m_high1" else "M2"})
        elif name == "m_confirm":
            markers.append({"time": day, "position": "below", "shape": "square", "color": SHORT, "text": "M top"})
        notes.append({"time": day, "reveal": shown, "text": text, "pause": name in PAUSE})

    checks = _checks(f, s, cfg)
    shade = pd.Series(np.where(s.squeeze_low, 2, np.where(s.squeeze_recent, 1, 0)), index=idx)
    return {"checks": checks, "markers": markers, "shade": shade, "notes": notes,
            "shade_colors": {1: "rgba(41,98,255,0.05)", 2: "rgba(41,98,255,0.14)"},
            "signals": pd.DataFrame(rows, columns=["date", "setup", "status", "stop", "target", "rsi", "volume_x",
                                                   "R", "return", "exit"]),
            "legend": "Blue background = squeeze (darker: band width at its lowest in 125 days; lighter: a squeeze "
                      "in the last 20 days). Green square above a candle = a long setup on that day (grey: "
                      "not taken because a trade was open); the buy arrow shows if the order filled. Blue dots W1/W2 = the W's two lows, shown once the W is confirmed. Orange = "
                      "short setups (squeeze down, M top with M1/M2), marked only. RSI turns green above 60. Hover "
                      "on a day for the checklist; during a replay the box above the charts explains each day."}


def _checks(f: pd.DataFrame, s, cfg: dict) -> list:
    c = f["close"].to_numpy(float)
    out = {"Squeeze": [], "Band": [], "RSI": [], "Volume": [], "Money flow": [], "Weekly": []}
    for i in range(len(f)):
        bw = s.bandwidth[i]
        if np.isnan(bw):
            out["Squeeze"].append((None, "Band width: not enough data"))
        else:
            ok = bool(s.squeeze_low[i] or s.squeeze_recent[i])
            out["Squeeze"].append((ok, f"Width {bw:.1%}" + (", squeeze" if s.squeeze_low[i] else
                                                           ", squeeze recently" if ok else "")))
        if np.isnan(s.upper[i]):
            out["Band"].append((None, "Bands: -"))
        elif c[i] > s.upper[i]:
            out["Band"].append((True, "Closed above the upper band"))
        elif c[i] < s.lower[i]:
            out["Band"].append((False, "Closed below the lower band"))
        else:
            pos = (c[i] - s.lower[i]) / (s.upper[i] - s.lower[i])
            out["Band"].append((False, f"Inside the bands ({pos:.0%} of the way up)"))
        r = s.rsi[i]
        out["RSI"].append((None, "RSI -") if np.isnan(r) else (r > cfg["rsi_long"], f"RSI {r:.0f} > {cfg['rsi_long']}"))
        v = s.vol_ratio[i]
        need = cfg["volume_ratio"] or 1.5
        out["Volume"].append((None, "Volume -") if np.isnan(v) else (v >= need, f"Volume {v:.1f}x avg"))
        m = s.cmf[i]
        out["Money flow"].append((None, "Money flow -") if np.isnan(m) else (m > 0, f"Money flow {m:+.2f}"))
        wm, wc = s.w_middle[i], s.w_close[i]
        if np.isnan(wm):
            out["Weekly"].append((None, "Weekly: -"))
        else:
            up = wc > wm and bool(s.w_rising[i])
            out["Weekly"].append((up, f"Weekly close {'above' if wc > wm else 'below'} its middle band"
                                  + (", rising" if s.w_rising[i] else "")))
    return [{"label": k, "data": v} for k, v in out.items()]


def _higher(color: str):
    def values(bars: pd.DataFrame, p: dict) -> pd.DataFrame:
        up, mid, lo = bands(bars["close"].to_numpy(float), _C["period"], _C["std"])
        return pd.DataFrame({"upper": up, "middle": mid, "lower": lo, "rsi": rsi_series(bars, _C["rsi_period"])},
                            index=bars.index)
    overlays = (Line("upper", "Upper band", GREY), Line("middle", "Middle band", color), Line("lower", "Lower band", GREY))
    return values, overlays, (Line("rsi", "RSI", BLUE, good_above=_C["rsi_long"]),)


STRATEGY = Strategy(
    key="bbands", name="Bollinger Bands (squeeze, W bottom, dual band)", order=4,
    rules="Three long setups on 20-day, 2-deviation bands. Squeeze breakout: after band width hits its lowest in 125 "
          "days, the first close above the upper band with RSI above 60; buy above that candle, stop below it, sell "
          "on the first close back inside the band. W bottom: a low below the lower band, then a second low within "
          "4% but inside the band; buy when price closes above the peak between them, stop below the second low, "
          "target a measured move. Dual band: the weekly chart pulls back to its rising 20-week average while the "
          "daily touches its lower band; buy above the first green candle, sell at the upper band. Short setups "
          "are marked only.",
    params=(Param("setups", "Setups to trade", "all", 0, 0, _USE),
            Param("exit_mode", "Squeeze breakout exit", _C["exit_mode"], 0, 0, _EXIT),
            Param("volume_ratio", "Breakout volume at least (x 50-day avg, 0 = off)", float(_C["volume_ratio"]), 0.0, 5.0),
            Param("cmf_filter", "Volume confirmation", int(_C["cmf_filter"]), 0, 1, _CMF)),
    compute=compute, execute=execute, annotate=annotate, rsi_panel=True,
    overlays=(Line("upper", "Upper band", GREY), Line("middle", "Middle band", ORANGE),
              Line("lower", "Lower band", GREY)),
    panel=(Line("rsi", "Daily RSI", BLUE, good_above=_C["rsi_long"]),),
    timeframes=(Timeframe("1M", "Monthly", "", *_higher(ORANGE)),
                Timeframe("1W", "Weekly", "w_middle", *_higher(ORANGE))))
