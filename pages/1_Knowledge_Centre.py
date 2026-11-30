import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import pandas as pd
import streamlit as st

from copilot import config, db, knowledge, ui

ui.setup("Knowledge Centre", "📚")
st.title("📚 Knowledge Centre")
st.caption("Your documentation is the source of truth. Nothing is VERIFIED until you confirm it.")

tab_up, tab_lib, tab_search, tab_ops, tab_flds, tab_notes = st.tabs(
    ["Upload & index", "Library", "Search", "Operator registry", "Field registry", "Research notes"])

# ---------------------------------------------------------------- upload
with tab_up:
    cat = st.selectbox("Category", config.DOC_CATEGORIES)
    files = st.file_uploader("PDF, DOCX, CSV, TXT or MD", type=["pdf", "docx", "csv", "txt", "md"],
                             accept_multiple_files=True)
    if st.button("Index files", disabled=not files):
        for f in files:
            try:
                _, n = knowledge.ingest_file(f.name, f.getvalue(), cat)
                st.success(f"{f.name}: {n} chunks indexed in '{cat}'")
            except Exception as e:
                st.error(f"{f.name}: {e}")
    st.divider()
    st.markdown("**Paste text** (e.g. one operator's documentation, or a field description)")
    title = st.text_input("Title")
    body = st.text_area("Text", height=150)
    cat2 = st.selectbox("Category ", config.DOC_CATEGORIES, key="cat2")
    if st.button("Index pasted text", disabled=not (title and body)):
        _, n = knowledge.ingest_text(title, body, cat2)
        st.success(f"Indexed {n} chunks")

# ---------------------------------------------------------------- library
with tab_lib:
    docs = db.list_documents()
    if not docs:
        st.info("No documents yet.")
    for d in docs:
        c1, c2 = st.columns([6, 1])
        c1.write(f"**{d['name']}**  ·  {d['category']}  ·  {d['n_chunks']} chunks  ·  {d['added_at']}")
        if c2.button("Delete", key=f"deldoc{d['id']}"):
            db.delete_document(d["id"])
            st.rerun()

# ---------------------------------------------------------------- search
with tab_search:
    q = st.text_input("Search documents, past experiments and notes", placeholder="ts_regression syntax")
    cats = st.multiselect("Limit to", config.DOC_CATEGORIES + ["experiment"])
    if q:
        hits = knowledge.search(q, k=8, categories=cats or None)
        if not hits:
            st.warning("No matches. Upload documentation first.")
        for h in hits:
            with st.expander(f"{h['source']} · {h['category']} · score {h['score']}"):
                st.text(h["text"])

# ---------------------------------------------------------------- registries
def registry_tab(kind: str, cols: list[str], tab):
    with tab:
        rows = db.list_registry(kind)
        df = pd.DataFrame(rows, columns=cols) if rows else pd.DataFrame(columns=cols)
        st.caption("Edit cells, add rows at the bottom, set status to VERIFIED only after confirming in the "
                   "official documentation, then Save.")
        colcfg = {"status": st.column_config.SelectboxColumn("status", options=config.REG_STATUSES,
                                                             required=True)}
        if kind == "fields":
            colcfg["sparse"] = st.column_config.SelectboxColumn("sparse", options=["unknown", "yes", "no"])
        edited = st.data_editor(df, num_rows="dynamic", column_config=colcfg, key=f"ed_{kind}",
                                hide_index=True)
        if st.button("Save registry", key=f"save_{kind}"):
            old = set(df["name"].dropna()) if len(df) else set()
            new = set(edited["name"].dropna().astype(str).str.strip())
            for gone in old - new:
                db.delete_registry(kind, gone)
            for rec in edited.to_dict("records"):
                db.upsert_registry(kind, rec)
            st.success("Saved")
            st.rerun()
        st.divider()
        st.markdown("**Import from CSV** (e.g. an export of the operator list or data catalogue)")
        up = st.file_uploader("CSV", type=["csv"], key=f"imp_{kind}")
        verified = st.checkbox("These rows come straight from the official docs: mark VERIFIED",
                               key=f"ver_{kind}")
        if up and st.button("Import", key=f"impbtn_{kind}"):
            n = knowledge.import_registry_df(pd.read_csv(up, dtype=str), kind, verified, f"import: {up.name}")
            st.success(f"Imported {n} rows")
            st.rerun()
        st.download_button("Download as CSV", df.to_csv(index=False), f"{kind}.csv", key=f"dl_{kind}")


registry_tab("operators", db.OP_COLS, tab_ops)
registry_tab("fields", db.FIELD_COLS, tab_flds)

# ---------------------------------------------------------------- notes
with tab_notes:
    t = st.text_input("Note title", key="nt")
    b = st.text_area("Lesson / discovery", key="nb", height=120)
    tg = st.text_input("Tags (comma separated)", key="ntg")
    if st.button("Save note", disabled=not (t and b)):
        db.add_note(t, b, tg)
        st.success("Saved")
        st.rerun()
    for n in db.list_notes():
        with st.expander(f"{n['title']} · {n['created_at']}"):
            st.write(n["body"])
            st.caption(n["tags"])
            if st.button("Delete", key=f"delnote{n['id']}"):
                db.delete_note(n["id"])
                st.rerun()
