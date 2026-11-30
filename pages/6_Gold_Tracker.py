import collections
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import streamlit as st

from copilot import config, db, diagnostics, prompts, ui

ui.setup("Gold Tracker", "🏅")
st.title("🏅 Progress Tracker")
st.caption("The official Gold requirements are NOT built in (I cannot verify them). Enter the targets from "
           "your BRAIN account; progress is computed from your logged experiments.")

t = {"label": "Gold", "experiments": 50, "promising": 10, "submission_candidates": 3, "families": 4,
     **(db.get_setting("gold_targets") or {})}
with st.expander("Targets", expanded=False):
    c = st.columns(5)
    t["label"] = c[0].text_input("Goal name", t["label"])
    t["experiments"] = c[1].number_input("Simulated experiments", 1, 10000, int(t["experiments"]))
    t["promising"] = c[2].number_input("Promising alphas", 0, 1000, int(t["promising"]))
    t["submission_candidates"] = c[3].number_input("Submission candidates", 0, 1000, int(t["submission_candidates"]))
    t["families"] = c[4].number_input("Signal families covered", 1, 11, int(t["families"]))
    if st.button("Save targets"):
        db.set_setting("gold_targets", t)
        st.success("Saved")

exps = db.list_experiments()
bench = ui.bench()
sim = [e for e in exps if diagnostics.has_results(e)]
levels = []
tag_counter = collections.Counter()
for e in sim:
    lr = ui.run_lint(e["expression"])
    levels.append(diagnostics.maturity(e, lr, bench))
    for d in diagnostics.diagnose(e, lr, bench):
        if d.severity != "low":
            tag_counter[d.issue] += 1
promising = sum(l.startswith(("Promising", "Submission")) for l in levels)
cands = sum(l.startswith("Submission") for l in levels)
fams = {e["category"] for e in sim if e["category"]}


def bar(label, val, goal):
    st.write(f"**{label}**: {val} / {goal}")
    st.progress(min(1.0, val / goal) if goal else 1.0)


bar("Simulated experiments", len(sim), t["experiments"])
bar("Promising alphas", promising, t["promising"])
bar("Submission candidates (platform checks confirmed by you)", cands, t["submission_candidates"])
bar("Signal families covered", len(fams), t["families"])

st.subheader("Recurring weaknesses")
if tag_counter:
    st.table([{"weakness": k, "times": v} for k, v in tag_counter.most_common(6)])
else:
    st.caption("Nothing recurring yet.")

st.subheader("Suggested next experiments (rule-based)")
todo = []
pending = [e for e in exps if not diagnostics.has_results(e) and e["status"] == "Pending"]
if pending:
    todo.append(f"Simulate and log results for {len(pending)} pending experiment(s), starting with {pending[0]['exp_code']}.")
child_parents = {e["parent_id"] for e in exps if e.get("parent_id")}
for e, lv in zip(sim, levels):
    if lv.startswith("Promising") and e["id"] not in child_parents:
        todo.append(f"{e['exp_code']} is promising but has no variant yet: test ONE mutation.")
        break
unexplored = [f for f in config.FAMILIES[:-1] if f not in fams]
if unexplored and len(fams) < t["families"]:
    todo.append("Unexplored signal families: " + ", ".join(unexplored[:4]) + ".")
unver = [r for r in db.list_registry("operators") if r["status"] != "VERIFIED"]
if len(unver) > 20:
    todo.append("Many operators are UNVERIFIED: upload operator docs and verify the ones you use.")
for item in todo[:5] or ["Log your first simulated experiment."]:
    st.markdown(f"- {item}")

st.subheader("AI coach (optional)")
summary = (f"Goal: {t['label']} | targets: {t}\nSimulated: {len(sim)}, promising: {promising}, "
           f"submission candidates: {cands}\nFamilies covered: {sorted(fams)}\n"
           f"Recurring weaknesses: {dict(tag_counter)}\nPending: {len(pending)}")
out = ui.ai_panel("coach", prompts.system_prompt(), prompts.coach_prompt(summary), "Ask the coach")
if out:
    st.markdown(out)
