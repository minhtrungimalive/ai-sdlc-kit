"""Behaviour table for hooks/guard.py. Run: python3 -m pytest tests"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

GUARD = Path(__file__).resolve().parents[1] / "hooks" / "guard.py"


def run(tool, cwd=None, **tool_input):
    p = subprocess.run(
        [sys.executable, str(GUARD)],
        input=json.dumps({"tool_name": tool, "tool_input": tool_input}),
        capture_output=True,
        text=True,
        cwd=cwd,
    )
    return p.returncode


BLOCK = [
    ("Read", {"file_path": "/p/.env"}),
    ("Read", {"file_path": "/p/config/.env.production"}),
    ("Read", {"file_path": "/home/u/.ssh/id_rsa"}),
    ("Edit", {"file_path": "certs/server.key"}),
    ("Grep", {"pattern": "KEY", "path": ".env"}),
    ("Glob", {"pattern": "**/.env.local"}),
    ("Bash", {"command": "cat .env"}),
    ("Bash", {"command": "cat ./.env.local"}),
    ("Bash", {"command": "less config/.env"}),
    ("Bash", {"command": "node -e \"console.log(require('fs').readFileSync('.env','utf8'))\""}),
    ("Bash", {"command": "python3 -c \"print(open('.env').read())\""}),
    ("Bash", {"command": "grep API .env"}),
    ("Bash", {"command": "source .env && npm start"}),
    ("Bash", {"command": "cp .env /tmp/x"}),
    ("Bash", {"command": "printenv"}),
    ("Bash", {"command": "printenv OPENAI_API_KEY"}),
    ("Read", {"file_path": "/p/.env.production.local"}),
    ("Bash", {"command": "cat .env.development.local"}),
    ("Bash", {"command": "env | grep KEY"}),
    ("Bash", {"command": "export | grep KEY"}),
    ("Bash", {"command": "declare -x"}),
    ("Bash", {"command": "echo $OPENAI_API_KEY"}),
    ("Bash", {"command": "git push origin main"}),
    ("Bash", {"command": "git push origin HEAD:main"}),
    ("Bash", {"command": "git -c core.x=y push origin main"}),
    ("Bash", {"command": "git push --force origin feat/x"}),
    ("Bash", {"command": "git push origin +feat/x"}),
]

ALLOW = [
    ("Read", {"file_path": "/p/.env.example"}),
    ("Read", {"file_path": "/p/.env.production.local.example"}),
    ("Read", {"file_path": "/p/src/environment.ts"}),
    ("Read", {"file_path": "/p/src/env.ts"}),
    ("Bash", {"command": "cp .env.example .env"}),
    ("Bash", {"command": "npm test && git status"}),
    ("Bash", {"command": "ls src/environment && npm run build"}),
    ("Bash", {"command": "git push -u origin feat/quota"}),
    ("Bash", {"command": "git -c core.x=y push -u origin feat/quota"}),
    ("Bash", {"command": "python3 scripts/check.py --env staging"}),
    ("Grep", {"pattern": "process.env", "path": "src"}),
]


@pytest.mark.parametrize("tool,ti", BLOCK)
def test_blocks(tool, ti):
    assert run(tool, **ti) == 2


@pytest.mark.parametrize("tool,ti", ALLOW)
def test_allows(tool, ti):
    assert run(tool, **ti) == 0


def _repo(tmp_path, branch):
    subprocess.run(["git", "init", "-q", "-b", branch], cwd=tmp_path, check=True)
    return tmp_path


def test_bare_push_on_main_blocked(tmp_path):
    assert run("Bash", cwd=_repo(tmp_path, "main"), command="git push") == 2


def test_bare_push_on_feature_allowed(tmp_path):
    assert run("Bash", cwd=_repo(tmp_path, "feat/x"), command="git push") == 0


def _commit_with(tmp_path, gitleaks_exit):
    """Run a commit through the guard with a PATH that holds only a fake gitleaks, or none."""
    if gitleaks_exit is not None:
        fake = tmp_path / "gitleaks"
        fake.write_text(f"#!/bin/sh\nexit {gitleaks_exit}\n")
        fake.chmod(0o755)
    p = subprocess.run(
        [sys.executable, str(GUARD)],
        input=json.dumps({"tool_name": "Bash", "tool_input": {"command": "git commit -m x"}}),
        capture_output=True,
        text=True,
        env={"PATH": str(tmp_path)},
    )
    return p.returncode, p.stderr


def test_commit_blocked_without_gitleaks(tmp_path):
    code, reason = _commit_with(tmp_path, None)
    assert code == 2
    assert "not installed" in reason


@pytest.mark.parametrize("gitleaks_exit,expected", [(0, 0), (1, 2), (126, 2)])
def test_commit_follows_gitleaks(tmp_path, gitleaks_exit, expected):
    # 1 = secrets found; any other failure means the scan did not run, which is no pass either
    assert _commit_with(tmp_path, gitleaks_exit)[0] == expected
