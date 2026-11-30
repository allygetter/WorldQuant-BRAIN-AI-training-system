import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import streamlit as st

from copilot import config, db, diagnostics, llm, ui

ui.setup("Settings", "⚙️")
st.title("⚙️ Settings")

st.subheader("AI provider")
cfg = llm.get_config()
prov = st.selectbox("Provider", list(llm.DEFAULTS), index=list(llm.DEFAULTS).index(cfg["provider"]))
model = st.text_input("Model", llm.get_config()["model"] if prov == cfg["provider"] else llm.DEFAULTS[prov])
key = st.text_input(f"{prov.upper()} API key (stored only in your local .env)", type="password")
if st.button("Save AI settings"):
    db.set_setting("llm_provider", prov)
    db.set_setting(f"llm_model_{prov}", model)
    if key.strip():
        llm.save_key(prov, key)
    st.success("Saved")
    st.rerun()
st.caption("Never share or commit your .env file. A chat subscription is not the same as API credit.")

st.subheader("Diagnostic benchmarks")
st.caption("Orientation values only; they are NOT BRAIN submission rules. Replace with your verified requirements.")
cur = ui.bench()
new = {}
cols = st.columns(3)
for i, (k, v) in enumerate(diagnostics.DEFAULT_BENCH.items()):
    new[k] = cols[i % 3].number_input(k, value=float(cur[k]), key=f"b_{k}")
c1, c2 = st.columns(2)
if c1.button("Save benchmarks"):
    db.set_setting("benchmarks", new)
    st.success("Saved")
if c2.button("Reset to defaults"):
    db.set_setting("benchmarks", {})
    st.rerun()

st.subheader("Backup")
if config.DB_PATH.exists():
    st.download_button("Download database (.db)", config.DB_PATH.read_bytes(), "brain_research_backup.db")
st.caption(f"Database: {config.DB_PATH}")
