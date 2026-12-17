import json
import subprocess
import sys
from pathlib import Path

PC = Path(__file__).resolve().parents[1] / "skills" / "perf-optimize" / "perf_check.py"

K6 = {
    "metrics": {
        "http_req_duration": {"avg": 900, "p(95)": 3100, "p(90)": 2500},
        "http_req_failed": {"passes": 0, "fails": 1000, "value": 0.002},
    }
}
K6_HANDLE = {
    "metrics": {
        "http_req_duration": {"type": "trend", "values": {"p(95)": 5200}},
        "http_req_failed": {"type": "rate", "values": {"rate": 0.0}},
    }
}
LHR = {
    "audits": {"largest-contentful-paint": {"numericValue": 2100}, "cumulative-layout-shift": {"numericValue": 0.02}},
    "categories": {"performance": {"score": 0.93}},
}
BUDGET = {
    "k6": {"http_req_duration.p(95)": 4000, "http_req_failed.rate": 0.01},
    "lighthouse": {"largest-contentful-paint": 2500, "performance-score": 0.9},
    "regression_pct": 10,
}


def run(tmp, *args):
    r = subprocess.run([sys.executable, str(PC), "--json", *args], cwd=tmp, capture_output=True, text=True)
    return r.returncode, (json.loads(r.stdout) if r.stdout.strip().startswith("{") else r.stdout)


def w(tmp, name, data):
    p = tmp / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data))
    return str(p)


def test_within_budget_passes(tmp_path):
    w(tmp_path, ".ai-sdlc/perf-budget.json", BUDGET)
    code, out = run(tmp_path, "--k6", w(tmp_path, "k6.json", K6), "--lighthouse", w(tmp_path, "lhr.json", LHR))
    assert code == 0 and out["result"] == "PASS"


def test_handle_summary_format_over_budget(tmp_path):
    w(tmp_path, ".ai-sdlc/perf-budget.json", BUDGET)
    code, out = run(tmp_path, "--k6", w(tmp_path, "k6.json", K6_HANDLE))
    row = next(r for r in out["rows"] if r["metric"] == "http_req_duration.p(95)")
    assert code == 1 and row["status"] == "over budget"


def test_regression_against_baseline(tmp_path):
    w(tmp_path, ".ai-sdlc/perf-budget.json", BUDGET)
    w(tmp_path, ".ai-sdlc/perf-baseline.json", {"k6": {"http_req_duration.p(95)": 2500}})
    code, out = run(tmp_path, "--k6", w(tmp_path, "k6.json", K6))
    row = next(r for r in out["rows"] if r["metric"] == "http_req_duration.p(95)")
    assert code == 1 and row["status"].startswith("regressed")


def test_score_lower_is_worse(tmp_path):
    w(tmp_path, ".ai-sdlc/perf-budget.json", BUDGET)
    bad = json.loads(json.dumps(LHR))
    bad["categories"]["performance"]["score"] = 0.7
    code, out = run(tmp_path, "--lighthouse", w(tmp_path, "lhr.json", bad))
    assert code == 1


def test_no_input_is_not_a_pass(tmp_path):
    code, out = run(tmp_path)
    assert code == 2


def test_save_baseline(tmp_path):
    run(tmp_path, "--k6", w(tmp_path, "k6.json", K6), "--save-baseline")
    base = json.loads((tmp_path / ".ai-sdlc/perf-baseline.json").read_text())
    assert base["k6"]["http_req_duration.p(95)"] == 3100
