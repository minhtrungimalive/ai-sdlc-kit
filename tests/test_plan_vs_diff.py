import subprocess

from conftest import PLAN, py

TRD = "docs/specs/features/F01-speaking-practice/trd.md"


def git(cwd, *a):
    subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True)


def test_unplanned_file_is_flagged(example):
    git(example, "init", "-q", "-b", "main")
    git(example, "add", "-A")
    git(example, "-c", "user.email=a@b", "-c", "user.name=t", "commit", "-qm", "init")
    git(example, "switch", "-qc", "feat")
    for f in ("backend/src/quota/q.ts", "backend/src/payments/p.ts"):
        (example / f).parent.mkdir(parents=True, exist_ok=True)
        (example / f).write_text("x")
    git(example, "add", "-A")
    git(example, "-c", "user.email=a@b", "-c", "user.name=t", "commit", "-qm", "f")
    code, out = py(PLAN, example, TRD, "main")
    assert code == 1 and "`backend/src/payments/p.ts`" in out
    assert "- [ ] `backend/src/quota/`" not in out  # planned and touched


def test_missing_base_is_an_error_not_zero_unplanned_files(example):
    git(example, "init", "-q", "-b", "master")
    git(example, "add", "-A")
    git(example, "-c", "user.email=a@b", "-c", "user.name=t", "commit", "-qm", "init")
    code, out = py(PLAN, example, TRD, "main")
    assert code == 2 and "cannot diff against base 'main'" in out


def test_planned_dotfile_keeps_its_leading_dot(tmp_path):
    import importlib.util

    spec = importlib.util.spec_from_file_location("plan_vs_diff", PLAN)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    trd = tmp_path / "trd.md"
    trd.write_text("| F01-FR1 | `.github/workflows/ci.yml` | `./src/a.ts` |\n")
    plan = mod.planned(trd)
    assert plan == [".github/workflows/ci.yml", "src/a.ts"]
    assert mod.compare(plan, [".github/workflows/ci.yml", "src/a.ts"]) == ([], [])
