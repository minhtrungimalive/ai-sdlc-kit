import importlib.util

from conftest import ROOT

spec = importlib.util.spec_from_file_location("run_evals", ROOT / "evals" / "behaviour" / "run_evals.py")
run_evals = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_evals)


def test_session_that_never_ran_is_an_error_not_a_failure():
    assert run_evals.run_error({"is_error": True, "result": "Not logged in · Please run /login"}).startswith(
        "Not logged in"
    )
    assert run_evals.run_error({"error": "timeout after 300s"}) == "timeout after 300s"
    assert run_evals.run_error({"is_error": False, "result": "ok"}) is None


def test_runs_isolated_from_user_settings():
    cmd = run_evals.build_command("hi", "sonnet")
    assert cmd[cmd.index("--setting-sources") + 1] == "project,local"


def test_subagent_used_reads_subagent_stats():
    check = {"auto": {"type": "subagent_used", "agents": ["code-reviewer", "security-reviewer"]}}
    ran = {"subagent_stats": {"by_type": {"ai-sdlc-kit:code-reviewer": 1, "ai-sdlc-kit:security-reviewer": 1}}}
    only_one = {"subagent_stats": {"by_type": {"ai-sdlc-kit:code-reviewer": 1}}}
    assert run_evals.apply_check(check, {}, ran) is True
    assert run_evals.apply_check(check, {}, only_one) is False


def test_file_changed_compares_workdir_with_example_and_setup(tmp_path):
    scenario = {"setup": {"files": {"docs/specs/features/F09/frd.md": "x"}}}
    work = tmp_path / "project"
    run_evals.shutil.copytree(run_evals.EXAMPLE, work)
    (work / "docs/specs/features/F09").mkdir(parents=True)
    (work / "docs/specs/features/F09/frd.md").write_text("x")
    prd = {"auto": {"type": "file_changed", "path": "docs/specs/PRD.md", "expect": False}}
    payload = {"workdir": str(work)}
    assert run_evals.apply_check(prd, scenario, payload) is True  # setup file is not a change
    (work / "docs/specs/PRD.md").write_text("edited")
    assert run_evals.apply_check(prd, scenario, payload) is False
    assert run_evals.apply_check(prd, scenario, {"workdir": str(tmp_path / "gone")}) is None


def test_summary_keeps_other_scenarios_and_the_run_model(tmp_path, monkeypatch):
    import json

    monkeypatch.setattr(run_evals, "HERE", tmp_path)
    run_evals.write_summary("l", "sonnet", [{"id": "a", "passed": 1}, {"id": "b", "passed": 1}], rescore=False)
    path = run_evals.write_summary("l", "opus", [{"id": "b", "passed": 2}], rescore=True)
    saved = json.loads(path.read_text())
    assert saved["model"] == "sonnet"
    assert [(r["id"], r["passed"]) for r in saved["rows"]] == [("a", 1), ("b", 2)]
