"""Shared Streamlit helpers."""
from __future__ import annotations

import streamlit as st

from . import config, db, diagnostics, linter, llm


def setup(title: str, icon: str = "📈") -> None:
    st.set_page_config(page_title=f"BRAIN Copilot - {title}", page_icon=icon, layout="wide")
    db.init_db()
    with st.sidebar:
        st.markdown("### BRAIN Copilot")
        cfg = llm.get_config()
        if llm.is_configured():
            st.success(f"AI: {cfg['provider']} / {cfg['model']}")
        else:
            st.info("AI: offline mode (prompts to copy). Add a key in Settings.")
        ops = db.list_registry("operators")
        flds = db.list_registry("fields")
        st.caption(f"Operators verified: {sum(r['status'] == 'VERIFIED' for r in ops)}/{len(ops)}")
        st.caption(f"Fields verified: {sum(r['status'] == 'VERIFIED' for r in flds)}/{len(flds)}")
        st.caption(f"Experiments: {len(db.list_experiments())} | Documents: {len(db.list_documents())}")


def bench() -> dict:
    return {**diagnostics.DEFAULT_BENCH, **(db.get_setting("benchmarks") or {})}


def run_lint(expr: str) -> linter.LintResult:
    return linter.lint(expr, db.registry_map("operators"), db.registry_map("fields"))


def show_lint(res: linter.LintResult) -> None:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Structure", "OK" if res.ok else "ERRORS")
    c2.metric("Operators", len(res.operators))
    c3.metric("Fields", len(res.fields))
    c4.metric("Registry", "all VERIFIED" if res.fully_verified else "has UNVERIFIED")
    for f in res.findings:
        text = f"**{f.message}**" + (f"  \n{f.hint}" if f.hint else "")
        {"ERROR": st.error, "WARNING": st.warning}.get(f.severity, st.info)(text)
    if res.ok and not res.findings:
        st.success("No findings.")


def ai_panel(key: str, system: str, user: str, button: str = "Ask the AI") -> str | None:
    """Show the prompt (always copyable); call the model if a key is configured."""
    with st.expander("Prompt (copy into any chat model if you prefer)"):
        st.caption("User message:")
        st.code(user, language="markdown")
        st.caption("System instructions (paste first in a new chat, or as custom instructions):")
        st.code(system, language="markdown")
    if not llm.is_configured():
        st.info("No API key set: copy the prompt above into your preferred AI chat, or add a key in Settings.")
        return st.session_state.get(f"out_{key}")
    if st.button(button, key=f"btn_{key}", type="primary"):
        with st.spinner("Thinking..."):
            st.session_state[f"out_{key}"] = llm.complete(system, user)
    return st.session_state.get(f"out_{key}")


def fnum(v, nd=2):
    return "-" if v is None else f"{v:.{nd}f}"


def opt_float(text: str):
    text = (text or "").strip()
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None
