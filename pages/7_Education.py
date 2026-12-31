"""Education: how each strategy works, explained with real charts from the stored prices (nothing is downloaded).
Cup with handle (docs/strategies/cup_with_handle.md), our cup mix (docs/strategies/cup_hilip.md), Minervini VCP
(docs/strategies/vcp.md, every rule checked on a real day, and every breakout found), GFS and its variants
(docs/strategies/gfs_playbook.md), Weinstein Stage 2 (docs/strategies/weinstein.md, weekly chart of a real breakout
and its trade), RSI divergence (playbook section 6) and the other strategies in the Strategy tester."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import duckdb  # noqa: E402
import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from niftyta.backtest.gfs_video import VARIANTS  # noqa: E402
from niftyta.data.store import DEFAULT_DB  # noqa: E402
from niftyta.patterns import cup  # noqa: E402
from niftyta.patterns import minervini as mv  # noqa: E402
from niftyta.patterns.authors import weinstein  # noqa: E402
from niftyta.reporting import education_charts as ec  # noqa: E402
from niftyta.strategies import all_strategies  # noqa: E402

st.set_page_config(page_title="Education", layout="wide")
st.title("Education: how the strategies work")
st.caption("Every chart is real data from the stored prices. Hover for prices; drag to zoom; double-click to reset. "
           "Past results are a guide, not a promise. Not financial advice.")

CUP_EXAMPLES = {   # breakout day; from scripts/cup_scan.py --history
    "TRENT, May 2023: the best cup trade (+321%)": ("TRENT", "2023-05-26"),
    "KALYANKJIL, Jun 2023: a big winner": ("KALYANKJIL", "2023-06-28"),
    "BEL, May 2023: a steady winner": ("BEL", "2023-05-02"),
    "BALKRISIND, Jul 2016: an older winner": ("BALKRISIND", "2016-07-28"),
    "TRENT, Apr 2023: a failed breakout (stopped), one month before the winner": ("TRENT", "2023-04-20"),
    "EICHERMOT, Sep 2021: a failed breakout (stopped)": ("EICHERMOT", "2021-09-17"),
}


VCP_EXAMPLES = {   # setup day (the order is for the next day); from docs/strategies/vcp.md sections 5 and 6
    "APARINDS, Jul 2022: passes, a big winner (+852%)": ("APARINDS", "2022-07-07"),
    "PVRINOX, Dec 2026: passes, but stopped out": ("PVRINOX", "2026-12-16"),
    "WHIRLPOOL, Dec 2026: fails the trend template": ("WHIRLPOOL", "2026-12-14"),
    "LENSKART, Dec 2026: fails - a pullback bigger than the one before": ("LENSKART", "2026-12-29"),
    "ACMESOLAR, Nov 2026: fails - a higher high after the last contraction": ("ACMESOLAR", "2026-11-30"),
    "AVANTIFEED, May 2025: fails - first pullback deeper than 35%": ("AVANTIFEED", "2025-05-16"),
    "ADANIPOWER, Jul 2024: fails - the last pullback never got tight": ("ADANIPOWER", "2024-07-31"),
    "PHOENIXLTD, Dec 2026: fails - no volume dry-up": ("PHOENIXLTD", "2026-12-29"),
    "ABDL, Dec 2026: fails - stop too far (10.6%)": ("ABDL", "2026-12-29"),
}
VCP_OCC = ROOT / "docs" / "strategies" / "vcp_occurrences.csv"


@st.cache_data(show_spinner=False)
def vcp_occurrences() -> pd.DataFrame:
    return pd.read_csv(VCP_OCC)


MIX_EXAMPLES = {   # breakout day (first close above the higher lip); results as the chart shows them (no costs)
    "TRENT, Jun 2023: +303% from a 2.7% stop": ("TRENT", "2023-06-02"),
    "KALYANKJIL, Jun 2023: +347%, no handle": ("KALYANKJIL", "2023-06-16"),
    "HEGAM, Feb 2017: the best trade (+1,455%)": ("HEGAM", "2017-02-28"),
    "BEL, Jun 2023: +128%, no handle": ("BEL", "2023-06-05"),
    "TRENT, May 2023: stopped out, two weeks before the winner": ("TRENT", "2023-05-15"),
    "BEL, Apr 2019: stopped out in 3 days": ("BEL", "2019-04-02"),
}

WEINSTEIN_EXAMPLES = {   # breakout week's last day; results as the chart shows them (no costs)
    "TRENT, Aug 2023: +243% in 74 weeks": ("TRENT", "2023-08-11"),
    "EICHERMOT, May 2013: +424% in 123 weeks": ("EICHERMOT", "2013-05-17"),
    "CDSL, Jul 2020: +314% in 83 weeks": ("CDSL", "2020-07-24"),
    "BEL, Dec 2023: +75% in 46 weeks": ("BEL", "2023-12-08"),
    "TRENT, Mar 2022: a failed breakout, out below the 30-week SMA (-20%)": ("TRENT", "2022-03-18"),
    "ICICIBANK, Nov 2019: stopped in the COVID fall (-22%)": ("ICICIBANK", "2019-11-29"),
}


@st.cache_data(show_spinner=False)
def weinstein_signals(sym: str):
    return weinstein(prices(sym))


@st.cache_data(show_spinner=False)
def symbols() -> list[str]:
    with duckdb.connect(str(DEFAULT_DB), read_only=True) as c:
        return [r[0] for r in c.execute("SELECT DISTINCT symbol FROM yfinance_prices_daily ORDER BY 1").fetchall()]


@st.cache_data(show_spinner=False)
def prices(sym: str) -> pd.DataFrame:
    return cup.load([sym])[sym]


def doc_sections(path: Path) -> dict[str, str]:
    """{heading: text} for each '## ' section of a markdown file, plus '_intro'."""
    out, key = {"_intro": []}, "_intro"
    for line in path.read_text().splitlines():
        if line.startswith("## "):
            key = line[3:].strip()
            out[key] = []
        elif not line.startswith("# "):
            out[key].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def pick(label: str, options: list[str], default: str, key: str) -> str:
    return st.selectbox(label, options, options.index(default) if default in options else 0, key=key)


cup_tab, mix_tab, vcp_tab, gfs_tab, wein_tab, div_tab, other_tab = st.tabs(
    ["Cup with handle", "Our cup mix", "Minervini VCP", "GFS", "Weinstein Stage 2", "RSI divergence",
     "Other strategies"])

# ---------------- Cup with handle ----------------
with cup_tab:
    doc = doc_sections(ROOT / "docs" / "strategies" / "cup_with_handle.md")
    st.markdown(doc["_intro"])
    st.markdown("### The idea behind it")
    st.markdown(doc["The idea behind it"])
    st.markdown("### A real cup")
    left, right = st.columns([2, 1])
    with left:
        choice = st.selectbox("Example", list(CUP_EXAMPLES), key="cup_example")
    with right:
        own = st.text_input("Or any breakout (SYMBOL:YYYY-MM-DD)", key="cup_own",
                            help="Breakout days are listed in reports/cup_history.csv (scripts/cup_scan.py --history).")
    sym, day = own.upper().split(":") if own and ":" in own else CUP_EXAMPLES[choice]
    try:
        fig, i = cup.figure(sym, day, prices(sym))
        st.plotly_chart(fig, width="stretch")
        c = st.columns(6)
        c[0].metric("Cup depth", f"{i['depth']:.0%}", f"{i['weeks']} weeks", delta_color="off")
        c[1].metric("Pivot (right lip)", f"{i['right_lip'][1]:,.2f}", str(i["right_lip"][0]), delta_color="off")
        c[2].metric("Handle", f"{i['handle_days']} days", f"low {i['handle_low']:,.2f}", delta_color="off")
        c[3].metric("Breakout volume", f"{i['breakout_vol_x']:.1f}x avg", f"handle {i['handle_vol_x']:.1f}x",
                    delta_color="off")
        if i["entry"]:
            c[4].metric("Buy / stop", f"{i['entry'][1]:,.2f}", f"stop {i['stop']:,.2f} ({i['risk_pct']}% risk)",
                        delta_color="off")
            c[5].metric("Result (150-day SMA exit)", f"{i['result_pct']:+.1f}%",
                        f"exit {i['exit'][0]}" if i["exit"] else "still open", delta_color="off")
        st.caption("The chart opens on the cup; double-click to see the whole trade to its exit. Blue dotted line = "
                   "pivot; red dotted line = stop at the breakout candle's low; orange = 150-day SMA (the exit).")
    except (ValueError, KeyError) as e:
        st.warning(f"{sym} {day}: not a cup breakout day by the rules ({e}).")
    for name in ("The rules (as the scanner checks them)", "The trade", "Stages",
                 "What our backtest showed (499 stocks, 2011-2026, costs included)", "Checklist and common mistakes"):
        st.markdown(f"### {name}")
        st.markdown(doc[name])

# ---------------- Our cup mix (cup_hilip) ----------------
with mix_tab:
    doc = doc_sections(ROOT / "docs" / "strategies" / "cup_hilip.md")
    st.markdown(doc["_intro"])
    st.markdown("### The idea behind it")
    st.markdown(doc["The idea behind it"])
    st.markdown("### A real breakout")
    left, right = st.columns([2, 1])
    with left:
        choice = st.selectbox("Example", list(MIX_EXAMPLES), key="mix_example")
    with right:
        own = st.text_input("Or any breakout (SYMBOL:YYYY-MM-DD)", key="mix_own",
                            help="The breakout day (the first close above the higher lip). Trades: "
                                 "docs/results/trend_study_2026-12-31_1647/trades.csv (entry cup_hilip; the entry "
                                 "date there is the buy day, the breakout is the day before).")
    sym, day = own.upper().split(":") if own and ":" in own else MIX_EXAMPLES[choice]
    try:
        fig, i = cup.figure(sym, day, prices(sym), hilip=True)
        st.plotly_chart(fig, width="stretch")
        c = st.columns(6)
        c[0].metric("Cup depth", f"{i['depth']:.0%}", f"{i['weeks']} weeks", delta_color="off")
        c[1].metric("Pivot (higher lip)", f"{i['pivot']:,.2f}", f"left lip {i['left_lip'][1]:,.2f}",
                    delta_color="off")
        c[2].metric("Handle", f"{i['handle_days']} days" if i["handle_days"] else "none",
                    f"low {i['handle_low']:,.2f}" if i["handle_days"] else "not needed", delta_color="off")
        c[3].metric("Breakout volume", f"{i['breakout_vol_x']:.1f}x avg", str(i["breakout"][0]), delta_color="off")
        if i["entry"]:
            c[4].metric("Buy / stop", f"{i['entry'][1]:,.2f}", f"stop {i['stop']:,.2f} ({i['risk_pct']}% risk)",
                        delta_color="off")
            c[5].metric("Result (150-day SMA exit)", f"{i['result_pct']:+.1f}%",
                        f"exit {i['exit'][0]}" if i["exit"] else "still open", delta_color="off")
        else:
            c[4].metric("Buy / stop", "not filled", "the high was not beaten in 2 days", delta_color="off")
        st.caption("The chart opens on the cup; double-click to see the whole trade to its exit. Blue dotted line = "
                   "pivot (the higher lip); red dotted line = stop at the breakout candle's low; orange = 150-day "
                   "SMA (the exit). Result without costs.")
    except (ValueError, KeyError) as e:
        st.warning(f"{sym} {day}: not a breakout day by these rules ({e}).")
    for name in ("The rules (as the scanner checks them)", "The trade", "Stages",
                 "What our backtest showed (costs included)", "Checklist and common mistakes"):
        st.markdown(f"### {name}")
        st.markdown(doc[name])

# ---------------- Minervini VCP ----------------
with vcp_tab:
    doc = doc_sections(ROOT / "docs" / "strategies" / "vcp.md")
    st.markdown(doc["_intro"])
    for name in ("1. Words used", "2. The rules (all must pass on the setup day's close)",
                 "3. The trend template (rule 1)", "4. The trade"):
        st.markdown(f"### {name}")
        st.markdown(doc[name])
    st.markdown("### A real setup, every rule checked")
    left, right = st.columns([2, 1])
    with left:
        choice = st.selectbox("Example (passes and real near misses)", list(VCP_EXAMPLES), key="vcp_example")
    with right:
        own = st.text_input("Or any setup day (SYMBOL:YYYY-MM-DD)", key="vcp_own",
                            help="Any day: every rule is checked on that day's close. Setup days that broke out are "
                                 "listed in the table further down.")
    sym, day = own.upper().split(":") if own and ":" in own else VCP_EXAMPLES[choice]
    try:
        fig, x = mv.explain_figure(sym, prices(sym), day)
        fig.update_layout(width=None)
        st.plotly_chart(fig, width="stretch")
        failed = [r for r, ok, _ in x["checks"] if not ok]
        c = st.columns(5)
        c[0].metric("Verdict", "VCP" if x["ok"] else "not a VCP", "all rules pass" if x["ok"] else
                    f"fails: {failed[0]}" + (f" (+{len(failed) - 1})" if len(failed) > 1 else ""), delta_color="off")
        c[1].metric("Contractions", " > ".join(f"{dp:.1%}" for dp in x["depths"]) or "-", f"{len(x['depths'])} found",
                    delta_color="off")
        vx = x.get("last_vol_x")
        c[2].metric("Volume, last contraction", f"{vx:.2f}x" if vx == vx and vx is not None else "-",
                    "the 50-day average", delta_color="off")
        if x.get("pivot") is not None and x["pivot"] == x["pivot"]:
            c[3].metric("Pivot (buy-stop) / stop", f"{x['pivot']:,.2f}", f"stop {x['stop']:,.2f} "
                        f"({x['risk']:.1%} risk)", delta_color="off")
        occ = vcp_occurrences()
        row = occ[(occ.symbol == sym) & (occ.setup_day == str(x["date"]))]
        if len(row) and row.iloc[0]["sma150_close_return_%"] == row.iloc[0]["sma150_close_return_%"]:
            r = row.iloc[0]
            c[4].metric("Result (150-day SMA exit)", f"{r['sma150_close_return_%']:+.1f}%",
                        f"exit {r['sma150_close_exit_day']}", delta_color="off")
        elif len(row):
            c[4].metric("Result", "no trade", "gap above 10% risk, or a trade already open", delta_color="off")
        else:
            c[4].metric("Next day", f"high {x['next_high']:,.2f}" if "next_high" in x else "-",
                        "no breakout trade" if x["ok"] else "not a setup", delta_color="off")
        st.caption("Red lines = contractions with their depth (orange = breaks a rule); blue dotted = pivot (buy-stop); "
                   "red dotted = stop (the last contraction's low); grey dashed = setup day. The box lists every rule: "
                   "green pass, red fail. Results include costs.")
    except (ValueError, KeyError, IndexError) as e:
        st.warning(f"{sym} {day}: cannot check this day ({e}).")
    st.markdown("### Why the near misses fail")
    st.markdown(doc["6. Fail examples (real near misses: the next day crossed the pivot, but one rule failed)"]
                .split("\n### ")[0])
    st.markdown("### Every VCP breakout found (499 stocks, 2011-2026)")
    occ = vcp_occurrences()
    f1, f2 = st.columns([1, 2])
    with f1:
        pick_sym = st.text_input("Filter by stock", key="vcp_occ_sym").upper().strip()
    with f2:
        yrs = st.select_slider("Breakout years", list(range(2011, 2027)), (2011, 2026), key="vcp_occ_years")
    show = occ[(occ.breakout_day.str[:4].astype(int).between(*yrs))
               & (occ.symbol.str.contains(pick_sym, regex=False) if pick_sym else True)]
    st.dataframe(show[["symbol", "setup_day", "breakout_day", "pivot", "bought", "stop", "risk_%", "contractions",
                       "last_vol_x", "stopped_on", "sma150_close_exit_day", "sma150_close_return_%"]]
                 .sort_values("breakout_day", ascending=False), hide_index=True, width="stretch", height=320)
    st.caption(f"{len(show):,} of {len(occ):,} breakouts. Type a setup day above as SYMBOL:YYYY-MM-DD to see its chart. "
               "File: docs/strategies/vcp_occurrences.csv (scripts/vcp_scan.py --backtest rewrites it).")
    st.markdown("### Backtest")
    st.markdown(doc["8. Backtest (499 stocks, 2011-2026, one position per stock, costs)"])

# ---------------- GFS ----------------
with gfs_tab:
    st.markdown("""
**GFS (Grandfather, Father, Son)**, as taught by Vishal Malkan: trade a stock only when its **monthly** RSI
(grandfather) and **weekly** RSI (father) are both strong, above 60, and buy when the **daily** RSI (son) pulls back
and turns up again. You buy a pause inside a strong trend, not a bottom.

**The steps**
1. Monthly and weekly RSI above 60, read live from the candles still forming.
2. Daily RSI pulls back from 60 and holds its support level (40, 50 or 57-63, depending on the variant).
3. The **confirmation candle**: a green candle with daily RSI turning up.
4. Buy above the confirmation candle's high (the order stays live for 2 days; it is cancelled if its low breaks first).
5. **Stop: just below the confirmation candle's low.**
6. Exit by the chosen rule: the playbook's trail, daily RSI below 40, or a close below the 150-day SMA.
""")
    st.markdown("**The variants** (all in the Strategy tester under Entries)")
    st.table(pd.DataFrame([{"Variant": v.split(":")[0], "Rule": v.split(": ", 1)[1]} for v in VARIANTS.values()]))
    st.markdown("### A real GFS signal")
    c1, c2, c3 = st.columns(3)
    with c1:
        gsym = pick("Stock", symbols(), "POLYCAB", "gfs_sym")
    with c2:
        var = st.selectbox("Variant", list(VARIANTS), list(VARIANTS).index("gfs50"),
                           format_func=lambda k: VARIANTS[k].split(":")[0], key="gfs_var")
    gd = prices(gsym)
    days, _ = ec.gfs_signals(gd, var)
    with c3:
        if len(days):
            day = st.selectbox("Signal (confirmation candle)", list(days[::-1]), format_func=lambda x: f"{x:%d %b %Y}",
                               key="gfs_day")
    if len(days):
        fig, i = ec.gfs_figure(gsym, gd, var, day)
        st.plotly_chart(fig, width="stretch")
        c = st.columns(5)
        c[0].metric("Monthly RSI", f"{i['monthly']:.1f}")
        c[1].metric("Weekly RSI", f"{i['weekly']:.1f}")
        c[2].metric("Daily RSI (pullback low)", f"{i['daily']:.1f}", f"low {i['pullback_low']:.1f}", delta_color="off")
        c[3].metric("Buy / stop", f"{i['buy']:,.2f}", f"stop {i['stop']:,.2f} ({i['risk_pct']:.1f}% risk)",
                    delta_color="off")
        c[4].metric("Best price in the next 60 days", f"{i['after_60d_high_pct']:+.1f}%" if i["after_60d_high_pct"] == i["after_60d_high_pct"] else "-")
        st.caption("RSI pane: orange = monthly, purple = weekly (both read live), blue = daily; lines at 40 and 60 "
                   "with a faint band, dotted 20 and 80.")
    else:
        st.info(f"No {VARIANTS[var].split(':')[0]} signals for {gsym} in the stored prices.")
    st.markdown("The full rules, managing the trade and the research results: `docs/strategies/gfs_playbook.md` "
                "and `docs/research/strategy_lab.md`.")

# ---------------- Weinstein Stage 2 ----------------
with wein_tab:
    doc = doc_sections(ROOT / "docs" / "strategies" / "weinstein.md")
    st.markdown(doc["_intro"])
    st.markdown("### The idea behind it")
    st.markdown(doc["The idea behind it"])
    st.markdown("### A real Stage 2 breakout")
    left, right = st.columns([2, 1])
    with left:
        choice = st.selectbox("Example", list(WEINSTEIN_EXAMPLES), key="wein_example")
    with right:
        own = st.text_input("Or any breakout week (SYMBOL:YYYY-MM-DD)", key="wein_own",
                            help="The breakout week's last day, or any day: the latest breakout on or before it is "
                                 "shown. Trades: docs/results/trend_study_2026-12-31_1647/trades.csv.")
    sym, day = own.upper().split(":") if own and ":" in own else WEINSTEIN_EXAMPLES[choice]
    try:
        wd = prices(sym)
        sigs, below = weinstein_signals(sym)
        sig = [s for s in sigs if wd.index[s[0]] <= pd.Timestamp(day)][-1]
        fig, i = ec.weinstein_figure(sym, wd, sig, below)
        st.plotly_chart(fig, width="stretch")
        c = st.columns(6)
        c[0].metric("Base high (26 weeks)", f"{i['base_high']:,.2f}", f"week of {i['week']:%d %b %Y}",
                    delta_color="off")
        c[1].metric("30-week SMA", f"{i['sma30']:,.2f}", f"last week {i['sma30_prev']:,.2f}", delta_color="off")
        c[2].metric("Breakout volume", f"{i['vol_x']:.1f}x", "the previous 4 weeks", delta_color="off")
        c[3].metric("Buy / stop", f"{i['buy']:,.2f}", f"stop {i['stop']:,.2f} ({(1 - i['stop'] / i['buy']):.0%} risk)",
                    delta_color="off")
        if i["filled"]:
            c[4].metric("Result", f"{i['ret_pct']:+.1f}%", f"{i['R']:+.1f}R, {i['weeks']:.0f} weeks",
                        delta_color="off")
            c[5].metric("Exit", f"{i['out_day']:%d %b %Y}", i["why"], delta_color="off")
        else:
            c[4].metric("Result", "not filled", "the buy-stop was not reached in 2 days", delta_color="off")
        st.caption("Weekly candles. Orange = 30-week SMA; blue dashed = the base high the week closed above; red "
                   "dotted = first stop (lowest low of the previous 8 weeks); grey dotted in the volume pane = 2x the "
                   "previous 4 weeks. Result without costs. Double-click to see the whole range.")
    except (IndexError, KeyError, ValueError) as e:
        st.warning(f"{sym} {day}: no Weinstein breakout on or before this day ({e}).")
    for name in ("The rules (as the scanner checks them)", "The trade", "Stages",
                 "What our backtest showed (costs included)", "Checklist and common mistakes"):
        st.markdown(f"### {name}")
        st.markdown(doc[name])

# ---------------- RSI divergence ----------------
with div_tab:
    st.markdown("""
**RSI divergence**: price and RSI disagree at two swings close together.
- **Bearish**: price makes a **higher high** but RSI a **lower high** (the first RSI high at or above 60): the rise
  is losing strength.
- **Bullish**: price makes a **lower low** but RSI a **higher low** (the first RSI low at or below 40): the fall is
  losing strength.

Rules (the chart's Divergence button): RSI 14; swings with 5 candles on each side (weekly: 3); the two swings at
most 10 candles apart. You can only see a divergence 5 candles after its second swing.

**What it is worth** (205 stocks, 2010-2026; "worked" = a 5% or 10% move the other way before the top or bottom
broke, within 60 days):

| Chart | Divergence | Signals | Reached 5% | Reached 10% | Top/bottom broken later |
|---|---|---|---|---|---|
| daily | bearish | 2227 | 46% | 29% | 75% |
| daily | bullish | 1432 | 57% | 41% | 66% |
| weekly | bearish | 1383 | 56% | 35% | 60% |
| **weekly** | **bullish** | 559 | **65%** | **50%** | 44% |

Weekly beats daily, bullish beats bearish. A daily bearish divergence in an uptrend is mostly a pause (3 in 4 tops
were later broken): do not sell a trend trade on it alone.
""")
    c1, c2 = st.columns(2)
    with c1:
        dsym = pick("Stock", symbols(), "ICICIBANK", "div_sym")
    with c2:
        span = st.select_slider("Trading days shown", [250, 500, 750, 1000], 500, key="div_days")
    fig, found = ec.divergence_figure(dsym, prices(dsym), span)
    st.plotly_chart(fig, width="stretch")
    st.caption(f"{len(found)} divergences in this window. Red = bearish, green = bullish: dashed on the price, solid "
               "on the RSI.")

# ---------------- Other strategies ----------------
with other_tab:
    st.markdown("The other strategies in the **Strategy tester** (pick one there to backtest it on any stock, with "
                "charts and a bar replay).")
    for s in sorted(all_strategies().values(), key=lambda s: s.order):
        if s.key == "gfs":
            continue
        with st.expander(s.name, expanded=False):
            st.markdown(s.rules)
            if s.params:
                st.markdown("**Settings:** " + ", ".join(f"{p.label} ({p.default})" for p in s.params))
