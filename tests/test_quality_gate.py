import json
import subprocess
import sys
from pathlib import Path

QG = Path(__file__).resolve().parents[1] / "skills" / "clean-code" / "quality_gate.py"


def git(cwd, *a):
    subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True)


def setup(tmp_path, files):
    git(tmp_path, "init", "-q", "-b", "main")
    (tmp_path / "README.md").write_text("x")
    git(tmp_path, "add", "-A")
    git(tmp_path, "-c", "user.email=a@b", "-c", "user.name=t", "commit", "-qm", "init")
    git(tmp_path, "switch", "-qc", "feat")
    for name, body in files.items():
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(body)
    return tmp_path


def run(cwd, *args):
    r = subprocess.run(
        [sys.executable, str(QG), "--no-tools", "--json", *args], cwd=cwd, capture_output=True, text=True
    )
    return r.returncode, json.loads(r.stdout)


def test_clean_python_passes(tmp_path):
    code, out = run(setup(tmp_path, {"src/a.py": "def add(a, b):\n    return a + b\n"}))
    assert code == 0 and out["result"] == "PASS" and out["files"] == 1


def test_complex_and_debug_python_fails(tmp_path):
    branches = "".join(f"    if x == {i}:\n        return {i}\n" for i in range(12))
    body = "def f(x):\n" + branches + "    print(x)\n    return -1\n"
    code, out = run(setup(tmp_path, {"src/b.py": body}))
    msgs = " ".join(out["problems"])
    assert code == 1 and "complexity" in msgs and "debug leftover" in msgs


def test_long_file_and_console_log(tmp_path):
    js = "console.log('x')\n" + "const a = 1;\n" * 450
    code, out = run(setup(tmp_path, {"src/c.ts": js}))
    msgs = " ".join(out["problems"])
    assert code == 1 and "lines >" in msgs and "debug leftover" in msgs


def test_debug_allowed_in_tests_and_config(tmp_path):
    files = {
        "tests/test_x.py": "print('ok')\n",
        "src/d.py": "print('cli')\n",
        ".ai-sdlc/quality.json": json.dumps({"allow_debug_in": ["src/"]}),
    }
    code, out = run(setup(tmp_path, files))
    assert code == 0, out


def test_ignored_and_unchanged_files_not_checked(tmp_path):
    root = setup(tmp_path, {"generated/big.ts": "console.log(1)\n" * 500})
    code, out = run(root)
    assert code == 0 and out["files"] == 0


def test_tools_run_concurrently_in_stable_order(tmp_path):
    """Four slow fake tools (1 s each) must finish in well under 4 s and report in a fixed order."""
    import os
    import time

    files = {"package.json": "{}", "tsconfig.json": "{}", "src/a.ts": "export const a = 1;\n"}
    root = setup(tmp_path, files)
    bin_dir = root / "node_modules" / ".bin"
    bin_dir.mkdir(parents=True)
    for tool in ("prettier", "eslint", "tsc", "jscpd"):
        exe = bin_dir / tool
        exe.write_text("#!/bin/sh\nsleep 1\nexit 0\n")
        exe.chmod(0o755)
    start = time.time()
    r = subprocess.run(
        [sys.executable, str(QG), "--json"],
        cwd=root,
        capture_output=True,
        text=True,
        env={**os.environ, "PATH": os.environ["PATH"]},
    )
    elapsed = time.time() - start
    out = json.loads(r.stdout)
    assert [t["name"] for t in out["tools"]] == ["prettier", "eslint", "tsc", "jscpd"]
    assert all(t["status"] == "pass" for t in out["tools"])
    assert elapsed < 2.5, f"took {elapsed:.2f}s; sequential would be ≥ 4s"


def test_missing_base_branch_fails_instead_of_passing(tmp_path):
    """A repo on `master` checked with the default --base main must not PASS with 0 files."""
    root = setup(tmp_path, {"src/a.py": "def f():\n    print(1)\n"})
    git(root, "add", "-A")
    git(root, "-c", "user.email=a@b", "-c", "user.name=t", "commit", "-qm", "feat")
    git(root, "branch", "-m", "main", "master")
    r = subprocess.run([sys.executable, str(QG), "--no-tools"], cwd=root, capture_output=True, text=True)
    assert r.returncode == 2 and "base 'main'" in r.stderr
    assert run(root, "--base", "master")[0] == 1
