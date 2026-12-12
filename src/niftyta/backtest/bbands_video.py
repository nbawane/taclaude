"""Bollinger Band setups from the video course, with the books' rules where they differ.
Spec (source of truth): docs/strategies/bbands_spec.md. Long trades only; mirror (short) patterns are only marked.

Setups
- squeeze: after a squeeze (BandWidth at its lowest in ~6 months), the first close above the upper band with RSI
  above 60 is the alert candle. Buy stop above it, stop below it; exit on the first close back inside the band
  (or, as an option, when RSI closes below 60).
- w_bottom: outside-inside double bottom. First low below the lower band, second low within 4% of it but inside the
  band. Buy only when price closes above the peak between the lows (Bulkowski's confirmation). Stop below the
  second low; target = peak + (peak - lower low).
- dual: weekly uptrend pulling back to its middle band while the daily is at its lower band; buy above the first
  green daily candle; stop below the dip; exit when the daily closes at the upper band.

Lookahead: every condition uses data up to that day's close; weekly values come from the last completed week; orders
fill on later days. A pattern's earlier points (e.g. the W's first low) are only known when the pattern completes.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import talib

from ..data.timeframes import resample_ohlcv
from .costs import buy_cost_rate, load_costs, sell_cost_rate
from .engine import Result
from .gfs import last_closed_value

DEFAULTS = {
    "period": 20, "std": 2.0, "rsi_period": 14,
    # squeeze breakout
    "squeeze_lookback": 125,   # BandWidth at its lowest of this many days = squeeze (Bollinger: six months)
    "squeeze_recent": 20,      # ...at some point in the last N days before the breakout
    "rsi_long": 60, "rsi_short": 40,
    "volume_ratio": 0.0,       # 0 = off; 1.5 = breakout volume at least 1.5x its 50-day average (O'Neil)
    "cmf_filter": 0,           # 1 = Chaikin Money Flow (20) must be above 0 (volume confirmation, Bollinger)
    "exit_mode": "band",       # "band": first close back inside the band; "rsi": daily RSI closes below 60
    # W bottom
    "w_tolerance": 0.04,       # second low within 4% of the first (Bulkowski)
    "w_min_gap": 5, "w_max_gap": 60,   # trading days between the two lows
    # dual band
    "dual_near": 0.01,         # weekly low within 1% above the 20-week middle band (or below it)
    "dual_rising": 4,          # the weekly middle band is higher than this many weeks earlier
    "dual_dip_days": 3,        # daily low at or below the lower band within the last N days
    # orders
    "alert_valid_bars": 2,
}
SETUPS = ("squeeze", "w_bottom", "dual")


def _bars(daily: pd.DataFrame) -> pd.DataFrame:
    extra = {k: v for k, v in (("adj_close", daily["close"]), ("deliv_qty", np.nan)) if k not in daily}
    return daily.assign(**extra) if extra else daily


def bands(close: np.ndarray, period: int, std: float):
    upper, middle, lower = talib.BBANDS(close, timeperiod=period, nbdevup=std, nbdevdn=std, matype=0)
    return upper, middle, lower


@dataclass
class Setup:
    """Per daily bar. `alert` = a long setup that passed its rules (squeeze, dual: buy stop above that candle;
    w_bottom: buy at the next open). `kind` names the setup on alert days."""
    upper: np.ndarray
    middle: np.ndarray
    lower: np.ndarray
    rsi: np.ndarray
    bandwidth: np.ndarray
    squeeze_low: np.ndarray        # BandWidth at its lowest of the lookback window today
    squeeze_recent: np.ndarray     # a squeeze day within the recent window (before today)
    vol_ratio: np.ndarray
    cmf: np.ndarray
    w_upper: np.ndarray            # last completed week's bands
    w_middle: np.ndarray
    w_low: np.ndarray
    w_close: np.ndarray
    w_rising: np.ndarray
    alert: np.ndarray
    kind: np.ndarray               # object array: "squeeze" / "w_bottom" / "dual" / ""
    stop: np.ndarray
    target: np.ndarray
    events: list = field(default_factory=list)   # (day index, reveal index, kind, text, is_long)


def setups(daily: pd.DataFrame, cfg: dict | None = None, use: tuple = SETUPS) -> Setup:
    cfg = {**DEFAULTS, **(cfg or {})}
    daily = _bars(daily).dropna(subset=["open", "high", "low", "close"])
    o, h, l, c = (daily[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    v = daily["volume"].to_numpy(float)
    n = len(daily)
    up, mid, lo = bands(c, cfg["period"], cfg["std"])
    with np.errstate(invalid="ignore", divide="ignore"):
        bw = (up - lo) / mid
    rsi = talib.RSI(c, cfg["rsi_period"])
    bw_s = pd.Series(bw)
    sq_low = (bw_s <= bw_s.rolling(cfg["squeeze_lookback"], min_periods=cfg["squeeze_lookback"]).min()).to_numpy()
    sq_recent = pd.Series(sq_low).shift(1).rolling(cfg["squeeze_recent"], min_periods=1).max() \
        .fillna(0).astype(bool).to_numpy()
    avg_v = pd.Series(v).shift(1).rolling(50, min_periods=20).mean().to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        vol_ratio = v / avg_v
    cmf = _cmf(h, l, c, v, 20)

    # last completed week
    week = resample_ohlcv(daily, "1W")
    week = week[~week["partial"]]
    wu, wm, _ = bands(week["close"].to_numpy(float), cfg["period"], cfg["std"])
    wm_s = pd.Series(wm, index=week.index)
    w_rising = (wm_s > wm_s.shift(cfg["dual_rising"])).to_numpy()
    idx = daily.index
    take = lambda arr: last_closed_value(pd.Series(arr, index=week.index), idx)   # noqa: E731
    w_upper, w_middle, w_low, w_close = take(wu), take(wm), take(week["low"].to_numpy()), take(week["close"].to_numpy())
    w_ris = take(w_rising.astype(float)) == 1
    w_touched_upper = take(pd.Series(week["high"].to_numpy() >= wu).rolling(8, min_periods=1).max().to_numpy()) == 1

    alert = np.zeros(n, bool)
    kind = np.full(n, "", dtype=object)
    stop, target = np.full(n, np.nan), np.full(n, np.nan)
    events = []
    last_dual = -10**9

    def mark(i: int, reveal: int, name: str, text: str, is_long: bool = True) -> None:
        events.append((i, reveal, name, text, is_long))

    for t in range(1, n):
        if np.isnan(up[t]) or np.isnan(rsi[t]):
            continue
        # ---------- squeeze breakout (long) and its mirror ----------
        if sq_low[t] and not sq_low[t - 1]:
            mark(t, t, "squeeze", f"Squeeze: band width {bw[t]:.1%}, the narrowest in {cfg['squeeze_lookback']} days. "
                 "Wait for a close outside a band; beware a head fake")
        first_up = c[t] > up[t] and not (c[t - 1] > up[t - 1])
        first_dn = c[t] < lo[t] and not (c[t - 1] < lo[t - 1])
        vol_text = "-" if np.isnan(vol_ratio[t]) else f"{vol_ratio[t]:.1f}x"
        if sq_recent[t] and first_up:
            ok_rsi = rsi[t] > cfg["rsi_long"]
            ok_vol = cfg["volume_ratio"] <= 0 or vol_ratio[t] >= cfg["volume_ratio"]
            ok_cmf = not cfg["cmf_filter"] or cmf[t] > 0
            if ok_rsi and ok_vol and ok_cmf and "squeeze" in use:
                alert[t], kind[t], stop[t] = True, "squeeze", l[t]
                mark(t, t, "squeeze_alert", f"Squeeze breakout UP: closed above the upper band, RSI {rsi[t]:.0f}, "
                     f"volume {vol_text} its average, money flow {cmf[t]:+.2f}. Alert candle: buy above "
                     f"{h[t]:.2f}, stop {l[t]:.2f}")
            else:
                why = [] if ok_rsi else [f"RSI {rsi[t]:.0f} not above {cfg['rsi_long']}"]
                why += [] if ok_vol else [f"volume {vol_text} below {cfg['volume_ratio']}x"]
                why += [] if ok_cmf else ["money flow negative"]
                mark(t, t, "squeeze_skip", "Squeeze breakout up, not taken: " + ", ".join(why or ["setup switched off"]))
        if sq_recent[t] and first_dn:
            mark(t, t, "squeeze_down", f"Squeeze breakout DOWN: closed below the lower band, RSI {rsi[t]:.0f} "
                 "(short setup: marked, not traded)", False)

        # ---------- W bottom, confirmed today by the first close above the peak between the two lows ----------
        w = _w_bottom(t, l, h, c, lo, cfg)
        if w is not None:
            i1, ip, i2 = w
            peak, low_ = h[ip], min(l[i1], l[i2])
            goal = peak + (peak - low_)
            mark(i1, t, "w_low1", f"W first low {l[i1]:.2f}: below the lower band")
            mark(i2, t, "w_low2", f"W second low {l[i2]:.2f}: inside the lower band")
            if "w_bottom" in use and not alert[t]:
                alert[t], kind[t], stop[t], target[t] = True, "w_bottom", l[i2], goal
            mark(t, t, "w_confirm", f"W bottom confirmed: closed above the middle peak {peak:.2f}. Buy at the next "
                 f"open, stop {l[i2]:.2f}, target {goal:.2f} (measured move)")
        m = _w_bottom(t, -h, -l, -c, -up, cfg)            # the mirror image: an M top
        if m is not None:
            mark(m[0], t, "m_high1", f"M first high {h[m[0]]:.2f}: above the upper band", False)
            mark(m[2], t, "m_high2", f"M second high {h[m[2]]:.2f}: inside the upper band", False)
            mark(t, t, "m_confirm", f"M top confirmed: closed below the middle trough {l[m[1]]:.2f} "
                 "(short setup: marked, not traded)", False)

        # ---------- dual band ----------
        if not np.isnan(w_middle[t]) and t - last_dual > cfg["dual_dip_days"]:
            weekly_ok = (w_close[t] > w_middle[t] and w_ris[t] and w_touched_upper[t]
                         and w_low[t] <= w_middle[t] * (1 + cfg["dual_near"]))
            a = max(0, t - cfg["dual_dip_days"] + 1)
            daily_dip = bool((l[a:t + 1] <= lo[a:t + 1]).any())
            if weekly_ok and daily_dip and c[t] > o[t]:
                last_dual = t
                dip = l[a:t + 1].min()
                if "dual" in use and not alert[t]:
                    alert[t], kind[t], stop[t] = True, "dual", dip
                mark(t, t, "dual", f"Dual band: weekly pulled back to its rising middle band ({w_middle[t]:.2f}), "
                     f"daily at its lower band, green candle. Buy above {h[t]:.2f}, stop {dip:.2f}")
    return Setup(up, mid, lo, rsi, bw, sq_low, sq_recent, vol_ratio, cmf, w_upper, w_middle, w_low, w_close,
                 w_ris, alert, kind, stop, target, sorted(events, key=lambda e: (e[1], e[0])))


def _cmf(h, l, c, v, n):
    """Chaikin Money Flow."""
    with np.errstate(invalid="ignore", divide="ignore"):
        mfm = np.where(h > l, ((c - l) - (h - c)) / np.where(h > l, h - l, 1), 0.0)
    flow = pd.Series(mfm * np.nan_to_num(v)).rolling(n).sum()
    return (flow / pd.Series(np.nan_to_num(v)).rolling(n).sum()).to_numpy()


def _w_bottom(t, l, h, c, lo, cfg):
    """(first low, peak, second low) if day t is the first close above the peak of an outside-inside W.
    Called with negated highs/lows/closes and the negated upper band, it finds an M top instead.
    - first low: its low below the lower band, and lower than every low after it up to the second low
    - second low: inside the band, the lowest point from the peak to yesterday, within the tolerance of the first
    - peak: the highest high between them; today closes above it for the first time"""
    run = np.inf
    for i2 in range(t - 1, max(0, t - 40) - 1, -1):          # second low at most 40 days before confirmation
        if not l[i2] < run:
            continue
        run = l[i2]                                           # i2 is the lowest low from i2 to yesterday
        if np.isnan(lo[i2]) or l[i2] < lo[i2]:
            continue
        run1 = np.inf
        for i1 in range(i2 - 1, max(0, i2 - cfg["w_max_gap"]) - 1, -1):
            if not l[i1] < run1:
                continue
            run1 = l[i1]                                      # i1 is lower than every low up to the second low
            if i2 - i1 < cfg["w_min_gap"] or np.isnan(lo[i1]) or not l[i1] < lo[i1]:
                continue
            if abs(l[i2] - l[i1]) / abs(l[i1]) > cfg["w_tolerance"]:
                continue
            ip = i1 + int(np.argmax(h[i1:i2 + 1]))
            if not i1 < ip < i2 or l[i2] > l[ip:i2 + 1].min():
                continue
            if c[t] > h[ip] and (c[i2 + 1:t] <= h[ip]).all():
                return i1, ip, i2
            return None                                       # the nearest valid first low decides
    return None


def simulate(daily: pd.DataFrame, setup: Setup, cfg: dict | None = None, costs: dict | None = None,
             initial_cash: float = 100_000.0) -> Result:
    """One position at a time, all capital. squeeze/dual: buy stop above the alert candle (live for 2 days,
    cancelled if its low breaks first). w_bottom: buy at the next open. Exits: stop first; squeeze: first close back
    inside the upper band (or RSI below 60); w_bottom: target or stop; dual: close at or above the upper band, or
    the weekly close below its middle band. Exits decided at a close fill at the next open."""
    cfg = {**DEFAULTS, **(cfg or {})}
    c_ = costs or load_costs()
    buy_r, sell_r, slip = buy_cost_rate(c_), sell_cost_rate(c_), c_["slippage_per_side"]
    dp = c_.get("dp_charge_per_sell_inr", 0.0)
    daily = _bars(daily).dropna(subset=["open", "high", "low", "close"])
    o, h, l, c = (daily[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    dates, n = daily.index, len(daily)
    s = setup
    cash, pos, pending, trades, signals = initial_cash, None, None, [], []
    equity, held, sell_next = np.empty(n), 0, None

    def buy(k: int, px_raw: float, p: dict) -> None:
        nonlocal cash, pos
        px = px_raw * (1 + slip)
        shares = int(np.floor(cash / (1 + buy_r) / px))
        p["status"] = "traded" if shares > 0 else "not filled: no cash"
        if shares <= 0:
            return
        gross = shares * px
        fee = gross * buy_r
        cash -= gross + fee
        pos = {"date": dates[k], "px": px, "shares": shares, "gross": gross, "fee": fee, "kind": p["kind"],
               "sl": p["sl"], "target": p["target"], "risk": px - p["sl"], "signal_date": dates[p["day"]]}

    def sell(k: int, px_raw: float, reason: str) -> None:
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
                       "costs": pos["fee"] + fee, "reason": reason, "stop": pos["sl"], "target": pos["target"],
                       "setup": pos["kind"], "signal_date": pos["signal_date"]})
        pos = None

    for k in range(n):
        if pos is not None and sell_next is not None:            # exit decided at yesterday's close
            sell(k, o[k], sell_next)
        sell_next = None
        if pos is None and pending is not None and pending["first"] <= k <= pending["expires"]:
            if pending["kind"] == "w_bottom":
                buy(k, o[k], pending); pending = None
            elif o[k] >= pending["stop"]:
                buy(k, o[k], pending); pending = None
            elif l[k] <= pending["sl"]:
                pending["status"] = "not filled: low broke first"; pending = None
            elif h[k] >= pending["stop"]:
                buy(k, pending["stop"], pending); pending = None
            elif k >= pending["expires"]:
                pending["status"] = "not filled: price never reached the buy stop"; pending = None
        if pos is not None:
            if o[k] <= pos["sl"]:
                sell(k, o[k], "gap stop")
            elif l[k] <= pos["sl"]:
                sell(k, pos["sl"], "stop")
            elif pos["kind"] == "w_bottom" and h[k] >= pos["target"]:
                sell(k, max(o[k], pos["target"]), "target (measured move)")
        if pos is not None:                                      # decisions at the close
            if pos["kind"] == "squeeze":
                if cfg["exit_mode"] == "rsi" and s.rsi[k] < cfg["rsi_long"]:
                    sell_next = f"RSI closed below {cfg['rsi_long']}"
                elif cfg["exit_mode"] != "rsi" and c[k] <= s.upper[k]:
                    sell_next = "closed back inside the band"
            elif pos["kind"] == "dual":
                if c[k] >= s.upper[k]:
                    sell_next = "daily closed at the upper band"
                elif not np.isnan(s.w_middle[k]) and s.w_close[k] < s.w_middle[k]:
                    sell_next = "weekly closed below its middle band"
        if s.alert[k]:
            sig = {"day": k, "kind": s.kind[k], "status": "", "sl": s.stop[k], "target": s.target[k]}
            signals.append(sig)
            if pos is not None:
                sig["status"] = "skipped: already in a trade"
            elif pending is not None:
                sig["status"] = "skipped: earlier order still live"
            else:
                pending = {**sig, "first": k + 1, "expires": k + (1 if s.kind[k] == "w_bottom"
                                                                   else cfg["alert_valid_bars"]),
                           "stop": h[k]}
                sig["pending"] = pending
        equity[k] = cash + (pos["shares"] * c[k] if pos is not None else 0.0)
        held += pos is not None

    out = []
    for sig in signals:
        status = sig.get("pending", sig)["status"] if "pending" in sig else sig["status"]
        out.append({"date": dates[sig["day"]], "setup": sig["kind"],
                    "status": status or "order still live at the end of the data"})
    open_now = [] if pos is None else [{"entry_date": pos["date"], "entry_price": pos["px"], "shares": pos["shares"],
                                        "stop": pos["sl"], "target": pos["target"], "value": pos["shares"] * c[-1]}]
    return Result(equity=pd.Series(equity, index=dates, name="equity"), trades=pd.DataFrame(trades),
                  exposure=held / n if n else 0.0, open_at_end=pos is not None, open_positions=open_now,
                  signals=out)
