import json

from conftest import ROOT, py

STATE = ROOT / "skills" / "autopilot" / "run_state.py"


def rs(cwd, *a):
    return py(STATE, cwd, *a)


def test_resume_flow(tmp_path):
    code, out = rs(tmp_path, "start", "F01", "--size", "S")
    assert code == 0 and "frd" in out and "trd" not in out.split("phases:")[1].split("·")[0]
    rs(tmp_path, "phase", "frd", "done")
    assert "next: tdd-build" in rs(tmp_path, "next")[1]
    rs(tmp_path, "decide", "Weekend limit 5 or 3?")
    assert "waiting for the human" in rs(tmp_path, "next")[1]
    rs(tmp_path, "decide", "Weekend limit 5 or 3?", "--answer", "5")
    assert "next: tdd-build" in rs(tmp_path, "next")[1]
    rs(tmp_path, "phase", "tdd-build", "blocked", "--note", "AC3 is ambiguous")
    assert "blocked: tdd-build (AC3 is ambiguous)" in rs(tmp_path, "next")[1]


def test_budget_warning(tmp_path):
    (tmp_path / ".ai-sdlc").mkdir()
    (tmp_path / ".ai-sdlc/config.json").write_text(json.dumps({"budgets": {"XS": 1000}}))
    rs(tmp_path, "start", "F02", "--size", "XS")
    code, out = rs(tmp_path, "cost", "--tokens", "800")
    assert code == 0 and "80%" in out
    code, out = rs(tmp_path, "cost", "--tokens", "500")
    assert code == 1 and "OVER BUDGET" in out


def test_every_phase_names_a_skill(tmp_path):
    """`next: <phase>` tells the agent what to run, so a merged or renamed skill must not linger here."""
    phases = set()
    for args in (["--size", "L"], ["--size", "M"], ["--size", "M", "--flow", "lite"]):
        rs(tmp_path, "start", "F01", *args)
        phases |= set(json.loads((tmp_path / ".ai-sdlc/state.json").read_text())["phases"])
    skills = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
    assert phases - skills == {"gap-check"}  # a step of autopilot itself (lite flow)


def test_no_run(tmp_path):
    code, out = rs(tmp_path, "next")
    assert code == 1 and "no run in progress" in out


def test_phase_times_measure_waves(tmp_path, monkeypatch):
    rs(tmp_path, "start", "F03", "--size", "S")
    for stamp, name, status in [
        ("2026-12-19T08:00:00+00:00", "frd", "running"),
        ("2026-12-19T08:10:00+00:00", "frd", "done"),
        ("2026-12-19T08:10:00+00:00", "tdd-build", "running"),
        ("2026-12-19T08:25:30+00:00", "tdd-build", "done"),
    ]:
        monkeypatch.setenv("RUN_STATE_NOW", stamp)
        rs(tmp_path, "phase", name, status)
    code, out = rs(tmp_path, "times")
    assert code == 0
    assert "frd: 10m 0s" in out
    assert "tdd-build: 15m 30s" in out
    assert "wall clock: 25m 30s" in out


def test_overlapping_phases_show_parallel_saving(tmp_path, monkeypatch):
    rs(tmp_path, "start", "F04", "--size", "M")
    for stamp, name, status in [
        ("2026-12-19T09:00:00+00:00", "tdd-build", "running"),
        ("2026-12-19T09:00:00+00:00", "trd", "running"),
        ("2026-12-19T09:20:00+00:00", "trd", "done"),
        ("2026-12-19T09:30:00+00:00", "tdd-build", "done"),
    ]:
        monkeypatch.setenv("RUN_STATE_NOW", stamp)
        rs(tmp_path, "phase", name, status)
    out = rs(tmp_path, "times")[1]
    assert "wall clock: 30m 0s · sum of phases: 50m 0s · saved by parallel waves: 20m 0s" in out


def test_lite_flow_skips_spec_writing(tmp_path):
    code, out = rs(tmp_path, "start", "F05", "--size", "M", "--flow", "lite")
    assert code == 0
    phases = out.split("phases:")[1].split("·")[0]
    assert [p.strip() for p in phases.split(",")] == ["spec-sync", "gap-check", "tdd-build", "review", "ship"]
    assert "next: spec-sync" in rs(tmp_path, "next")[1]
    assert "flow lite" in rs(tmp_path, "show")[1]


def test_full_flow_is_the_default(tmp_path):
    rs(tmp_path, "start", "F06", "--size", "S")
    assert "flow full" in rs(tmp_path, "show")[1]


def test_done_without_running_is_reported_untimed(tmp_path):
    rs(tmp_path, "start", "F06", "--size", "M", "--flow", "lite")
    rs(tmp_path, "phase", "spec-sync", "running")
    rs(tmp_path, "phase", "spec-sync", "done")
    assert "never marked running" in rs(tmp_path, "phase", "gap-check", "done")[1]
    out = rs(tmp_path, "times")[1]
    assert "gap-check: not timed (never marked running)" in out
    assert "spec-sync: not timed" not in out


def test_rerun_phase_never_reports_negative_time(tmp_path, monkeypatch):
    def at(minute, *a):
        monkeypatch.setenv("RUN_STATE_NOW", f"2026-01-01T10:{minute:02d}:00+00:00")
        return rs(tmp_path, *a)[1]

    at(0, "start", "F01", "--size", "S")
    at(0, "phase", "tdd-build", "running")
    at(1, "phase", "tdd-build", "done")
    at(5, "phase", "tdd-build", "running")  # review sent it back
    assert "-" not in at(6, "times").split("wall")[0].replace("tdd-build", "")
    at(7, "phase", "tdd-build", "done")
    assert "tdd-build: 2m 0s" in at(7, "times")
