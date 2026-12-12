"""One chart per timeframe (longest first), stacked vertically or side by side, with crosshairs synced by date.

Built directly on TradingView's Lightweight Charts (the copy bundled with lightweight-charts-python), because
all charts must live in one page to share the pointer."""
from __future__ import annotations

import json
from pathlib import Path

import lightweight_charts
import pandas as pd
import streamlit as st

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
        panes.append(pane)
    daily = _pane("1D", "Daily", frame, strategy.overlays, strategy.panel, 12, strategy.rsi_panel)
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
