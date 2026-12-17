import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "english-speaking-app"
LINT = ROOT / "skills" / "spec-tools" / "spec_lint.py"
INDEX = ROOT / "skills" / "spec-tools" / "spec_index.py"
SYNC = ROOT / "skills" / "spec-sync" / "spec_sync.py"
PLAN = ROOT / "skills" / "review" / "plan_vs_diff.py"


def py(script, cwd, *args):
    r = subprocess.run([sys.executable, str(script), *args], cwd=cwd, capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


@pytest.fixture
def example(tmp_path):
    dst = tmp_path / "app"
    shutil.copytree(EXAMPLE, dst)
    return dst
