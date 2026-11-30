import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import streamlit as st

from copilot import db, diagnostics, linter, prompts, ui

ui.setup("Alpha Doctor", "🩺")
st.title("🩺 Alpha Doctor")
st.caption("Structured diagnosis: linter → rule-based findings → ONE recommended mutation → optional AI deep-dive.")

tab_exp, tab_err, tab_lint = st.tabs(["Diagnose an experiment", "Simulation error", "Quick lint"])
bench = ui.bench()

with tab_exp:
    exps = db.list_experiments()
    if not exps:
        st.info("Log an experiment in the Experiment Tracker first.")
    else:
        pick = st.selectbox("Experiment", exps, format_func=lambda e: f"{e['exp_code']} · {e['status']} · {e['expression'][:60]}")
        exp = pick
        lr = ui.run_lint(exp["expression"])
        st.markdown(f"**Maturity:** {diagnostics.maturity(exp, lr, bench)}")
        if not diagnostics.has_results(exp):
            st.warning("No simulation results logged yet: only syntax and structure can be assessed.")
        with st.expander("Linter", expanded=not lr.ok):
            ui.show_lint(lr)
        diags = diagnostics.diagnose(exp, lr, bench)
        st.subheader("Rule-based findings")
        st.caption("Thresholds are orientation benchmarks, not platform rules (edit in Settings).")
        if not diags:
            st.success("No rule-based problems found. This does not mean the alpha is good.")
        for d in diags:
            icon = {"high": "🔴", "medium": "🟠", "low": "🟡"}[d.severity]
            with st.expander(f"{icon} {d.issue} - {d.evidence}"):
                st.markdown(f"**Likely cause:** {d.likely_cause}")
                if d.mutation:
                    st.markdown(f"**Suggested modification:** {diagnostics.MUTATIONS.get(d.mutation, d.mutation)}")
                if d.next_experiment:
                    st.markdown(f"**Next experiment:** {d.next_experiment}")
        key = diagnostics.primary_mutation(diags)
        if key:
            st.subheader("Recommended next mutation (exactly one)")
            m = diagnostics.apply_mutation(exp, key, lr)
            st.success(m["text"])
            if m["expression"]:
                st.code(m["expression"])
            if m["settings"]:
                st.info(m["settings"])
            st.caption("Not a prediction. Simulate it, change nothing else, then compare.")
            if st.button("Save as proposed modification"):
                db.update_experiment(exp["id"], {"proposed_modification": m["text"] + " " + (m["settings"] or ""),
                                                 "modified_expression": m["expression"] or ""})
                st.success("Saved to the experiment record")
        st.subheader("AI deep-dive (optional)")
        out = ui.ai_panel(f"doc{exp['id']}", prompts.system_prompt(), prompts.doctor_prompt(exp, lr, diags),
                          "Diagnose with AI")
        if out:
            st.markdown(out)
            if st.button("Save AI diagnosis to this experiment"):
                db.update_experiment(exp["id"], {"ai_diagnosis": out})
                st.success("Saved")

with tab_err:
    err = st.text_area("Exact error message from BRAIN", height=100)
    expr = st.text_area("Expression that failed", height=80)
    s = st.columns(3)
    sett = {"region": s[0].text_input("Region", key="er1"), "universe": s[1].text_input("Universe", key="er2"),
            "delay": s[2].text_input("Delay", key="er3")}
    if expr:
        lr2 = ui.run_lint(expr)
        ui.show_lint(lr2)
        if err:
            out = ui.ai_panel("err", prompts.system_prompt(), prompts.error_prompt(err, expr, sett, lr2),
                              "Diagnose error with AI")
            if out:
                st.markdown(out)

with tab_lint:
    q = st.text_area("Expression", height=100, key="ql")
    if q:
        ui.show_lint(ui.run_lint(q))
