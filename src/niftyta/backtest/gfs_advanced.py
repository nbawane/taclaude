"""Advanced GFS (daily RSI takes support at 60) and an exit comparison for GFS entries, with no reward-to-risk filter.

Advanced entry (as defined with the user, 2026-12-13; sources in docs/research/gfs_related_videos.md):
- monthly and weekly RSI (last completed candles) above 60
- daily RSI was at or above 63, then dips: the pullback's lowest daily RSI is between 57 and 63 and it never closes
  below 57
- signal: the first green candle with daily RSI higher than the day before, during that pullback
Value entry (basic GFS, the lesson video): daily pullback to about 40 that holds, then the same kind of candle
(gfs_video.setups(...).signal, without the 1:3 filter).

Both: buy stop above the signal candle's high, live for 2 days, cancelled if the signal candle's low breaks first;
first stop below the signal candle's low. Each signal is traded on its own, so the exits can be compared on exactly
the same entries.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from .costs import buy_cost_rate, load_costs, sell_cost_rate
from .engine import Result
from .gfs_video import setups

ADV = {"top": 63.0, "low": 57.0, "htf": 60.0}
_VALUE = yaml.safe_load(open(Path(__file__).resolve().parents[3] / "config" / "strategies.yaml"))["gfs_video"]
EXITS = {
    "trail_3": "stop under the lowest low of the last 3 candles (video)",
    "trail_5": "stop under the lowest low of the last 5 candles (video)",
    "rsi_55": "daily RSI closes below 55",
    "rsi_40": "daily RSI closes below 40",
    "weekly_60": "weekly RSI (last completed) below 60",
    "target_2R": "fixed target at 2x the risk",
}
LOCKS = {
    "lock2R_weekly_60": "weekly RSI below 60, and the stop moves to the entry price once the trade is +2R",
    "lock2R_rsi_55": "daily RSI below 55, and the stop moves to the entry price once the trade is +2R",
    "trail3_after_1R": "first stop until the trade is +1R, then the 3-candle trail",
}


def advanced_signals(rsi: np.ndarray, o: np.ndarray, c: np.ndarray, htf_ok: np.ndarray,
                     top: float = ADV["top"], low: float = ADV["low"]) -> np.ndarray:
    """True on the first green candle with RSI turning up in a pullback from `top` whose lowest RSI is in
    [low, top) and that never closed below `low`. One signal per pullback."""
    return advanced_state(rsi, o, c, htf_ok, top, low)[0]


def advanced_state(rsi: np.ndarray, o: np.ndarray, c: np.ndarray, htf_ok: np.ndarray,
                   top: float = ADV["top"], low: float = ADV["low"]):
    """(signal, pullback low so far): the low is the lowest daily RSI since the last close at or above `top`
    (NaN outside a pullback, or once it broke below `low`), as known at each day's close."""
    n = len(rsi)
    sig = np.zeros(n, bool)
    low_now = np.full(n, np.nan)
    start, lowest, used = None, np.inf, False
    for t in range(1, n):
        r = rsi[t]
        if np.isnan(r):
            continue
        # the turn: a green candle with RSI up after the pullback held [low, top); it may itself close above top
        if start is not None and not used and low <= lowest < top and htf_ok[t] and c[t] > o[t] and r > rsi[t - 1]:
            sig[t], used = True, True
        if r >= top:
            start, lowest, used = t, np.inf, False
            continue
        if start is None:
            continue
        lowest = min(lowest, r)
        low_now[t] = lowest
        if lowest < low:
            start = None                       # broke below 57: not a hold of 60
    return sig, low_now


def _fill(i: int, o, h, l, valid: int = 2):
    """(fill day, price) for a buy stop above candle i's high, or (None, reason)."""
    trigger, floor = h[i], l[i]
    for k in range(i + 1, min(i + 1 + valid, len(o))):
        if o[k] >= trigger:
            return k, o[k]
        if l[k] <= floor:
            return None, "cancelled: low broke first"
        if h[k] >= trigger:
            return k, trigger
    return None, "not filled"


def _exit(kind: str, e: int, px: float, sl: float, o, h, l, c, rsi, week):
    """(exit day, price, reason) or None if still open at the end of the data."""
    risk = px - sl
    stop, sell_next = sl, None
    n = len(o)
    lock = kind.startswith("lock2R_")
    base = kind.replace("lock2R_", "")
    trail_on = kind.startswith("trail_")
    for k in range(e + 1, n):
        if sell_next:
            return k, o[k], sell_next
        if kind == "trail3_after_1R" and not trail_on and h[k - 1] >= px + risk:
            trail_on = True                                   # +1R reached by yesterday: start trailing
        if trail_on:
            m = 3 if kind == "trail3_after_1R" else int(kind.split("_")[1])
            stop = max(stop, l[max(e, k - m):k].min())       # lows of the last m completed candles
        if lock and h[k - 1] >= px + 2 * risk:
            stop = max(stop, px)                              # +2R reached: the stop moves to the entry price
        if o[k] <= stop:
            return k, o[k], "stop (gap)" if stop == sl else "trailing stop (gap)"
        if l[k] <= stop:
            return k, stop, "stop" if stop == sl else "trailing stop"
        if kind == "target_2R" and h[k] >= px + 2 * risk:
            return k, max(o[k], px + 2 * risk), "target 2R"
        if base == "rsi_55" and rsi[k] < 55:
            sell_next = "daily RSI below 55"
        elif base == "rsi_40" and rsi[k] < 40:
            sell_next = "daily RSI below 40"
        elif base == "weekly_60" and not np.isnan(week[k]) and week[k] < 60:
            sell_next = "weekly RSI below 60"
    return None


def trades(daily: pd.DataFrame, symbol: str = "", costs: dict | None = None) -> pd.DataFrame:
    """Every value (40) and advanced (60) signal, traded with every exit. One row per signal and exit."""
    d = daily.dropna(subset=["open", "high", "low", "close"])
    s = setups(d, _VALUE)
    o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    htf_ok = (s.rsi_month > ADV["htf"]) & (s.rsi_week > ADV["htf"])
    entries = {"value_40": s.signal, "advanced_60": advanced_signals(s.rsi_day, o, c, htf_ok)}
    cst = costs or load_costs()
    buy_r, sell_r, slip = buy_cost_rate(cst), sell_cost_rate(cst), cst["slippage_per_side"]
    dates, rows = d.index, []
    for name, sig in entries.items():
        for i in np.flatnonzero(sig):
            e, px = _fill(i, o, h, l)
            base = {"symbol": symbol, "entry_type": name, "signal_date": dates[i], "rsi_day": round(s.rsi_day[i], 1),
                    "rsi_week": round(s.rsi_week[i], 1), "rsi_month": round(s.rsi_month[i], 1)}
            if e is None:
                rows.append({**base, "exit_kind": "", "status": px})
                continue
            sl = l[i]
            if px - sl <= 0:
                continue
            for kind in EXITS:
                out = _exit(kind, e, px, sl, o, h, l, c, s.rsi_day, s.rsi_week)
                if out is None:
                    rows.append({**base, "exit_kind": kind, "status": "open at the end of the data"})
                    continue
                x, xp, why = out
                paid, got = px * (1 + slip) * (1 + buy_r), xp * (1 - slip) * (1 - sell_r)
                rows.append({**base, "exit_kind": kind, "status": "closed", "entry_date": dates[e],
                             "entry": round(px, 2), "stop": round(sl, 2), "exit_date": dates[x],
                             "exit": round(xp, 2), "reason": why, "R": (xp - px) / (px - sl),
                             "return": got / paid - 1, "days": int(x - e)})
    return pd.DataFrame(rows)


def summary(t: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    x = t[t["status"] == "closed"]
    g = x.groupby(by, observed=True)

    def pf(r):
        win, loss = r[r > 0].sum(), -r[r < 0].sum()
        return win / loss if loss else np.nan
    out = pd.DataFrame({"trades": g.size(), "win_rate": g["return"].apply(lambda r: (r > 0).mean()),
                        "avg_R": g["R"].mean(), "median_R": g["R"].median(), "avg_return": g["return"].mean(),
                        "median_return": g["return"].median(), "profit_factor": g["return"].apply(pf),
                        "avg_days": g["days"].mean(), "best_R": g["R"].max()})
    return out


def simulate(daily: pd.DataFrame, value: np.ndarray, advanced: np.ndarray, rsi: np.ndarray, week: np.ndarray,
             exit_kind: str = "weekly_60", costs: dict | None = None, initial_cash: float = 100_000.0,
             valid: int = 2, stop_pct: float = 0.0, labels: tuple = ("value 40", "advanced 60"),
             stops: np.ndarray | None = None, buy_at: np.ndarray | None = None,
             max_risk: float = 0.0) -> Result:
    """One position at a time, all capital, for the tester. Signals from either entry (value or advanced): buy stop
    above the signal candle (live `valid` days, cancelled if its low breaks first), first stop below its low, then
    the chosen exit (EXITS). Close-based exits sell at the next open. stop_pct > 0: the first stop is that share
    below the fill price instead of the candle low (the order is still cancelled if the candle low breaks first).
    labels: the setup names for value / advanced signals (a GFS variant passes its own name). stops: an optional
    first stop per signal day (e.g. a VCP's last contraction low) instead of the candle low. buy_at: an optional buy-stop
    level per signal day (e.g. a VCP pivot) instead of the candle high. max_risk > 0: skip a fill whose first stop is
    more than this share below the fill price (Minervini's 10% maximum)."""
    c_ = costs or load_costs()
    buy_r, sell_r, slip = buy_cost_rate(c_), sell_cost_rate(c_), c_["slippage_per_side"]
    dp = c_.get("dp_charge_per_sell_inr", 0.0)
    d = daily.dropna(subset=["open", "high", "low", "close"])
    o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    dates, n = d.index, len(d)
    cash, pos, pending, trades, outcome = initial_cash, None, None, [], {}
    equity, held, sell_next = np.empty(n), 0, None
    trail = int(exit_kind.split("_")[1]) if exit_kind.startswith("trail_") else 0
    sma150 = pd.Series(c).rolling(150).mean().to_numpy()
    sma50 = pd.Series(c).rolling(50).mean().to_numpy()

    def sell(k: int, raw: float, reason: str) -> None:
        nonlocal cash, pos
        px = raw * (1 - slip)
        gross = pos["shares"] * px
        fee = gross * sell_r + dp
        cash += gross - fee
        pnl = gross - fee - pos["gross"] - pos["fee"]
        trades.append({"entry_date": pos["date"], "exit_date": dates[k], "shares": pos["shares"],
                       "entry_price": pos["px"], "exit_price": px, "pnl": pnl,
                       "return": pnl / (pos["gross"] + pos["fee"]),
                       "R": pnl / (pos["risk"] * pos["shares"]) if pos["risk"] > 0 else np.nan,
                       "costs": pos["fee"] + fee, "reason": reason, "stop": pos["sl0"],
                       "target": pos["target"], "setup": pos["setup"], "signal_date": dates[pos["day"]]})
        pos = None

    for k in range(n):
        if pos is not None and sell_next:
            sell(k, o[k], sell_next)
        sell_next = None
        if pos is None and pending is not None and pending["first"] <= k <= pending["expires"]:
            fill = None
            if o[k] >= pending["stop"]:
                fill = o[k]
            elif l[k] <= pending["sl"]:
                outcome[pending["day"]] = "not filled: low broke first"
                pending = None
            elif h[k] >= pending["stop"]:
                fill = pending["stop"]
            if fill is not None:
                px = fill * (1 + slip)
                shares = int(np.floor(cash / (1 + buy_r) / px))
                outcome[pending["day"]] = "traded" if shares > 0 else "not filled: no cash"
                sl0 = px * (1 - stop_pct) if stop_pct > 0 else pending["sl"]
                if max_risk > 0 and (px - sl0) / px > max_risk:
                    outcome[pending["day"]] = "not filled: risk above the maximum"
                elif shares > 0 and px > sl0:
                    gross = shares * px
                    fee = gross * buy_r
                    cash -= gross + fee
                    risk = px - sl0
                    pos = {"date": dates[k], "px": px, "shares": shares, "gross": gross, "fee": fee,
                           "sl": sl0, "sl0": sl0, "risk": risk, "day": pending["day"],
                           "setup": pending["setup"], "k0": k,
                           "target": px + 2 * risk if exit_kind == "target_2R" else np.nan}
                pending = None
            elif pending is not None and k >= pending["expires"]:
                outcome[pending["day"]] = "not filled: price never reached the buy stop"
                pending = None
        if pos is not None and k > pos["k0"]:
            if trail:
                pos["sl"] = max(pos["sl"], l[max(pos["k0"], k - trail):k].min())
            why = "stop" if pos["sl"] == pos["sl0"] else "trailing stop"
            if o[k] <= pos["sl"]:
                sell(k, o[k], why + " (gap)")
            elif l[k] <= pos["sl"]:
                sell(k, pos["sl"], why)
            elif exit_kind == "target_2R" and h[k] >= pos["target"]:
                sell(k, max(o[k], pos["target"]), "target 2R")
        if pos is not None:
            if exit_kind == "rsi_55" and rsi[k] < 55:
                sell_next = "daily RSI closed below 55"
            elif exit_kind == "rsi_40" and rsi[k] < 40:
                sell_next = "daily RSI closed below 40"
            elif exit_kind == "weekly_60" and not np.isnan(week[k]) and week[k] < 60:
                sell_next = "weekly RSI below 60"
            elif exit_kind == "sma150_close" and not np.isnan(sma150[k]) and c[k] < sma150[k]:
                sell_next = "closed below the 150-day SMA"
            elif exit_kind == "sma50_close" and not np.isnan(sma50[k]) and c[k] < sma50[k]:
                sell_next = "closed below the 50-day SMA"
        if value[k] or advanced[k]:
            if pos is not None:
                outcome[k] = "skipped: already in a trade"
            elif pending is not None:
                outcome[k] = "skipped: earlier order still live"
            else:
                sl_k = stops[k] if stops is not None and not np.isnan(stops[k]) else l[k]
                bs = buy_at[k] if buy_at is not None and not np.isnan(buy_at[k]) else h[k]
                pending = {"first": k + 1, "expires": k + valid, "stop": bs, "sl": sl_k, "day": k,
                           "setup": labels[0] if value[k] else labels[1]}
        equity[k] = cash + (pos["shares"] * c[k] if pos is not None else 0.0)
        held += pos is not None
    if pending is not None:
        outcome[pending["day"]] = "order still live at the end of the data"
    signals = [{"date": dates[k], "setup": labels[0] if value[k] else labels[1],
                "status": outcome.get(k, "not checked")} for k in np.flatnonzero(value | advanced)]
    open_now = [] if pos is None else [{"entry_date": pos["date"], "entry_price": pos["px"], "shares": pos["shares"],
                                        "stop": pos["sl"], "target": pos["target"], "value": pos["shares"] * c[-1]}]
    return Result(equity=pd.Series(equity, index=dates, name="equity"), trades=pd.DataFrame(trades),
                  exposure=held / n if n else 0.0, open_at_end=pos is not None, open_positions=open_now,
                  signals=signals)


def cross_40_signals(rsi: np.ndarray, o: np.ndarray, c: np.ndarray, htf_ok: np.ndarray, level: float = 40.0,
                     floor: float = 38.0, reset: float = 60.0) -> np.ndarray:
    """Value buy by the 40 cross: in a pullback from `reset`, daily RSI closes below `level` (never below `floor`)
    and then closes back above `level` on a green candle. Added with the user on 2026-12-13 (Nifty Bank, May 2019)."""
    n = len(rsi)
    sig = np.zeros(n, bool)
    lowest, active = np.inf, False
    for t in range(1, n):
        r = rsi[t]
        if np.isnan(r):
            continue
        if r >= reset:
            lowest, active = np.inf, True
            continue
        if not active:
            continue
        if rsi[t - 1] < level <= r and floor <= lowest and c[t] > o[t] and htf_ok[t]:
            sig[t] = True
        lowest = min(lowest, r)
        if lowest < floor:
            active = False                         # went below 38: the pullback has failed
    return sig


def breakout_signals(rsi: np.ndarray, o: np.ndarray, c: np.ndarray, htf_ok: np.ndarray, level: float = 60.0):
    """The user's breakout entry (journal trades 5 and 8): the first day monthly, weekly and daily RSI are all above
    `level` after a day when they were not, on a green candle (the background turns green)."""
    on = htf_ok & (rsi >= level)
    return on & ~np.r_[False, on[:-1]] & (c > o)


def variant_trades(daily: pd.DataFrame, symbol: str, v: dict, exits: tuple, costs: dict | None = None) -> pd.DataFrame:
    """Every value, advanced and breakout signal traded on its own with each exit, under a rule variant:
    v = {"support": 40 or 38, "cross": bool (40-cross value buy), "on_close": bool (Friday fix)}."""
    d = daily.dropna(subset=["open", "high", "low", "close"])
    s = setups(d, {**_VALUE, "support": v.get("support", 40), "htf_on_close": v.get("on_close", False)})
    o, h, l, c = (d[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    htf_ok = (s.rsi_month > ADV["htf"]) & (s.rsi_week > ADV["htf"])
    value = s.signal | (cross_40_signals(s.rsi_day, o, c, htf_ok) if v.get("cross") else False)
    entries = {"value_40": value, "advanced_60": advanced_signals(s.rsi_day, o, c, htf_ok),
               "breakout": breakout_signals(s.rsi_day, o, c, htf_ok)}
    cst = costs or load_costs()
    buy_r, sell_r, slip = buy_cost_rate(cst), sell_cost_rate(cst), cst["slippage_per_side"]
    dates, rows = d.index, []
    for name, sig in entries.items():
        for i in np.flatnonzero(sig):
            e, px = _fill(i, o, h, l)
            if e is None or px - l[i] <= 0:
                rows.append({"symbol": symbol, "entry_type": name, "signal_date": dates[i], "exit_kind": "",
                             "status": "not filled"})
                continue
            for kind in exits:
                out = _exit(kind, e, px, l[i], o, h, l, c, s.rsi_day, s.rsi_week)
                if out is None:
                    continue
                x, xp, why = out
                paid, got = px * (1 + slip) * (1 + buy_r), xp * (1 - slip) * (1 - sell_r)
                rows.append({"symbol": symbol, "entry_type": name, "signal_date": dates[i], "exit_kind": kind,
                             "status": "closed", "entry_date": dates[e], "entry": round(px, 2),
                             "stop": round(l[i], 2), "exit_date": dates[x], "exit": round(xp, 2), "why": why,
                             "R": (xp - px) / (px - l[i]), "return": got / paid - 1, "days": int(x - e)})
    return pd.DataFrame(rows)
