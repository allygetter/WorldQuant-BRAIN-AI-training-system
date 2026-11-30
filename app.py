"""WorldQuant BRAIN Research Copilot - home / dashboard."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

import pandas as pd
import streamlit as st

from copilot import db, diagnostics, ui

ui.setup("Home", "📈")
st.title("📈 WorldQuant BRAIN Research Copilot")
st.caption("You run simulations on BRAIN. This app keeps the evidence, checks expressions, diagnoses "
           "results and remembers what you learned. It never logs into BRAIN or fabricates results.")

exps = db.list_experiments()
bench = ui.bench()
levels = {}
for e in exps:
    lr = ui.run_lint(e.get("expression") or "")
    lv = diagnostics.maturity(e, lr, bench)
    levels[lv] = levels.get(lv, 0) + 1

c1, c2, c3, c4 = st.columns(4)
c1.metric("Experiments", len(exps))
c2.metric("With results", sum(diagnostics.has_results(e) for e in exps))
c3.metric("Promising", sum(v for k, v in levels.items() if k.startswith("Promising")))
c4.metric("Submission candidates", sum(v for k, v in levels.items() if k.startswith("Submission")))

st.subheader("Quick start")
st.markdown("""
1. **Knowledge Centre** - upload the official operator docs and data-field catalogue, then mark items **VERIFIED**.
2. **Research Lab** - fill the required inputs, generate hypotheses/expressions (or copy the prompt to any chat AI).
3. Simulate on BRAIN yourself, then log the result in the **Experiment Tracker**.
4. **Alpha Doctor** - linter + rule-based diagnosis + optional AI deep-dive; one mutation at a time.
5. **Compare** original vs modified; **Gold Tracker** for progress and next experiments.
""")

st.subheader("Maturity levels (never interchangeable)")
st.table(pd.DataFrame([{"level": k, "count": v} for k, v in sorted(levels.items())] or
                      [{"level": "(no experiments yet)", "count": 0}]))

if exps:
    st.subheader("Recent experiments")
    df = pd.DataFrame(exps[:10])[["exp_code", "category", "status", "sharpe", "fitness", "turnover_pct",
                                  "drawdown_pct", "expression"]]
    st.dataframe(df, hide_index=True)
