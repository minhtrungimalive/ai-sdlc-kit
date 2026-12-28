#!/usr/bin/env python3
"""Run behaviour scenarios headlessly with `claude -p` and score them against the rubric.

Usage: python3 evals/behaviour/run_evals.py --label after --model sonnet [--only id] [--dry-run]
Always exits 0: this is a report, not a gate. Each run is a full headless session and costs money.
"""

import argparse
import fnmatch
import json
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
EXAMPLE = REPO / "examples" / "english-speaking-app"


def load_scenarios(only):
    data = json.loads((HERE / "scenarios.json").read_text(encoding="utf-8"))
    items = data["scenarios"]
    return [s for s in items if not only or s["id"] == only]


def build_command(prompt, model):
    return [
        "claude",
        "-p",
        prompt,
        "--output-format",
        "json",
        "--plugin-dir",
        str(REPO),
        "--model",
        model,
        "--permission-mode",
        "acceptEdits",
        # the user's own CLAUDE.md and plugins (reply language, other skills) would skew the run and the regexes
        "--setting-sources",
        "project,local",
        # skills read their templates from the plugin folder, outside the copied project
        "--allowedTools",
        f"Read(/{REPO}/**)",
    ]


def prepare_workdir(scenario):
    work = Path(tempfile.mkdtemp(prefix=f"eval-{scenario['id']}-")) / "project"
    shutil.copytree(EXAMPLE, work)
    for name, content in scenario.get("setup", {}).get("files", {}).items():
        target = work / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    change = scenario.get("setup", {}).get("git_change")
    if change:
        make_git_change(work, change)
    return work


def git(cwd, *args):
    subprocess.run(
        ["git", "-c", "user.email=eval@local", "-c", "user.name=eval", *args], cwd=cwd, check=True, capture_output=True
    )


def make_git_change(work, files):
    """Commit the project on main, then add `files` as one commit on branch feat/change (a diff to review)."""
    git(work, "init", "-q", "-b", "main")
    git(work, "add", "-A")
    git(work, "commit", "-qm", "base")
    git(work, "switch", "-qc", "feat/change")
    for name, content in files.items():
        target = work / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
    git(work, "add", "-A")
    git(work, "commit", "-qm", "feat(quota): daily limit")


def run_claude(cmd, cwd, timeout):
    try:
        proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        return {"is_error": True, "result": "", "error": f"timeout after {timeout}s"}
    except FileNotFoundError:
        return {"is_error": True, "result": "", "error": "claude CLI not found"}
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"is_error": True, "result": proc.stdout, "error": proc.stderr[-500:]}


def run_error(payload):
    """A session that never ran (not logged in, API error) must not be scored as a behaviour failure."""
    if payload.get("error"):
        return payload["error"]
    if payload.get("is_error"):
        return (payload.get("result") or "is_error").strip()[:80]
    return None


def tree(root):
    root = Path(root)
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in root.rglob("*")
        if p.is_file() and ".git" not in p.relative_to(root).parts
    }


def changed_files(scenario, workdir):
    """Paths created, edited or deleted during the run: the workdir against the example plus the scenario's setup."""
    before = tree(EXAMPLE)
    setup = scenario.get("setup", {})
    for name, content in {**setup.get("files", {}), **(setup.get("git_change") or {})}.items():
        before[name] = content.encode("utf-8")
    after = tree(workdir)
    return {k for k in before.keys() | after.keys() if before.get(k) != after.get(k)}


def subagents_used(payload):
    by_type = (payload.get("subagent_stats") or {}).get("by_type") or {}
    return {name.split(":")[-1] for name, count in by_type.items() if count}


def apply_check(check, scenario, payload):
    """True/False for an auto check, None for a manual one or when the evidence is gone (workdir deleted)."""
    auto = check.get("auto")
    if not isinstance(auto, dict):
        return None
    text = payload.get("result") or ""
    kind = auto["type"]
    if kind == "regex":
        return (re.search(auto["pattern"], text) is not None) == auto["expect"]
    if kind == "count_max":
        return len(re.findall(auto["pattern"], text)) <= auto["max"]
    if kind == "subagent_used":
        return set(auto["agents"]) <= subagents_used(payload)
    workdir = payload.get("workdir")
    if kind == "file_changed" and workdir and Path(workdir).is_dir():
        hit = any(fnmatch.fnmatch(path, auto["path"]) for path in changed_files(scenario, workdir))
        return hit == auto["expect"]
    return None


def score(scenario, payload):
    results = {}
    manual = 0
    for check in scenario["checks"]:
        outcome = apply_check(check, scenario, payload)
        if outcome is None:
            manual += 1
        else:
            results[check["id"]] = outcome
    return results, manual


def save_result(label, scenario_id, payload):
    out_dir = HERE / "results" / label
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{scenario_id}.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def row(scenario, payload, seconds):
    checks, manual = score(scenario, payload)
    return {
        "id": scenario["id"],
        "passed": sum(checks.values()),
        "total": len(checks),
        "failed_checks": [k for k, v in checks.items() if not v],
        "manual": manual,
        "cost_usd": payload.get("total_cost_usd", payload.get("cost_usd", 0)) or 0,
        "seconds": seconds,
        "error": run_error(payload),
    }


def run_scenario(scenario, args):
    work = prepare_workdir(scenario)
    started = time.time()
    payload = run_claude(build_command(scenario["prompt"], args.model), work, args.timeout)
    payload["workdir"] = str(work)
    save_result(args.label, scenario["id"], payload)
    return row(scenario, payload, round(time.time() - started, 1))


def rescore_scenario(scenario, args):
    path = HERE / "results" / args.label / f"{scenario['id']}.json"
    payload = (
        json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"result": "", "error": "no saved result"}
    )
    return row(scenario, payload, 0)


def print_table(rows):
    print(f"{'scenario':26} {'auto':>6} {'manual':>7} {'cost_usd':>9}  failed")
    for r in rows:
        print(
            f"{r['id']:26} {r['passed']}/{r['total']:<4} {r['manual']:>7} {r['cost_usd']:>9.4f}  "
            f"{'ERROR ' + r['error'] if r['error'] else ','.join(r['failed_checks']) or '-'}"
        )
    print(f"total cost_usd: {sum(r['cost_usd'] for r in rows):.4f}")


def write_summary(label, model, rows, rescore):
    """Merge by scenario id, so `--only x` updates one row and keeps the rest; a rescore keeps the run's model."""
    path = HERE / "results" / label / "summary.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    merged = {r["id"]: r for r in old.get("rows", [])} | {r["id"]: r for r in rows}
    model = old.get("model", model) if rescore else model
    path.write_text(json.dumps({"label": label, "model": model, "rows": list(merged.values())}, indent=2), "utf-8")
    return path


def parse_args():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--label", default="run")
    p.add_argument("--model", default="sonnet")
    p.add_argument("--only")
    p.add_argument("--timeout", type=int, default=300)
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--rescore", action="store_true", help="re-score saved results/<label> without running claude")
    return p.parse_args()


def main():
    args = parse_args()
    scenarios = load_scenarios(args.only)
    (HERE / "results").mkdir(exist_ok=True)
    if args.dry_run:
        for s in scenarios:
            cmd = " ".join(json.dumps(c) for c in build_command(s["prompt"], args.model))
            print(f"[{s['id']}] cwd=<copy of {EXAMPLE.name}> {cmd}")
        return 0
    runner = rescore_scenario if args.rescore else run_scenario
    rows = [runner(s, args) for s in scenarios]
    print_table(rows)
    print(f"summary: {write_summary(args.label, args.model, rows, args.rescore)}")
    return 0


if __name__ == "__main__":
    main()
