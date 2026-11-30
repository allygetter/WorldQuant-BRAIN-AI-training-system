"""SQLite persistence: experiments, documents, registries, notes, settings."""
from __future__ import annotations

import csv
import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime

from . import config

EXP_TEXT = [
    "category", "hypothesis", "expression", "fields", "region", "universe", "delay",
    "neutralization", "decay", "truncation", "pasteurization", "other_settings", "status",
    "subuniverse_notes", "other_diagnostics", "checks_notes", "problems", "error_message",
    "ai_diagnosis", "proposed_modification", "modified_expression", "lesson", "retain", "tags",
]
EXP_NUM = [
    "sharpe", "fitness", "returns_pct", "turnover_pct", "drawdown_pct", "long_pct",
    "max_weight_pct", "subuniverse_sharpe", "self_corr", "ic",
]
EXP_INT = ["parent_id", "platform_checks_passed"]

OP_COLS = ["name", "category", "signature", "min_args", "max_args", "description", "status", "source", "notes"]
FIELD_COLS = ["name", "dataset", "description", "category", "frequency", "coverage_note", "sparse",
              "status", "source", "notes"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS experiments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    exp_code TEXT,
    created_at TEXT, updated_at TEXT,
    parent_id INTEGER,
    platform_checks_passed INTEGER DEFAULT 0,
    category TEXT, hypothesis TEXT, expression TEXT, fields TEXT,
    region TEXT, universe TEXT, delay TEXT, neutralization TEXT, decay TEXT, truncation TEXT,
    pasteurization TEXT, other_settings TEXT, status TEXT DEFAULT 'Pending',
    sharpe REAL, fitness REAL, returns_pct REAL, turnover_pct REAL, drawdown_pct REAL,
    long_pct REAL, max_weight_pct REAL, subuniverse_sharpe REAL, self_corr REAL, ic REAL,
    subuniverse_notes TEXT, other_diagnostics TEXT, checks_notes TEXT,
    problems TEXT, error_message TEXT, ai_diagnosis TEXT, proposed_modification TEXT,
    modified_expression TEXT, lesson TEXT, retain TEXT, tags TEXT
);
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, category TEXT, path TEXT,
    kind TEXT, n_chunks INTEGER, added_at TEXT
);
CREATE TABLE IF NOT EXISTS chunks (
    id INTEGER PRIMARY KEY AUTOINCREMENT, doc_id INTEGER, idx INTEGER, text TEXT
);
CREATE TABLE IF NOT EXISTS operators (
    name TEXT PRIMARY KEY, category TEXT, signature TEXT, min_args INTEGER, max_args INTEGER,
    description TEXT, status TEXT DEFAULT 'UNVERIFIED', source TEXT, notes TEXT, updated_at TEXT
);
CREATE TABLE IF NOT EXISTS fields (
    name TEXT PRIMARY KEY, dataset TEXT, description TEXT, category TEXT, frequency TEXT,
    coverage_note TEXT, sparse TEXT DEFAULT 'unknown', status TEXT DEFAULT 'UNVERIFIED',
    source TEXT, notes TEXT, updated_at TEXT
);
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT, title TEXT, body TEXT, tags TEXT
);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
"""


def now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@contextmanager
def conn():
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(config.DB_PATH)
    c.row_factory = sqlite3.Row
    try:
        yield c
        c.commit()
    finally:
        c.close()


def _num(v):
    if v is None or v == "":
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _int(v):
    if v is None or v == "":
        return None
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def init_db() -> None:
    with conn() as c:
        c.executescript(SCHEMA)
    _seed_registry("operators", OP_COLS)
    _seed_registry("fields", FIELD_COLS)


def _seed_registry(kind: str, cols: list[str]) -> None:
    with conn() as c:
        if c.execute(f"SELECT COUNT(*) FROM {kind}").fetchone()[0] > 0:
            return
    path = config.SEED_DIR / f"{kind}.csv"
    if not path.exists():
        return
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            upsert_registry(kind, row)


# --------------------------------------------------------------------------- experiments
def _clean_experiment(data: dict) -> dict:
    out: dict = {}
    for k, v in data.items():
        if k in EXP_TEXT:
            out[k] = "" if v is None else str(v).strip()
        elif k in EXP_NUM:
            out[k] = _num(v)
        elif k in EXP_INT:
            out[k] = _int(v)
    if "platform_checks_passed" in out and out["platform_checks_passed"] is None:
        out["platform_checks_passed"] = 0
    return out


def create_experiment(data: dict) -> int:
    d = _clean_experiment(data)
    d.setdefault("status", "Pending")
    d["created_at"] = d["updated_at"] = now()
    cols = ", ".join(d)
    ph = ", ".join("?" for _ in d)
    with conn() as c:
        cur = c.execute(f"INSERT INTO experiments ({cols}) VALUES ({ph})", list(d.values()))
        eid = cur.lastrowid
        c.execute("UPDATE experiments SET exp_code=? WHERE id=?", (f"EXP-{eid:04d}", eid))
    return eid


def update_experiment(eid: int, data: dict) -> None:
    d = _clean_experiment(data)
    if not d:
        return
    d["updated_at"] = now()
    sets = ", ".join(f"{k}=?" for k in d)
    with conn() as c:
        c.execute(f"UPDATE experiments SET {sets} WHERE id=?", [*d.values(), eid])


def get_experiment(eid: int) -> dict | None:
    with conn() as c:
        r = c.execute("SELECT * FROM experiments WHERE id=?", (eid,)).fetchone()
    return dict(r) if r else None


def list_experiments(status: str | None = None, category: str | None = None) -> list[dict]:
    q, args = "SELECT * FROM experiments WHERE 1=1", []
    if status:
        q += " AND status=?"
        args.append(status)
    if category:
        q += " AND category=?"
        args.append(category)
    q += " ORDER BY id DESC"
    with conn() as c:
        return [dict(r) for r in c.execute(q, args).fetchall()]


def delete_experiment(eid: int) -> None:
    with conn() as c:
        c.execute("UPDATE experiments SET parent_id=NULL WHERE parent_id=?", (eid,))
        c.execute("DELETE FROM experiments WHERE id=?", (eid,))


def lineage(eid: int) -> list[dict]:
    """Chain from the root ancestor down to this experiment."""
    chain, seen = [], set()
    cur = get_experiment(eid)
    while cur and cur["id"] not in seen:
        chain.append(cur)
        seen.add(cur["id"])
        cur = get_experiment(cur["parent_id"]) if cur.get("parent_id") else None
    return list(reversed(chain))


# --------------------------------------------------------------------------- documents
def add_document(name: str, category: str, path: str, kind: str, chunks: list[str]) -> int:
    with conn() as c:
        cur = c.execute(
            "INSERT INTO documents (name, category, path, kind, n_chunks, added_at) VALUES (?,?,?,?,?,?)",
            (name, category, path, kind, len(chunks), now()),
        )
        did = cur.lastrowid
        c.executemany(
            "INSERT INTO chunks (doc_id, idx, text) VALUES (?,?,?)",
            [(did, i, t) for i, t in enumerate(chunks)],
        )
    return did


def list_documents() -> list[dict]:
    with conn() as c:
        return [dict(r) for r in c.execute("SELECT * FROM documents ORDER BY id DESC").fetchall()]


def delete_document(did: int) -> None:
    with conn() as c:
        c.execute("DELETE FROM chunks WHERE doc_id=?", (did,))
        c.execute("DELETE FROM documents WHERE id=?", (did,))


def all_chunks() -> list[dict]:
    with conn() as c:
        rows = c.execute(
            "SELECT chunks.id, chunks.text, documents.name AS source, documents.category AS category "
            "FROM chunks JOIN documents ON documents.id = chunks.doc_id"
        ).fetchall()
    return [dict(r) for r in rows]


def corpus_signature() -> tuple:
    with conn() as c:
        a = c.execute("SELECT COUNT(*), COALESCE(MAX(id),0) FROM chunks").fetchone()
        b = c.execute("SELECT COUNT(*), COALESCE(MAX(updated_at),'') FROM experiments").fetchone()
        n = c.execute("SELECT COUNT(*), COALESCE(MAX(id),0) FROM notes").fetchone()
    return (tuple(a), tuple(b), tuple(n))


# --------------------------------------------------------------------------- registry
def _cols(kind: str) -> list[str]:
    return OP_COLS if kind == "operators" else FIELD_COLS


def upsert_registry(kind: str, row: dict) -> None:
    cols = _cols(kind)
    name = str(row.get("name", "")).strip()
    if not name:
        return
    vals = {}
    for c in cols:
        v = row.get(c)
        if v is None or (isinstance(v, float) and v != v):
            v = None
        vals[c] = v
    vals["name"] = name
    if kind == "operators":
        vals["min_args"] = _int(vals["min_args"])
        vals["max_args"] = _int(vals["max_args"])
    else:
        vals["sparse"] = (vals.get("sparse") or "unknown")
    vals["status"] = "VERIFIED" if str(vals.get("status") or "").upper() == "VERIFIED" else "UNVERIFIED"
    vals["updated_at"] = now()
    keys = list(vals)
    upd = ", ".join(f"{k}=excluded.{k}" for k in keys if k != "name")
    with conn() as c:
        c.execute(
            f"INSERT INTO {kind} ({', '.join(keys)}) VALUES ({', '.join('?' for _ in keys)}) "
            f"ON CONFLICT(name) DO UPDATE SET {upd}",
            list(vals.values()),
        )


def list_registry(kind: str) -> list[dict]:
    with conn() as c:
        return [dict(r) for r in c.execute(f"SELECT * FROM {kind} ORDER BY name").fetchall()]


def registry_map(kind: str) -> dict[str, dict]:
    return {r["name"]: r for r in list_registry(kind)}


def delete_registry(kind: str, name: str) -> None:
    with conn() as c:
        c.execute(f"DELETE FROM {kind} WHERE name=?", (name,))


def set_registry_status(kind: str, names: list[str], status: str, source: str | None = None) -> None:
    with conn() as c:
        for n in names:
            c.execute(f"UPDATE {kind} SET status=?, updated_at=? WHERE name=?", (status, now(), n))
            if source:
                c.execute(f"UPDATE {kind} SET source=? WHERE name=?", (source, n))


# --------------------------------------------------------------------------- notes + settings
def add_note(title: str, body: str, tags: str = "") -> int:
    with conn() as c:
        cur = c.execute("INSERT INTO notes (created_at, title, body, tags) VALUES (?,?,?,?)",
                        (now(), title.strip(), body.strip(), tags.strip()))
        return cur.lastrowid


def list_notes() -> list[dict]:
    with conn() as c:
        return [dict(r) for r in c.execute("SELECT * FROM notes ORDER BY id DESC").fetchall()]


def delete_note(nid: int) -> None:
    with conn() as c:
        c.execute("DELETE FROM notes WHERE id=?", (nid,))


def get_setting(key: str, default=None):
    with conn() as c:
        r = c.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    if not r:
        return default
    try:
        return json.loads(r["value"])
    except (TypeError, ValueError):
        return default


def set_setting(key: str, value) -> None:
    with conn() as c:
        c.execute("INSERT INTO settings (key, value) VALUES (?,?) "
                  "ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, json.dumps(value)))
