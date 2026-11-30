import pytest

from copilot import db, diagnostics, knowledge, linter, prompts

db.init_db()
OPS, FLD = db.registry_map("operators"), db.registry_map("fields")


def L(expr):
    return linter.lint(expr, OPS, FLD)


def codes(r):
    return {f.code for f in r.findings}


# ------------------------------------------------------------------ linter
def test_valid_expression_ok():
    r = L("rank(ts_rank(close, 252) - ts_rank(close, 21))")
    assert r.ok and r.operators == ["rank", "ts_rank"] and r.fields == ["close"]
    assert r.free_params == 2


def test_unbalanced():
    assert "unbalanced" in codes(L("rank(ts_mean(close, 5)"))
    assert "unbalanced" in codes(L("rank(close))"))


def test_missing_operator_and_operand():
    assert "missing_operator" in codes(L("rank(close) rank(volume)"))
    assert not L("close +").ok
    assert not L("* close").ok
    assert not L("ts_mean(close,, 5)").ok
    assert not L("ts_mean(close, 5,)").ok


def test_unknown_operator_flagged_not_assumed():
    r = L("magic_op(close, 5)")
    assert r.ok and "operator_not_in_registry" in codes(r)
    assert not r.fully_verified


def test_unknown_field_flagged():
    assert "field_not_in_registry" in codes(L("rank(clsoe)"))


def test_arity_unverified_is_warning_verified_is_error():
    r = L("ts_mean(close)")
    assert any(f.code == "arity" and f.severity == "WARNING" for f in r.findings)
    db.set_registry_status("operators", ["ts_mean"], "VERIFIED")
    r = linter.lint("ts_mean(close)", db.registry_map("operators"), FLD)
    assert any(f.code == "arity" and f.severity == "ERROR" for f in r.findings)
    db.set_registry_status("operators", ["ts_mean"], "UNVERIFIED")


def test_assignment_and_kwargs():
    r = L("x = ts_mean(close, 5); rank(x)")
    assert r.ok and "x" not in r.fields
    r = L("rank(ts_mean(close, 5), rate=0)")
    assert r.ok and "arity" not in codes(r)


def test_heuristics():
    assert "div_by_std" in codes(L("returns / ts_std(returns, 20)"))
    assert "div_by_std" not in codes(L("returns / max(ts_std(returns, 20), 0.0001)"))
    assert "overparameterized" in codes(L("rank(ts_mean(close,5)+ts_mean(close,10)+ts_mean(close,20)+ts_mean(close,60)+ts_mean(close,120))"))
    assert "no_cross_section" in codes(L("ts_mean(close, 5)"))
    assert "near_identity" in codes(L("rank(close)"))


def test_sparse_field_requires_fill_nan():
    db.upsert_registry("fields", {"name": "sparsef", "sparse": "yes", "status": "UNVERIFIED"})
    r = linter.lint("rank(sparsef)", OPS, db.registry_map("fields"))
    assert "sparse_unhandled" in codes(r)
    r = linter.lint("rank(fill_nan(sparsef, 0))", OPS, db.registry_map("fields"))
    assert "sparse_unhandled" not in codes(r)


def test_scale_lookbacks():
    e = "rank(ts_rank(close, 20) - ts_mean(close, 10))"
    assert linter.scale_lookbacks(e, 2, L(e)) == "rank(ts_rank(close, 40) - ts_mean(close, 20))"


def test_empty_and_badchar():
    assert not L("").ok and not L("rank(close) $").ok


# ------------------------------------------------------------------ diagnostics
def exp(**kw):
    base = {"expression": "rank(ts_delta(close, 5))", "neutralization": "", "decay": ""}
    return {**base, **kw}


def test_diagnose_inverted_and_single_mutation():
    d = diagnostics.diagnose(exp(sharpe=-1.2, turnover_pct=40))
    assert d[0].tag == "inverted_signal" and diagnostics.primary_mutation(d) == "invert"
    m = diagnostics.apply_mutation(exp(), "invert")
    assert m["expression"] == "-1 * (rank(ts_delta(close, 5)))"


def test_high_turnover_suggests_decay():
    d = diagnostics.diagnose(exp(sharpe=1.5, turnover_pct=140, decay="0"))
    assert any(x.tag == "excessive_turnover" for x in d)
    assert diagnostics.primary_mutation(d) == "add_decay"
    assert "decay to 2" in diagnostics.apply_mutation(exp(decay="0"), "add_decay")["settings"]


def test_single_metric_trap():
    d = diagnostics.diagnose(exp(sharpe=1.8, turnover_pct=150, drawdown_pct=30))
    assert any(x.tag == "single_metric_trap" for x in d)


def test_no_results_no_perf_diagnoses():
    assert diagnostics.diagnose(exp()) == []


def test_maturity_levels_are_distinct():
    lr = L("rank(close)")
    assert diagnostics.maturity(exp(), None).startswith("Unchecked")
    assert diagnostics.maturity(exp(), lr).startswith("Syntax-clean")
    good = exp(sharpe=1.3, fitness=0.9, turnover_pct=40, drawdown_pct=8)
    assert diagnostics.maturity(good, lr).startswith("Promising")
    assert diagnostics.maturity({**good, "platform_checks_passed": 1}, lr).startswith("Submission")
    assert diagnostics.maturity(exp(sharpe=0.2), lr).startswith("Simulated")
    assert not diagnostics.maturity(good, lr).startswith("Submission")  # never inferred


def test_compare_mixed_verdict():
    rows, text = diagnostics.compare(exp(sharpe=1.0, turnover_pct=80), exp(sharpe=1.2, turnover_pct=95))
    assert text.startswith("Mixed")
    assert {r["metric"]: r["verdict"] for r in rows} == {"Sharpe": "better", "Turnover %": "worse"}


# ------------------------------------------------------------------ db + knowledge
def test_experiment_crud_and_lineage():
    a = db.create_experiment({"expression": "rank(close)", "sharpe": "1.1", "category": "momentum"})
    b = db.create_experiment({"expression": "rank(volume)", "parent_id": a, "decay": 4})
    assert db.get_experiment(a)["exp_code"] == f"EXP-{a:04d}"
    assert [e["id"] for e in db.lineage(b)] == [a, b]
    db.update_experiment(a, {"sharpe": 1.5, "evil; DROP TABLE": "x"})
    assert db.get_experiment(a)["sharpe"] == 1.5
    db.delete_experiment(a)
    assert db.get_experiment(b)["parent_id"] is None


def test_chunking_and_search_finds_identifier():
    text = "intro\n\n" + "\n".join(f"line {i} about nothing" for i in range(200))
    assert all(len(c) <= 1100 for c in knowledge.chunk_text(text))
    knowledge.ingest_text("ops", "ts_regression(y, x, d) computes a rolling regression.\n\nrank(x) ranks.", "operators")
    knowledge.ingest_text("misc", "Weather is nice. Cats are cute. " * 30, "documentation")
    hits = knowledge.search("ts_regression syntax", k=3)
    assert hits and "ts_regression" in hits[0]["text"]


def test_search_includes_experiments_and_notes():
    db.create_experiment({"expression": "rank(zzqqword)", "lesson": "zzqqlesson persistence matters"})
    db.add_note("zzqqnote", "body about decay", "tag")
    srcs = {h["source"] for h in knowledge.search("zzqqlesson zzqqnote", k=5)}
    assert any(s.startswith("EXP-") for s in srcs) and any(s.startswith("note:") for s in srcs)


def test_registry_import_defaults_unverified():
    import pandas as pd
    n = knowledge.import_registry_df(pd.DataFrame({"Operator": ["foo_op"], "Description": ["d"]}), "operators", False, "t")
    assert n == 1 and db.registry_map("operators")["foo_op"]["status"] == "UNVERIFIED"


def test_prompts_contain_guardrails():
    sp = prompts.system_prompt(["sentiment_news"])
    assert "UNVERIFIED" in sp and "nws12_afterhsz_sl" in sp
    p = prompts.research_prompt("Generate alpha candidates", "sentiment", "", {"region": "X"}, ["close"], ["rank"], "", 3)
    assert "VERIFIED" in p and "Researcher's registry" in p


def test_extract_pdf_docx_csv(tmp_path):
    import io

    import docx
    import pymupdf as fitz
    pdf = fitz.open()
    pg = pdf.new_page()
    pg.insert_text((72, 72), "ts_decay_linear operator documentation sample")
    assert "ts_decay_linear" in knowledge.extract_text("a.pdf", pdf.tobytes())
    d = docx.Document()
    d.add_paragraph("scl12_buzz field description")
    buf = io.BytesIO()
    d.save(buf)
    assert "scl12_buzz" in knowledge.extract_text("a.docx", buf.getvalue())
    assert "name: foo" in knowledge.extract_text("a.csv", b"name,desc\nfoo,bar\n")
    with pytest.raises(ValueError):
        knowledge.extract_text("a.exe", b"x")
