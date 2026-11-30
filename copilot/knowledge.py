"""Document ingestion, chunking, registry import and TF-IDF search (docs + experiments + notes)."""
from __future__ import annotations

import io
import re
from pathlib import Path

from . import config, db

CHUNK_CHARS = 900
OVERLAP = 120
SUPPORTED = {".pdf", ".docx", ".txt", ".md", ".csv"}

_cache: dict = {"sig": None, "vec": None, "mat": None, "items": None}


# ------------------------------------------------------------------ extraction
def extract_text(name: str, data: bytes) -> str:
    ext = Path(name).suffix.lower()
    if ext in (".txt", ".md"):
        return data.decode("utf-8", errors="replace")
    if ext == ".csv":
        import pandas as pd
        df = pd.read_csv(io.BytesIO(data), dtype=str, keep_default_na=False)
        lines = []
        for _, r in df.iterrows():
            lines.append(" | ".join(f"{c}: {v}" for c, v in r.items() if str(v).strip()))
        return "\n".join(lines)
    if ext == ".docx":
        import docx
        d = docx.Document(io.BytesIO(data))
        parts = [p.text for p in d.paragraphs if p.text.strip()]
        for t in d.tables:
            for row in t.rows:
                parts.append(" | ".join(c.text.strip() for c in row.cells))
        return "\n".join(parts)
    if ext == ".pdf":
        import pymupdf  # PyMuPDF
        doc = pymupdf.open(stream=data, filetype="pdf")
        return "\n".join(f"[page {i + 1}]\n{p.get_text()}" for i, p in enumerate(doc))
    raise ValueError(f"Unsupported file type: {ext}")


def chunk_text(text: str, size: int = CHUNK_CHARS, overlap: int = OVERLAP) -> list[str]:
    text = re.sub(r"\n{3,}", "\n\n", text.strip())
    if not text:
        return []
    paras = [p.strip() for p in re.split(r"\n\s*\n|\n", text) if p.strip()]
    chunks, cur = [], ""
    for p in paras:
        while len(p) > size:  # hard-split very long paragraphs
            if cur:
                chunks.append(cur)
                cur = ""
            chunks.append(p[:size])
            p = p[size - overlap:]
        if len(cur) + len(p) + 1 <= size:
            cur = f"{cur}\n{p}" if cur else p
        else:
            chunks.append(cur)
            tail = cur[-overlap:] if overlap and cur else ""
            cur = f"{tail}\n{p}" if tail else p
    if cur:
        chunks.append(cur)
    return [c for c in chunks if c.strip()]


def ingest_file(name: str, data: bytes, category: str) -> tuple[int, int]:
    """Save the file under knowledge_base/<category>/ and index it. Returns (doc_id, n_chunks)."""
    text = extract_text(name, data)
    chunks = chunk_text(text)
    folder = config.KB_DIR / category
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / name
    path.write_bytes(data)
    did = db.add_document(name, category, str(path), Path(name).suffix.lower().lstrip("."), chunks)
    return did, len(chunks)


def ingest_text(title: str, text: str, category: str) -> tuple[int, int]:
    return ingest_file(f"{re.sub(r'[^A-Za-z0-9_.-]+', '_', title)}.txt", text.encode("utf-8"), category)


# ------------------------------------------------------------------ registry import
_ALIASES = {
    "name": ["name", "operator", "field", "id", "field_name", "operator_name"],
    "category": ["category", "type", "group"],
    "signature": ["signature", "syntax", "definition", "usage"],
    "description": ["description", "desc", "details", "documentation"],
    "dataset": ["dataset", "dataset_id", "dataset_name"],
    "frequency": ["frequency", "freq", "update_frequency"],
    "coverage_note": ["coverage", "coverage_note", "coverage_pct"],
    "min_args": ["min_args"], "max_args": ["max_args"],
}


def import_registry_df(df, kind: str, mark_verified: bool, source: str) -> int:
    """Import a DataFrame of operators/fields. Status is UNVERIFIED unless you say otherwise."""
    cols = {c.lower().strip(): c for c in df.columns}
    n = 0
    for _, r in df.iterrows():
        row = {}
        for target, aliases in _ALIASES.items():
            for a in aliases:
                if a in cols:
                    row[target] = r[cols[a]]
                    break
        if not str(row.get("name", "")).strip() or str(row.get("name")) == "nan":
            continue
        row["status"] = "VERIFIED" if mark_verified else "UNVERIFIED"
        row["source"] = source
        db.upsert_registry(kind, row)
        n += 1
    return n


# ------------------------------------------------------------------ search
def _experiment_text(e: dict) -> str:
    keys = ["category", "hypothesis", "expression", "fields", "problems", "ai_diagnosis",
            "proposed_modification", "modified_expression", "lesson", "retain", "tags", "error_message"]
    head = f"{e['exp_code']} {e.get('status', '')} sharpe={e.get('sharpe')} turnover={e.get('turnover_pct')}"
    return head + "\n" + "\n".join(f"{k}: {e[k]}" for k in keys if e.get(k))


def _build_items() -> list[dict]:
    items = [{"source": c["source"], "category": c["category"], "text": c["text"]} for c in db.all_chunks()]
    for e in db.list_experiments():
        items.append({"source": e["exp_code"], "category": "experiment", "text": _experiment_text(e)})
    for n in db.list_notes():
        items.append({"source": f"note: {n['title']}", "category": "research_notes",
                      "text": f"{n['title']}\n{n['body']}\n{n['tags']}"})
    return items


def search(query: str, k: int = 6, categories: list[str] | None = None) -> list[dict]:
    from sklearn.feature_extraction.text import TfidfVectorizer
    sig = db.corpus_signature()
    if _cache["sig"] != sig:
        items = _build_items()
        if not items:
            _cache.update(sig=sig, vec=None, mat=None, items=[])
        else:
            vec = TfidfVectorizer(token_pattern=r"[A-Za-z0-9_]+", lowercase=True,
                                  ngram_range=(1, 2), sublinear_tf=True)
            mat = vec.fit_transform([i["text"] for i in items])
            _cache.update(sig=sig, vec=vec, mat=mat, items=items)
    if not _cache["items"] or not query.strip():
        return []
    qv = _cache["vec"].transform([query])
    scores = (_cache["mat"] @ qv.T).toarray().ravel()
    toks = set(re.findall(r"[A-Za-z0-9_]{3,}", query.lower()))
    results = []
    for idx in scores.argsort()[::-1]:
        it = _cache["items"][idx]
        if categories and it["category"] not in categories:
            continue
        s = float(scores[idx])
        low = it["text"].lower()
        s += 0.15 * sum(1 for t in toks if "_" in t and t in low)  # exact identifier boost
        if s <= 0.01:
            continue
        results.append({**it, "score": round(s, 3)})
        if len(results) >= k * 3:
            break
    results.sort(key=lambda r: r["score"], reverse=True)
    return results[:k]
