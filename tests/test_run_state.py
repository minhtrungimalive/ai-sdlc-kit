import json

from conftest import ROOT, py

STATE = ROOT / "skills" / "autopilot" / "run_state.py"


def rs(cwd, *a):
    return py(STATE, cwd, *a)


def test_resume_flow(tmp_path):
    code, out = rs(tmp_path, "start", "F01", "--size", "S")
    assert code == 0 and "frd" in out and "trd" not in out.split("phases:")[1].split("·")[0]
    rs(tmp_path, "phase", "frd", "done")
    assert "next: test-cases" in rs(tmp_path, "next")[1]
    rs(tmp_path, "decide", "Weekend limit 5 or 3?")
    assert "waiting for the human" in rs(tmp_path, "next")[1]
    rs(tmp_path, "decide", "Weekend limit 5 or 3?", "--answer", "5")
    assert "next: test-cases" in rs(tmp_path, "next")[1]
    rs(tmp_path, "phase", "test-cases", "blocked", "--note", "QC finding on AC3")
    assert "blocked: test-cases (QC finding on AC3)" in rs(tmp_path, "next")[1]


def test_budget_warning(tmp_path):
    (tmp_path / ".ai-sdlc").mkdir()
    (tmp_path / ".ai-sdlc/config.json").write_text(json.dumps({"budgets": {"XS": 1000}}))
    rs(tmp_path, "start", "F02", "--size", "XS")
    code, out = rs(tmp_path, "cost", "--tokens", "800")
    assert code == 0 and "80%" in out
    code, out = rs(tmp_path, "cost", "--tokens", "500")
    assert code == 1 and "OVER BUDGET" in out


def test_no_run(tmp_path):
    code, out = rs(tmp_path, "next")
    assert code == 1 and "no run in progress" in out
