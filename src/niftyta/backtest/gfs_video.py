"""GFS (Grandfather, Father, Son) as taught in the video lesson. Spec (source of truth):
docs/strategies/gfs_spec.md. The earlier spec is parked in docs/strategies/parked/ and backtest/gfs.py.

Long only. Monthly and weekly RSI above 60; daily RSI falls back to 40 and holds there; buy above the first green
candle at the turn, stop below it, target the swing high; skip trades with less than 1:3 reward to risk; once daily
RSI closes above 60, trail the stop under the last few candles.

Lookahead rules: monthly and weekly RSI come from the last completed candle before the day, or with
`htf_reading: live` (Malkan's way, the default since 2026-12-26) from the candle still forming as it stood at that
day's close; every decision is made at a day's close and fills on a later day."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .costs import buy_cost_rate, load_costs, sell_cost_rate
from .engine import Result
from .gfs import closed_bars, last_closed_value, rsi_series

DEFAULTS = {"rsi_period": 14, "htf_rsi_min": 60, "support": 40, "near_support": 45, "reset_rsi": 60,
            "lookback": 60, "alert_valid_bars": 2, "min_rr": 3.0, "trail_bars": 3}


def on_close_value(htf: pd.Series, son_dates: pd.DatetimeIndex, rule: str) -> np.ndarray:
    """Like last_closed_value, but a week or month counts from its own last trading day's close (a Friday, or the
    last session of the month), since it is complete at that close. Option `htf_on_close` (off by default)."""
    from ..data.timeframes import RULES
    last = pd.Series(son_dates, index=son_dates).resample(RULES[rule], label="right", closed="right").max()
    known = pd.Series(htf.to_numpy(), index=last.reindex(htf.index).to_numpy()).dropna()
    known = known[~known.index.isna()].sort_index()
    pos = np.searchsorted(known.index.values, son_dates.values, side="right") - 1
    out = np.full(len(son_dates), np.nan)
    ok = pos >= 0
    out[ok] = known.to_numpy()[pos[ok]]
    return out


def live_value(daily: pd.DataFrame, son_dates: pd.DatetimeIndex, rule: str, period: int) -> np.ndarray:
    """Malkan's live reading: for each day, the RSI of the week or month still forming, with that day's close as
    its latest close (as a live chart shows it at that close). Option `htf_reading: live`."""
    import talib
    from ..reporting.replay import ROLL
    close = daily["close"].dropna()
    label = close.index + ROLL[rule]
    finals = close.groupby(label).last()                      # each period's last close (the final one once done)
    k = finals.index.get_indexer(label)
    base = finals.to_numpy(float)
    out = pd.Series(np.nan, index=close.index)
    vals = np.full(len(close), np.nan)
    cl = close.to_numpy(float)
    for i in range(len(close)):
        if k[i] < period:
            continue
        arr = base[:k[i] + 1].copy()
        arr[-1] = cl[i]
        vals[i] = talib.RSI(arr, timeperiod=period)[-1]
    out[:] = vals
    return out.reindex(son_dates).to_numpy()


def _bars(daily: pd.DataFrame) -> pd.DataFrame:
    """Accept plain open/high/low/close/volume bars."""
    extra = {k: v for k, v in (("adj_close", daily["close"]), ("deliv_qty", np.nan)) if k not in daily}
    return daily.assign(**extra) if extra else daily


@dataclass
class Setup:
    """Per daily bar. `alert` marks a signal candle that passed every rule, including the 1:3 check."""
    rsi_day: np.ndarray
    rsi_week: np.ndarray
    rsi_month: np.ndarray
    signal: np.ndarray        # first green candle turning up from a pullback that held 40
    alert: np.ndarray         # signal with reward to risk at least min_rr
    target: np.ndarray        # swing high of the pullback (NaN where no signal)
    rr: np.ndarray            # planned reward to risk at the signal candle
    # for the charts: what was true on each day (all known at that day's close)
    htf_ok: np.ndarray = field(default=None)        # monthly and weekly RSI above the minimum
    holding: np.ndarray = field(default=None)       # in a pullback from 60 that has dipped near 40 and held it
    pullback_low: np.ndarray = field(default=None)  # lowest daily RSI so far in the current pullback (NaN if none)
    trigger: np.ndarray = field(default=None)       # green candle with daily RSI turning up
    low_mark: np.ndarray = field(default=None)      # the RSI low of a pullback that produced a signal
    realert: np.ndarray = field(default=None)       # signal that is a re-alert (an earlier one in the pullback failed)


def failed_on(o: np.ndarray, h: np.ndarray, l: np.ndarray, s: int, t: int, valid: int) -> int | None:
    """The day the order from signal candle s died before day t, or None if it is still alive (or the trade still
    open). Same order rules as simulate(): a buy stop above h[s] for `valid` days, cancelled if l[s] breaks first;
    once filled, the stop at l[s]. Dies = low broke l[s] (cancelled or stopped out), or expired unfilled."""
    filled = False
    for k in range(s + 1, t):
        if not filled and k <= s + valid:
            if o[k] >= h[s]:
                filled = True
            elif l[k] <= l[s]:
                return k                                      # cancelled: the low broke first
            elif h[k] >= h[s]:
                filled = True
        if filled and l[k] <= l[s]:
            return k                                          # stopped out
        if not filled and k >= s + valid:
            return k                                          # expired unfilled
    return None


def setups(daily: pd.DataFrame, cfg: dict | None = None) -> Setup:
    cfg = {**DEFAULTS, **(cfg or {})}
    daily = _bars(daily)
    day = closed_bars(daily, "1D")
    p = cfg["rsi_period"]
    rsi = rsi_series(day, p).to_numpy()
    if cfg.get("htf_reading", "completed") == "live":
        month, week = (live_value(day, day.index, r, p) for r in ("1M", "1W"))
    else:
        htf = on_close_value if cfg.get("htf_on_close") else (lambda s_, idx, rule: last_closed_value(s_, idx))
        month = htf(rsi_series(closed_bars(daily, "1M"), p), day.index, "1M")
        week = htf(rsi_series(closed_bars(daily, "1W"), p), day.index, "1W")
    o, h, l, c = (day[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    n = len(day)
    signal, alert = np.zeros(n, bool), np.zeros(n, bool)
    target, rr = np.full(n, np.nan), np.full(n, np.nan)
    with np.errstate(invalid="ignore"):
        htf_ok = (month > cfg["htf_rsi_min"]) & (week > cfg["htf_rsi_min"])
        rising = np.r_[False, rsi[1:] > rsi[:-1]]
    trigger = (c > o) & rising
    holding, pullback_low, low_mark = np.zeros(n, bool), np.full(n, np.nan), np.zeros(n, bool)
    last_reset, run_min = None, np.inf       # same pullback definition as the signal rule below
    for t in range(n):
        if last_reset is not None and t - last_reset <= cfg["lookback"] and not np.isnan(rsi[t]):
            run_min = min(run_min, rsi[t])
            pullback_low[t] = run_min
            holding[t] = cfg["support"] <= run_min <= cfg["near_support"]
        if not np.isnan(rsi[t]) and rsi[t] >= cfg["reset_rsi"]:
            last_reset, run_min = t, np.inf

    realert = np.zeros(n, bool)
    again = cfg.get("realert", False) in (True, "on")
    used_start, last_sig = -1, -1         # one signal per pullback, unless re-alerts are on
    for t in range(1, n):
        if np.isnan(rsi[t]) or np.isnan(rsi[t - 1]):
            continue
        if not (month[t] > cfg["htf_rsi_min"] and week[t] > cfg["htf_rsi_min"]):
            continue
        if not (c[t] > o[t] and rsi[t] > rsi[t - 1]):          # green candle, RSI turning up
            continue
        # the pullback began on the last day daily RSI closed at or above 60
        start = next((k for k in range(t - 1, max(-1, t - cfg["lookback"] - 1), -1)
                      if rsi[k] >= cfg["reset_rsi"]), None)
        if start is None:
            continue
        repeat = start == used_start
        if repeat:                        # re-alert: the earlier order in this pullback must have died first
            died = failed_on(o, h, l, last_sig, t, cfg["alert_valid_bars"]) if again else None
            if died is None:
                continue
        window = rsi[start + 1:t + 1]
        if window.min() < cfg["support"] or window.min() > cfg["near_support"]:
            continue                      # went below 40, or never came near it
        low_at = start + 1 + int(window.argmin())
        low_mark[low_at] = True
        if not repeat:
            greens = [k for k in range(low_at, t) if c[k] > o[k] and rsi[k] > rsi[k - 1]]
            if greens:                    # not the first green candle at the turn
                continue
        signal[t], realert[t] = True, repeat
        used_start, last_sig = start, t
        target[t] = h[start:t + 1].max()
        risk = h[t] - l[t]
        rr[t] = (target[t] - h[t]) / risk if risk > 0 else np.nan
        alert[t] = bool(rr[t] >= cfg["min_rr"])
    return Setup(rsi, week, month, signal, alert, target, rr, htf_ok, holding, pullback_low, trigger, low_mark,
                 realert)


def simulate(daily: pd.DataFrame, setup: Setup, cfg: dict | None = None, costs: dict | None = None,
             initial_cash: float = 100_000.0) -> Result:
    """One position at a time, all capital. Buy stop above the alert candle (live for 2 days, cancelled if its low
    breaks first). Exit: stop below the alert candle; target at the swing high until daily RSI closes at or above
    60, after which the target is dropped and the stop trails under the lowest low of the last `trail_bars` days."""
    cfg = {**DEFAULTS, **(cfg or {})}
    c_ = costs or load_costs()
    buy_r, sell_r, slip = buy_cost_rate(c_), sell_cost_rate(c_), c_["slippage_per_side"]
    dp = c_.get("dp_charge_per_sell_inr", 0.0)
    day = closed_bars(_bars(daily), "1D")
    o, h, l, c = (day[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    dates, n, rsi = day.index, len(day), setup.rsi_day

    no_target = cfg.get("video_target", "target") == "trail_1r"   # no target: 3-candle trail from +1R
    keep = cfg.get("keep_order", False) in (True, "on")   # low breaks before entry: keep the order, stop to the new low
    cash, pos, pending, trades = initial_cash, None, None, []
    outcome: dict[int, str] = {}           # signal day -> what happened to it
    equity, held = np.empty(n), 0

    def exit_(k: int, px_raw: float, reason: str) -> None:
        nonlocal cash, pos
        px = px_raw * (1 - slip)
        gross = pos["shares"] * px
        fee = gross * sell_r + dp
        cash += gross - fee
        pnl = gross - fee - pos["gross"] - pos["fee"]
        trades.append({"entry_date": pos["date"], "exit_date": dates[k], "shares": pos["shares"],
                       "entry_price": pos["px"], "exit_price": px, "pnl": pnl,
                       "return": pnl / (pos["gross"] + pos["fee"]),
                       "R": pnl / (pos["risk"] * pos["shares"]) if pos["risk"] > 0 else np.nan,
                       "costs": pos["fee"] + fee, "reason": reason, "stop": pos["stop0"], "target": pos["target"],
                       "planned_rr": pos["rr"], "signal_date": dates[pos["signal_day"]]})
        pos = None

    for k in range(n):
        # entry from a live buy stop
        if pos is None and pending is not None and pending["first"] <= k <= pending["expires"]:
            fill = None
            if o[k] >= pending["stop"]:
                fill = o[k]                              # opened above the buy stop
            elif l[k] <= pending["sl"] and keep:
                pending["sl"] = l[k]                     # keep the order: the stop moves to the new low
                if not np.isnan(rsi[k]) and rsi[k] < cfg["support"]:
                    outcome[pending["day"]] = "not filled: RSI broke the support"
                    pending = None
                elif h[k] >= pending["stop"]:
                    fill = pending["stop"]               # dipped and recovered the same day: filled
            elif l[k] <= pending["sl"]:
                outcome[pending["day"]] = "not filled: low broke first"
                pending = None                           # signal candle's low broke first: cancel
            elif h[k] >= pending["stop"]:
                fill = pending["stop"]
            if fill is not None:
                px = fill * (1 + slip)
                shares = int(np.floor(cash / (1 + buy_r) / px))
                outcome[pending["day"]] = "traded" if shares > 0 else "not filled: no cash"
                if shares > 0:
                    gross = shares * px
                    fee = gross * buy_r
                    cash -= gross + fee
                    pos = {"date": dates[k], "px": px, "shares": shares, "gross": gross, "fee": fee,
                           "sl": pending["sl"], "stop0": pending["sl"], "target": pending["target"],
                           "risk": px - pending["sl"], "rr": pending["rr"], "trail": False,
                           "signal_day": pending["day"]}
                pending = None
            elif pending is not None and k >= pending["expires"]:
                outcome[pending["day"]] = "not filled: price never reached the buy stop"
                pending = None

        # exits during the day: stop first if stop and target are both touched
        if pos is not None:
            reason = "trailing stop" if pos["trail"] else "stop"
            if o[k] <= pos["sl"]:
                exit_(k, o[k], "gap " + reason)
            elif l[k] <= pos["sl"]:
                exit_(k, pos["sl"], reason)
            elif not pos["trail"] and not no_target and o[k] >= pos["target"]:
                exit_(k, o[k], "gap target")
            elif not pos["trail"] and not no_target and h[k] >= pos["target"]:
                exit_(k, pos["target"], "target (swing high)")

        # decisions at the close, used from the next day
        if pos is not None:
            if no_target:
                if not pos["trail"] and h[k] >= pos["px"] + pos["risk"]:
                    pos["trail"] = True                  # reached +1R: start trailing
            elif not pos["trail"] and not np.isnan(rsi[k]) and rsi[k] >= cfg["reset_rsi"]:
                pos["trail"] = True                      # crossed 60: let it run
            if pos["trail"] and k + 1 >= cfg["trail_bars"]:
                pos["sl"] = max(pos["sl"], l[k + 1 - cfg["trail_bars"]:k + 1].min())
        if setup.signal[k] and not setup.alert[k]:
            outcome[k] = f"skipped: reward 1:{setup.rr[k]:.1f} below 1:{cfg['min_rr']:g}"
        elif setup.alert[k] and (pos is not None or pending is not None):
            outcome[k] = "skipped: already in a trade" if pos is not None else "skipped: earlier order still live"
        elif pos is None and pending is None and setup.alert[k]:
            pending = {"first": k + 1, "expires": k + cfg["alert_valid_bars"], "stop": h[k], "sl": l[k],
                       "target": setup.target[k], "rr": setup.rr[k], "day": k}

        equity[k] = cash + (pos["shares"] * c[k] if pos is not None else 0.0)
        held += pos is not None

    if pending is not None:
        outcome[pending["day"]] = "order still live at the end of the data"
    signals = [{"date": dates[k], "status": outcome.get(k, "not checked"), "rr": setup.rr[k],
                "target": setup.target[k]} for k in np.flatnonzero(setup.signal)]
    open_now = [] if pos is None else [{"entry_date": pos["date"], "entry_price": pos["px"], "shares": pos["shares"],
                                        "stop": pos["sl"], "target": None if pos["trail"] else pos["target"],
                                        "value": pos["shares"] * c[-1]}]
    return Result(equity=pd.Series(equity, index=dates, name="equity"), trades=pd.DataFrame(trades),
                  exposure=held / n if n else 0.0, open_at_end=pos is not None, open_positions=open_now,
                  signals=signals)


def advanced_setups(o: np.ndarray, h: np.ndarray, l: np.ndarray, c: np.ndarray, rsi: np.ndarray,
                    htf_ok: np.ndarray, cfg: dict | None = None, top: float = 63.0, low: float = 57.0,
                    turn: str = "green") -> dict:
    """Advanced GFS (daily RSI dips from `top` and holds [low, top)) with the same entry, re-alert and reward rules as
    the value buy. Target for the reward check = the highest high since the dip began; if the alert candle is at or
    above it, the next older high above; none at all (a new high) -> a new-high trade, taken if the risk is at most
    `new_high_risk` of the price. Returns arrays signal, alert, target, rr, realert.
    `turn` is what counts as the turn candle (daily RSI must be up in every case): "green" = close above its open
    (the playbook), "up" = close above the previous close, "any" = any colour."""
    cfg = {**DEFAULTS, **(cfg or {})}
    again = cfg.get("realert", False) in (True, "on")
    cap = cfg.get("new_high_risk", 0.05)
    n = len(rsi)
    signal, alert, realert = np.zeros(n, bool), np.zeros(n, bool), np.zeros(n, bool)
    target, rr = np.full(n, np.nan), np.full(n, np.nan)
    start, lowest, last_sig = None, np.inf, -1
    for t in range(1, n):
        r = rsi[t]
        if np.isnan(r):
            continue
        colour = {"green": c[t] > o[t], "up": c[t] > c[t - 1], "any": True}[turn]
        if (start is not None and low <= lowest < top and htf_ok[t] and colour and not np.isnan(rsi[t - 1])
                and r > rsi[t - 1]):
            repeat = last_sig > start
            if not repeat or (again and failed_on(o, h, l, last_sig, t, cfg["alert_valid_bars"]) is not None):
                signal[t], realert[t], last_sig = True, repeat, t
                risk = h[t] - l[t]
                tgt = h[start:t + 1].max()
                if tgt <= h[t]:
                    above = h[:t][h[:t] > h[t]]
                    tgt = above[-1] if len(above) else np.nan        # the most recent older high above
                target[t] = tgt
                if risk > 0 and np.isnan(tgt):
                    alert[t] = risk / h[t] <= cap                     # new high: no target, risk cap
                elif risk > 0:
                    rr[t] = (tgt - h[t]) / risk
                    alert[t] = rr[t] >= cfg["min_rr"]
        if r >= top:
            start, lowest = t, np.inf
            continue
        if start is None:
            continue
        lowest = min(lowest, r)
        if lowest < low:
            start = None
    return {"signal": signal, "alert": alert, "target": target, "rr": rr, "realert": realert}


# ---------- GFS variants (research rounds 5-9, docs/research/strategy_lab.md) ----------
# Every variant needs a confirmation candle (green, daily RSI up) after a daily RSI pullback from 60, and buys above
# it. They differ in the monthly/weekly condition and how deep the daily pullback may go.
LITERAL = {"support": 40, "near_support": 45, "realert": False, "min_rr": 3.0}     # Malkan as stated in the video
VARIANTS = {
    "gfs40":     "GFS 40 (ours): M & W > 60, dip 38-43, re-alerts, reward >= 2.5",
    "gfs40_lit": "GFS 40 (Malkan): M & W > 60, dip 40-45, reward >= 1:3",
    "gfs50":     "GFS 50: M & W > 60, dip holds 50 (low 50-55)",
    "gfs50_any": "GFS 50 wide: M & W > 60, dip holds 50 (low 50-60)",
    "gfs60":     "GFS 60 (ours): M & W > 60, dip 57-63, reward >= 2.5",
    "gfs60_any": "GFS 60 every signal: M & W > 60, dip 57-63, no reward check",
    "gfs60_lit": "GFS 60 (Malkan numbers): dip 57-63, reward >= 1:3",
    "gfs_4060":  "GFS 40-60 one rule: M & W > 60, dip holds 40 anywhere (40-60)",
    "gfsm_40":   "Monthly GFS: M >= 60, W > 40, dip 40-45",
    "gfsm_any":  "Monthly GFS wide: M >= 60, W > 40, dip 40-60",
}


def variant_signals(daily: pd.DataFrame, cfg: dict | None = None,
                    names: tuple | None = None) -> tuple[dict[str, tuple[np.ndarray, np.ndarray]], Setup]:
    """{variant: (signal bool array, swing-high target array)} for every GFS variant (or only `names`), and the
    base Setup (live monthly/weekly RSI, ours GFS 40). Shared by the Strategy tester and scripts/trend_study.py."""
    cfg = {**DEFAULTS, **(cfg or {})}
    want = set(names or VARIANTS)
    d = _bars(daily)
    o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    s = setups(d, cfg)
    out = {}
    if "gfs40" in want:
        out["gfs40"] = (s.alert, s.target)
    if "gfs40_lit" in want:
        lit = setups(d, {**cfg, **LITERAL})
        out["gfs40_lit"] = (lit.alert, lit.target)
    adv = {"gfs60": ({"realert": True, "min_rr": cfg["min_rr"]}, 63.0, 57.0, "alert"),
           "gfs60_any": ({"realert": True, "min_rr": 0.0}, 63.0, 57.0, "alert"),
           "gfs60_lit": (dict(LITERAL), 63.0, 57.0, "alert"),
           "gfs50_any": ({"realert": True, "min_rr": 0.0}, 60.0, 50.0, "signal"),
           "gfs_4060": ({"realert": True, "min_rr": 0.0}, 60.0, 40.0, "signal")}
    for name, (extra, top, low, key) in adv.items():
        if name in want:
            a = advanced_setups(o, h, l, c, s.rsi_day, s.htf_ok, {**cfg, **extra}, top=top, low=low)
            out[name] = (a[key], a["target"])
    if "gfs50" in want:
        f = setups(d, {**cfg, "support": 50, "near_support": 55, "realert": True, "min_rr": 0.0})
        out["gfs50"] = (f.signal, f.target)
    if want & {"gfsm_40", "gfsm_any"}:
        w = setups(d, {**cfg, "htf_rsi_min": 40, "support": 40, "near_support": 45, "realert": True, "min_rr": 0.0})
        with np.errstate(invalid="ignore"):
            m_ok = (w.rsi_month >= 60) & (w.rsi_week > 40)
        if "gfsm_40" in want:
            out["gfsm_40"] = (w.signal & m_ok, w.target)
        if "gfsm_any" in want:
            a = advanced_setups(o, h, l, c, w.rsi_day, m_ok, {**cfg, "realert": True, "min_rr": 0.0}, top=60.0, low=40.0)
            out["gfsm_any"] = (a["signal"], a["target"])
    return out, s
