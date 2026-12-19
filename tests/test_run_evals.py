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
