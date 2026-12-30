"""Education: how each strategy works, explained with real charts from the stored prices (nothing is downloaded).
Cup with handle (docs/strategies/cup_with_handle.md), GFS and its variants (docs/strategies/gfs_playbook.md), RSI
divergence (playbook section 6) and the other strategies in the Strategy tester."""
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


cup_tab, gfs_tab, div_tab, other_tab = st.tabs(["Cup with handle", "GFS", "RSI divergence", "Other strategies"])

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
