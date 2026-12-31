"""The kit's own CI and the CI it hands to projects follow STD-SEC-09 and STD-SEC-10."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = [*ROOT.glob(".github/workflows/*.yml"), ROOT / "templates/project-ci.yml"]
# without comment lines, so that a scanner named only in a comment does not count
PROJECT_CI = re.sub(r"(?m)^\s*#.*$", "", (ROOT / "templates/project-ci.yml").read_text())


@pytest.mark.parametrize("path", WORKFLOWS, ids=lambda p: p.name)
def test_actions_are_pinned_by_commit(path):
    used = re.findall(r"uses:\s*(\S+)", path.read_text())
    assert used
    assert [u for u in used if not re.search(r"@[0-9a-f]{40}$", u)] == []


@pytest.mark.parametrize("tool", ["gitleaks", "semgrep", "osv-scanner"])
def test_project_ci_runs_every_scanner(tool):
    assert tool in PROJECT_CI


def test_project_ci_has_no_step_that_may_fail():
    assert "continue-on-error" not in PROJECT_CI
    assert "|| true" not in PROJECT_CI
