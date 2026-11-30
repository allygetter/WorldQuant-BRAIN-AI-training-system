from pathlib import Path

import pytest

st_testing = pytest.importorskip("streamlit.testing.v1")
AppTest = st_testing.AppTest
ROOT = Path(__file__).resolve().parent.parent
PAGES = ["app.py"] + [f"pages/{p.name}" for p in sorted((ROOT / "pages").glob("*.py"))]


def run(page):
    at = AppTest.from_file(str(ROOT / page), default_timeout=30)
    at.run()
    return at


@pytest.mark.parametrize("page", PAGES)
def test_page_loads_without_exception(page):
    at = run(page)
    assert not at.exception, [e.value for e in at.exception]


def test_tracker_save_then_doctor_and_compare():
    from copilot import db
    at = run("pages/3_Experiment_Tracker.py")
    # fill the 'new experiment' form
    first = lambda widgets, label: [w for w in widgets if w.label == label][0]  # New-experiment form comes first
    first(at.text_area, "Alpha expression").set_value("rank(ts_delta(close, 5))")
    first(at.text_input, "Sharpe").set_value("1.4")
    first(at.text_input, "Turnover %").set_value("130")
    first(at.button, "Save experiment").click()
    at.run()
    assert not at.exception
    exps = db.list_experiments()
    assert exps and exps[0]["sharpe"] == 1.4 and exps[0]["turnover_pct"] == 130

    db.create_experiment({"expression": "rank(ts_delta(close, 10))", "sharpe": 1.3, "turnover_pct": 80,
                          "parent_id": exps[0]["id"]})
    for page in ("pages/4_Alpha_Doctor.py", "pages/5_Compare.py", "pages/6_Gold_Tracker.py", "app.py"):
        at = run(page)
        assert not at.exception, (page, [e.value for e in at.exception])


def test_research_lab_gate_and_prompt():
    at = run("pages/2_Research_Lab.py")
    build = [b for b in at.button if b.label == "Build prompt"][0]
    assert build.disabled  # required inputs missing
    for lab, val in [("Region", "USA"), ("Universe", "TOP3000"), ("Delay", "1"),
                     ("Neutralization", "Sector"), ("Decay", "4"), ("Truncation", "0.08")]:
        [t for t in at.text_input if t.label == lab][0].set_value(val)
    at.multiselect[0].set_value(["scl12_buzz"])  # fields
    at.run()
    build = [b for b in at.button if b.label == "Build prompt"][0]
    assert not build.disabled
    build.click()
    at.run()
    assert not at.exception
    assert "scl12_buzz" in at.session_state["lab_user"] and "Region" not in at.session_state["lab_user"][:0]
    assert "UNVERIFIED" in at.session_state["lab_system"]
