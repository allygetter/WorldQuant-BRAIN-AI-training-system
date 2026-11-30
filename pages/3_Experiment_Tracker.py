import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st

from copilot import config, db, diagnostics, ui

ui.setup("Experiment Tracker", "🗂️")
st.title("🗂️ Experiment Tracker")
st.caption("One record per simulation, mirroring your Alpha Experiment Record template. "
           "Enter percentages as shown on BRAIN (e.g. turnover 35 for 35%).")

TEXT_KEYS = ["category", "status", "hypothesis", "expression", "fields", "region", "universe", "delay",
             "neutralization", "decay", "truncation", "pasteurization", "other_settings", "subuniverse_notes",
             "other_diagnostics", "checks_notes", "problems", "error_message", "ai_diagnosis",
             "proposed_modification", "modified_expression", "lesson", "retain", "tags"]
NUM_LABELS = [("sharpe", "Sharpe"), ("fitness", "Fitness"), ("returns_pct", "Returns %"),
              ("turnover_pct", "Turnover %"), ("drawdown_pct", "Drawdown %"), ("long_pct", "Long share %"),
              ("max_weight_pct", "Max weight %"), ("subuniverse_sharpe", "Sub-universe Sharpe"),
              ("self_corr", "Self-correlation"), ("ic", "IC")]


def form(d: dict, key: str, label: str):
    d = d or {}
    with st.form(key):
        c1, c2 = st.columns(2)
        cat = c1.selectbox("Research category", config.FAMILIES,
                           index=config.FAMILIES.index(d["category"]) if d.get("category") in config.FAMILIES else 0)
        status = c2.selectbox("Status", config.STATUSES,
                              index=config.STATUSES.index(d["status"]) if d.get("status") in config.STATUSES else 0)
        hyp = st.text_area("Research hypothesis", d.get("hypothesis", ""), height=70)
        expr = st.text_area("Alpha expression", d.get("expression", ""), height=90)
        fields = st.text_input("Data fields", d.get("fields", ""))
        st.markdown("**Simulation settings**")
        a = st.columns(6)
        vals = {}
        for col, k in zip(a, ["region", "universe", "delay", "neutralization", "decay", "truncation"]):
            vals[k] = col.text_input(k.capitalize(), d.get(k, ""))
        b = st.columns(2)
        vals["pasteurization"] = b[0].text_input("Pasteurization", d.get("pasteurization", ""))
        vals["other_settings"] = b[1].text_input("Other settings", d.get("other_settings", ""))
        st.markdown("**Simulation results** (leave blank if not simulated yet)")
        nums = {}
        cols = st.columns(5)
        for i, (k, lab) in enumerate(NUM_LABELS):
            v = d.get(k)
            nums[k] = cols[i % 5].text_input(lab, "" if v is None else str(v))
        sub = st.text_input("Sub-universe results (notes)", d.get("subuniverse_notes", ""))
        other = st.text_input("Other diagnostics", d.get("other_diagnostics", ""))
        chk = st.checkbox("I confirmed on BRAIN that the current platform checks passed",
                          value=bool(d.get("platform_checks_passed")))
        chk_notes = st.text_input("Platform check notes", d.get("checks_notes", ""))
        prob = st.text_area("Problems identified", d.get("problems", ""), height=60)
        err = st.text_area("Simulation error message (if any)", d.get("error_message", ""), height=60)
        mod = st.text_area("Proposed modification", d.get("proposed_modification", ""), height=60)
        mexpr = st.text_area("Modified expression", d.get("modified_expression", ""), height=60)
        lesson = st.text_area("Final lesson", d.get("lesson", ""), height=60)
        retain = st.text_area("Research knowledge to retain", d.get("retain", ""), height=60)
        tags = st.text_input("Tags", d.get("tags", ""))
        submitted = st.form_submit_button(label, type="primary")
    data = {"category": cat, "status": status, "hypothesis": hyp, "expression": expr, "fields": fields,
            **vals, "subuniverse_notes": sub, "other_diagnostics": other, "checks_notes": chk_notes,
            "platform_checks_passed": int(chk), "problems": prob, "error_message": err,
            "proposed_modification": mod, "modified_expression": mexpr, "lesson": lesson, "retain": retain,
            "tags": tags, "ai_diagnosis": d.get("ai_diagnosis", ""), **nums}
    return submitted, data


tab_new, tab_browse = st.tabs(["New experiment", "Browse / edit"])

with tab_new:
    parent = st.session_state.get("new_from")
    defaults = {}
    if parent:
        p = db.get_experiment(parent)
        defaults = {k: p.get(k, "") for k in ["category", "hypothesis", "fields", "region", "universe", "delay",
                                               "neutralization", "decay", "truncation", "pasteurization",
                                               "other_settings"]}
        defaults["expression"] = p.get("modified_expression") or p.get("expression", "")
        st.info(f"Variant of {p['exp_code']} (settings copied). Change ONE major variable.")
        if st.button("Cancel variant"):
            st.session_state.pop("new_from", None)
            st.rerun()
    ok, data = form(defaults, "new_form", "Save experiment")
    if ok:
        if not data["expression"].strip():
            st.error("An expression is required.")
        else:
            if parent:
                data["parent_id"] = parent
            eid = db.create_experiment(data)
            st.session_state.pop("new_from", None)
            st.success(f"Saved EXP-{eid:04d}")

with tab_browse:
    exps = db.list_experiments()
    if not exps:
        st.info("No experiments yet.")
    else:
        f1, f2 = st.columns(2)
        sf = f1.selectbox("Status filter", ["(all)"] + config.STATUSES)
        cf = f2.selectbox("Category filter", ["(all)"] + config.FAMILIES)
        view = [e for e in exps if (sf == "(all)" or e["status"] == sf) and (cf == "(all)" or e["category"] == cf)]
        st.dataframe(pd.DataFrame(view)[["exp_code", "category", "status", "sharpe", "fitness", "returns_pct",
                                         "turnover_pct", "drawdown_pct", "parent_id", "expression"]],
                     hide_index=True)
        if view:
            pick = st.selectbox("Open experiment", view, format_func=lambda e: f"{e['exp_code']} · {e['expression'][:60]}")
            lr = ui.run_lint(pick["expression"])
            st.markdown(f"**Maturity:** {diagnostics.maturity(pick, lr, ui.bench())}")
            with st.expander("Linter"):
                ui.show_lint(lr)
            ok, data = form(pick, f"edit_{pick['id']}", "Update experiment")
            if ok:
                db.update_experiment(pick["id"], data)
                st.success("Updated")
                st.rerun()
            b1, b2, b3 = st.columns(3)
            if b1.button("Create variant from this"):
                st.session_state["new_from"] = pick["id"]
                st.rerun()
            chain = db.lineage(pick["id"])
            if len(chain) > 1:
                b2.caption("Lineage: " + " → ".join(c["exp_code"] for c in chain))
            if b3.checkbox("Confirm delete", key=f"cd{pick['id']}") and b3.button("Delete", key=f"d{pick['id']}"):
                db.delete_experiment(pick["id"])
                st.rerun()
