import difflib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st

from copilot import db, diagnostics, ui

ui.setup("Compare", "⚖️")
st.title("⚖️ Compare experiments")

exps = db.list_experiments()
if len(exps) < 2:
    st.info("Log at least two experiments to compare.")
    st.stop()

fmt = lambda e: f"{e['exp_code']} · {e['status']} · {e['expression'][:50]}"
by_id = {e["id"]: e for e in exps}
b_default = exps[0]
a_default = by_id.get(b_default.get("parent_id")) or exps[1]
c1, c2 = st.columns(2)
a = c1.selectbox("Original", exps, index=exps.index(a_default), format_func=fmt)
b = c2.selectbox("Modified", exps, index=exps.index(b_default), format_func=fmt)

rows, verdict = diagnostics.compare(a, b)
st.subheader("Metrics")
if rows:
    df = pd.DataFrame(rows)
    st.dataframe(df, hide_index=True)
    st.info(verdict)
else:
    st.warning("Neither experiment has logged results.")

st.subheader("What changed")
sa = [f"{k}: {a.get(k)}" for k in ["region", "universe", "delay", "neutralization", "decay", "truncation"]]
sb = [f"{k}: {b.get(k)}" for k in ["region", "universe", "delay", "neutralization", "decay", "truncation"]]
settings_diff = [d for d in difflib.unified_diff(sa, sb, a["exp_code"], b["exp_code"], lineterm="", n=0)
                 if not d.startswith(("---", "+++", "@@"))]
expr_changed = (a["expression"] or "").strip() != (b["expression"] or "").strip()
st.code("\n".join(settings_diff) or "Settings identical")
st.code(f"{a['expression']}\n{'→' if expr_changed else '(same expression)'}\n{b['expression']}")
n_changes = len([d for d in settings_diff if d.startswith("+")]) + int(expr_changed)
if n_changes > 1:
    st.warning("More than one variable changed: the comparison cannot isolate the cause.")

st.subheader("All experiments: Sharpe vs turnover")
pts = [{"exp": e["exp_code"], "turnover_pct": e["turnover_pct"], "sharpe": e["sharpe"]}
       for e in exps if e["sharpe"] is not None and e["turnover_pct"] is not None]
if pts:
    st.scatter_chart(pd.DataFrame(pts), x="turnover_pct", y="sharpe")
else:
    st.caption("No experiments with both Sharpe and turnover yet.")
