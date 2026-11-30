import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import streamlit as st

from copilot import config, db, prompts, ui

ui.setup("Research Lab", "🧪")
st.title("🧪 Research Lab")
st.caption("Fill the required inputs (nothing is assumed silently), then generate hypotheses and expressions.")

mode = st.selectbox("What do you want?", list(prompts.MODES))
c1, c2 = st.columns(2)
family = c1.selectbox("Signal family", config.FAMILIES, index=config.FAMILIES.index("sentiment"))
n = c2.slider("Number of candidates", 3, 10, 5)
seed = st.text_area("Idea / hypothesis seed (optional)", height=80)

st.markdown("**Simulation settings** (type the options you actually have on BRAIN)")
s1, s2, s3 = st.columns(3)
settings = {
    "region": s1.text_input("Region", placeholder="e.g. USA"),
    "universe": s2.text_input("Universe", placeholder="e.g. TOP3000"),
    "delay": s3.text_input("Delay", placeholder="0 or 1"),
    "neutralization": s1.text_input("Neutralization", placeholder="e.g. Sector"),
    "decay": s2.text_input("Decay", placeholder="e.g. 4"),
    "truncation": s3.text_input("Truncation", placeholder="e.g. 0.08"),
}
settings["pasteurization"] = st.text_input("Pasteurization / other settings (optional)")
constraints = st.text_input("Constraints (turnover limits, long-only, ...)")

ops = db.list_registry("operators")
flds = db.list_registry("fields")
ver_only = st.checkbox("Show VERIFIED items only", value=False,
                       help="Tick once you have verified your registry. Unverified items get tagged in the prompt.")
op_names = [r["name"] for r in ops if (r["status"] == "VERIFIED" or not ver_only)]
fl_names = [r["name"] for r in flds if (r["status"] == "VERIFIED" or not ver_only)]
fields = st.multiselect("Data fields", fl_names)
extra_fields = st.text_input("Other fields not in registry (comma separated; will be tagged UNVERIFIED)")
operators = st.multiselect("Operators", op_names, default=[o for o in op_names if o in ("rank", "ts_mean", "ts_rank")])
use_module = st.checkbox("Include the Sentiment & News research module", value=(family in ("sentiment", "event-driven")))

all_fields = fields + [f.strip() for f in extra_fields.split(",") if f.strip()]
required = {"region": settings["region"], "universe": settings["universe"], "delay": settings["delay"],
            "neutralization": settings["neutralization"], "decay": settings["decay"],
            "truncation": settings["truncation"], "data fields": all_fields, "operators": operators}
missing = [k for k, v in required.items() if not v]
if missing:
    st.warning("Required before generating: " + ", ".join(missing))
if any(r["status"] != "VERIFIED" for r in ops + flds if r["name"] in operators + all_fields):
    st.info("Some selected items are UNVERIFIED; the AI will be told to tag them as such.")

if st.button("Build prompt", disabled=bool(missing), type="primary"):
    extra = ""
    if extra_fields.strip():
        extra = "- Fields outside the registry (UNVERIFIED): " + extra_fields
    st.session_state["lab_user"] = prompts.research_prompt(mode, family, seed, settings, all_fields,
                                                           operators, constraints, n, extra)
    st.session_state["lab_system"] = prompts.system_prompt(["sentiment_news"] if use_module else [])
    st.session_state.pop("out_lab", None)

if "lab_user" in st.session_state:
    out = ui.ai_panel("lab", st.session_state["lab_system"], st.session_state["lab_user"], "Generate with AI")
    if out:
        st.markdown(out)
        blocks = [b.strip() for b in re.findall(r"```(?:\w+)?\n(.*?)```", out, re.S) if b.strip()]
        if blocks:
            st.subheader("Check and save expressions")
        for i, expr in enumerate(blocks):
            with st.expander(f"Expression {i + 1}: {expr[:70]}"):
                ui.show_lint(ui.run_lint(expr))
                if st.button("Save as pending experiment", key=f"save{i}"):
                    eid = db.create_experiment({**settings, "expression": expr, "category": family,
                                                "hypothesis": seed, "fields": ", ".join(all_fields),
                                                "status": "Pending"})
                    st.success(f"Saved as EXP-{eid:04d}")
