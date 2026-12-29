"""One chart per timeframe (longest first), stacked vertically or side by side, with crosshairs synced by date.

Built directly on TradingView's Lightweight Charts (the copy bundled with lightweight-charts-python), because
all charts must live in one page to share the pointer."""
from __future__ import annotations

import json
from pathlib import Path

import lightweight_charts
import pandas as pd
import streamlit as st
import talib

from ..indicators import candles as candle_patterns
from ..pipeline import tester
from ..strategies import Strategy
from . import replay, rsi_guides
from .lw_chart import trade_markers

LIBRARY = Path(lightweight_charts.__file__).parent / "js" / "lightweight-charts.js"
TEMPLATE = Path(__file__).with_name("mtf_chart.html")
RANK = {"1D": 0, "1W": 1, "1M": 2}
LAYOUTS = {"vertical": "Vertical (stacked)", "horizontal": "Horizontal (side by side)"}


def _seconds(date) -> int:
    return int(pd.Timestamp(date).normalize().timestamp())


GOOD = "#089981"                 # a line at or above its `good_above` level
SHADE = {1: "rgba(8,153,129,0.06)", 2: "rgba(8,153,129,0.16)"}


def _points(series: pd.Series, good_above: float | None = None, color: str = "") -> list[dict]:
    """Every date is kept (blank where there is no value) so a pane's bars line up with its candles. With
    good_above, each point is coloured green at or above that level and `color` below it."""
    out = []
    for d, v in series.items():
        if pd.isna(v):
            out.append({"time": _seconds(d)})
            continue
        point = {"time": _seconds(d), "value": round(float(v), 2)}
        if good_above is not None:
            point["color"] = GOOD if v >= good_above else color
        out.append(point)
    return out


def _line(x, bars: pd.DataFrame) -> dict:
    return {"label": x.label, "color": x.color, "above": x.good_above,
            "data": _points(bars[x.column], x.good_above, x.color)}


def _pane(rule: str, title: str, bars: pd.DataFrame, overlays, panel, months: int, rsi: bool) -> dict:
    return {
        "rsi": rsi and bool(panel),
        "rank": RANK[rule], "title": title, "months": months,
        "candles": [{"time": _seconds(d), "open": round(o, 2), "high": round(h, 2), "low": round(low, 2),
                     "close": round(c, 2)}
                    for d, o, h, low, c in bars[["open", "high", "low", "close"]].itertuples()],
        "overlays": [_line(x, bars) for x in overlays],
        "panel": [_line(x, bars) for x in panel],
        "markers": [], "levels": [], "used": [],
    }


PATTERN_COLOR = {1: "#089981", -1: "#f23645", 0: "#787b86"}
# "Key" patterns (the Patterns button's middle setting): strong shapes, in a place that matters for GFS.
KEY_BULL = {"kicker", "engulfing", "morning_star", "hammer", "pro_gap_up", "bull_sash"}
KEY_BEAR = {"kicker", "engulfing", "evening_star", "shooting_star", "pro_gap_down"}


def _key(pattern: str, direction: int, rsi: float) -> bool:
    """Bullish: at GFS support, RSI near 40 (<= 47) or near 60 (55-65). Bearish: RSI stretched (>= 70), a warning
    while in a trade. RSI of the same timeframe, at that candle's close."""
    if rsi != rsi:                                     # NaN: not enough history
        return False
    if direction > 0:
        return pattern in KEY_BULL and (rsi <= 47 or 55 <= rsi <= 65)
    if direction < 0:
        return pattern in KEY_BEAR and rsi >= 70
    return False


def pattern_marks(bars: pd.DataFrame) -> list[dict]:
    """Candle patterns for the chart page: one entry per candle (its strongest pattern). bars must hold completed
    candles only (no forming week or month), so a pattern is never shown before its last candle has closed; `reveal`
    is that candle's date (for weeks and months, the period end). dir 0 (doji) goes to the legend only; weak
    patterns (harami, dragonfly, gravestone) get an arrow without text, their name is in the hover legend.
    `key` marks the few shown with Patterns set to "Key" (see _key)."""
    p = candle_patterns.strongest(bars)
    b = bars.dropna(subset=["close"])
    rsi = pd.Series(talib.RSI(b["close"].to_numpy(float), 14), index=b.index) if len(b) else pd.Series(dtype=float)
    return [{"time": _seconds(r.time), "reveal": _seconds(r.time), "dir": int(r.direction), "name": r.name,
             "also": r.also, "text": r.label if r.rank > 1 else "",       # weak ones (harami, dojis): arrow only
             "key": _key(r.pattern, int(r.direction), float(rsi.get(r.time, float("nan")))),
             "color": PATTERN_COLOR[int(r.direction)],
             "position": "belowBar" if r.direction > 0 else "aboveBar",
             "shape": "arrowUp" if r.direction > 0 else "arrowDown"}
            for r in p.itertuples()]


DIV_K = {"1D": 5, "1W": 3}            # a swing high or low has k candles on each side
DIV_GAP = {"1D": 10, "1W": 10}        # the two swings at most this many candles apart (the user, 2026-12-29)
DIV_BEAR, DIV_BULL = 60.0, 40.0       # bearish: first RSI high at or above 60; bullish: first RSI low at or below 40


def divergences(bars: pd.DataFrame, rule: str) -> list[dict]:
    """Regular RSI(14) divergences between consecutive swing highs (bearish: higher price high, lower RSI) and swing
    lows (bullish: lower price low, higher RSI). bars must hold completed candles only. `reveal` is the candle that
    confirms the second swing (k candles later), so a replay never shows one early."""
    if rule not in DIV_K:
        return []
    b = bars.dropna(subset=["high", "low", "close"])
    if len(b) < 30:
        return []
    k, gap = DIV_K[rule], DIV_GAP[rule]
    h, lo, t = b["high"].to_numpy(float), b["low"].to_numpy(float), list(b.index)
    rsi = talib.RSI(b["close"].to_numpy(float), 14)
    out = []
    for kind, px in (("bear", h), ("bull", lo)):
        piv = [i for i in range(k, len(b) - k) if rsi[i] == rsi[i] and
               all((px[i] > px[j]) if kind == "bear" else (px[i] < px[j]) for j in range(i - k, i + k + 1) if j != i)]
        for a, c in zip(piv, piv[1:]):
            if c - a > gap:
                continue
            if kind == "bear" and px[c] > px[a] and rsi[c] < rsi[a] and rsi[a] >= DIV_BEAR or \
               kind == "bull" and px[c] < px[a] and rsi[c] > rsi[a] and rsi[a] <= DIV_BULL:
                out.append({"kind": kind, "t1": _seconds(t[a]), "t2": _seconds(t[c]), "p1": round(float(px[a]), 2),
                            "p2": round(float(px[c]), 2), "r1": round(float(rsi[a]), 2), "r2": round(float(rsi[c]), 2),
                            "reveal": _seconds(t[c + k])})
    return sorted(out, key=lambda d: d["t2"])


def chart_data(strategy: Strategy, frame: pd.DataFrame, params: dict, trades: pd.DataFrame, open_trade=None,
               levels: bool = False, annotations: dict | None = None) -> list[dict]:
    """frame: a prepared daily frame (tester.prepare). Returns the panes, longest timeframe first, daily last.
    annotations: from strategy.annotate (checklist, markers, shading) for the daily chart."""
    panes = []
    for tf in strategy.timeframes:
        view = tester.timeframe_view(frame, tf, params, include_forming=True)
        pane = _pane(tf.rule, tf.title, view, tf.overlays, tf.panel, 120 if tf.rule == "1M" else 36,
                     strategy.rsi_panel)
        lines = list(tf.overlays) + list(tf.panel)
        pane["steps"] = replay.forming_steps(frame, tf.rule, lambda b, tf=tf: tf.values(b, params),
                                             [x.column for x in lines], bool(len(view) and view["forming"].iloc[-1]))
        if len(view) and view["forming"].iloc[-1]:      # fainter, and labelled in the legend
            up = view["close"].iloc[-1] >= view["open"].iloc[-1]
            faint = "rgba(38,166,154,0.45)" if up else "rgba(239,83,80,0.45)"
            pane["candles"][-1].update(color=faint, wickColor=faint)
            pane["forming"] = {"time": pane["candles"][-1]["time"], "asof": _seconds(frame.index.max())}
        pane["patterns"] = pattern_marks(view[~view["forming"]] if len(view) else view)   # completed candles only
        pane["divs"] = divergences(view[~view["forming"]], tf.rule) if len(view) else []
        panes.append(pane)
    daily = _pane("1D", "Daily", frame, strategy.overlays, strategy.panel, 12, strategy.rsi_panel)
    daily["patterns"] = pattern_marks(frame)
    daily["divs"] = divergences(frame, "1D")
    marks = trade_markers(trades, open_trade) + list((annotations or {}).get("markers", []))
    daily["markers"] = [{"time": _seconds(m["time"]), "position": m["position"] + "Bar",
                         "shape": m["shape"].replace("_u", "U").replace("_d", "D"), "color": m["color"],
                         "text": m["text"], **({"reveal": _seconds(m["reveal"])} if "reveal" in m else {})}
                        for m in sorted(marks, key=lambda m: pd.Timestamp(m["time"]))]
    if annotations:
        times = [_seconds(x) for x in frame.index]
        shade = annotations.get("shade")
        if shade is not None:
            level = shade.reindex(frame.index).fillna(0).astype(int).to_numpy()
            colors = annotations.get("shade_colors") or SHADE
            daily["shade"] = [{"time": t, "value": 1, "color": colors[v]} if v else {"time": t}
                              for t, v in zip(times, level)]
        daily["checks"] = [{"label": c["label"], "data": [{"time": t, "ok": None if ok is None else bool(ok),
                                                           "text": text}
                                                          for t, (ok, text) in zip(times, c["data"])]}
                           for c in annotations.get("checks", [])]
    if levels:
        for t in trades.to_dict("records"):
            days = frame.loc[t["entry_date"]:t["exit_date"]].index
            for key, color in (("stop", "#c62828"), ("target", "#008300")):
                value = t.get(key)
                if len(days) and value is not None and pd.notna(value) and abs(value) != float("inf"):
                    daily["levels"].append({"color": color, "data": _points(pd.Series(float(value), index=days))})
    # the higher-timeframe values the daily rules used on each day (last completed candle before it)
    daily["used"] = [{"label": f"{tf.title} value used", "data": _points(frame[tf.column])}
                     for tf in strategy.timeframes if tf.column]
    daily["notes"] = _notes(trades, open_trade, (annotations or {}).get("notes", []))
    return panes + [daily]


def _notes(trades: pd.DataFrame, open_trade, notes: list[dict]) -> list[dict]:
    """The replay commentary: the strategy's own notes (each shown on its `reveal` day) plus every trade's entry and
    exit, sorted by the day they become known."""
    out = [{"time": _seconds(x["time"]), "reveal": _seconds(x.get("reveal", x["time"])), "text": x["text"],
            "pause": bool(x.get("pause"))} for x in notes]
    num = lambda v: v is not None and pd.notna(v) and abs(v) != float("inf")      # noqa: E731
    for t in trades.to_dict("records") if len(trades) else []:
        plan = ", ".join(f"{k} {t[k]:.2f}" for k in ("stop", "target") if num(t.get(k)))
        setup = f" ({t['setup'].replace('_', ' ')})" if t.get("setup") else ""
        when = _seconds(t["entry_date"])
        at = lambda k: f" at {t[k]:.2f}" if num(t.get(k)) else ""                  # noqa: E731
        out.append({"time": when, "reveal": when, "pause": False, "kind": "buy",
                    "text": f"BOUGHT{setup}{at('entry_price')}" + (f": {plan}" if plan else "")})
        when = _seconds(t["exit_date"])
        r = f", {t['R']:+.2f}R" if num(t.get("R")) else ""
        ret = f". Return {t['return']:+.1%}" if num(t.get("return")) else ""
        why = f": {t['reason']}" if t.get("reason") else ""
        out.append({"time": when, "reveal": when, "pause": False, "kind": "sell",
                    "text": f"SOLD{at('exit_price')}{why}{ret}{r}"})
    if open_trade is not None:
        when = _seconds(open_trade[0])
        out.append({"time": when, "reveal": when, "pause": False, "kind": "buy",
                    "text": f"BOUGHT at {open_trade[1]:.2f}, still open at the end of the data"})
    return sorted(out, key=lambda x: (x["reveal"], x["time"]))


def html(panes: list[dict], title: str = "", layout: str = "vertical", grid: bool = False,
         focus: dict | None = None) -> str:
    """grid: the panes belong to several instruments (each pane has a `group` and a `name`).
    focus: {"date": day, "replay": bool, "on": bool} opens the charts on that day, or starts the replay the day
    before it (on=True: on that day itself)."""
    if layout not in LAYOUTS:
        raise ValueError(f"layout must be one of {list(LAYOUTS)}")
    focus = {"time": _seconds(focus["date"]), "replay": bool(focus.get("replay")), "on": bool(focus.get("on"))} \
        if focus else None
    payload = json.dumps({"layout": layout, "title": title, "grid": grid, "panes": panes, "band": rsi_guides.BAND,
                          "guides": rsi_guides.LINES, "focus": focus}, allow_nan=False).replace("</", "<\\/")
    return (TEMPLATE.read_text().replace("/*LIBRARY*/", LIBRARY.read_text()).replace('"/*DATA*/"', payload))


def height(panes: list[dict], layout: str = "vertical") -> int:
    toolbar = 44                             # replay controls and the full screen button
    if layout == "horizontal":
        return toolbar + (LEARN if panes and panes[-1].get("notes") else 0) + 720
    checks = 34 if panes and panes[-1].get("checks") else 0      # the daily checklist line
    learn = LEARN if panes and panes[-1].get("notes") else 0        # the replay commentary box
    return toolbar + learn + 490 * (len(panes) - 1) + 640 + checks   # each higher timeframe 480 + gap, then the daily chart


LEARN = 128                       # height of the commentary box (px), as in mtf_chart.html
HELP = Path(__file__).resolve().parents[3] / "docs" / "charts_and_replay.md"


def help_panel() -> None:
    """The user guide (docs/charts_and_replay.md), folded away under the charts' heading."""
    if HELP.exists():
        with st.expander("How to use these charts and the replay"):
            st.markdown(HELP.read_text().split("\n", 1)[1])


def show(strategy: Strategy, frame: pd.DataFrame, params: dict, trades: pd.DataFrame, open_trade=None,
         levels: bool = False, title: str = "", annotations: dict | None = None, focus: dict | None = None) -> None:
    help_panel()
    layout = st.radio("Chart layout", list(LAYOUTS), format_func=LAYOUTS.get, horizontal=True, key="mtf_layout")
    panes = chart_data(strategy, frame, params, trades, open_trade, levels, annotations)
    st.iframe(html(panes, title, layout, focus=focus), height=height(panes, layout))
