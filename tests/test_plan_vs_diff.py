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
