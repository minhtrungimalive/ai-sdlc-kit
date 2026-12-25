from conftest import LINT, py

FRD = "docs/specs/features/F01-speaking-practice/frd.md"


def lint(cwd, *a):
    return py(LINT, cwd, "--root", "docs/specs", *a)


def edit(cwd, rel, old, new):
    p = cwd / rel
    t = p.read_text(encoding="utf-8")
    assert old in t, old
    p.write_text(t.replace(old, new, 1), encoding="utf-8")


def test_example_has_only_the_planted_hole(example):
    code, out = lint(example, "--tests", "tests", "--strict-tests")
    assert code == 1 and "F01-AC8 has no automated test" in out and "1 error(s)" in out


def test_clean_after_adding_test(example):
    (example / "tests" / "history.test.ts").write_text('it.todo("F01-AC8 history newest first")\n')
    code, out = lint(example, "--tests", "tests", "--strict-tests", "--matrix")
    assert code == 0, out
    assert (example / "docs/specs/TRACEABILITY.md").exists()


def test_fr_without_goal(example):
    edit(example, FRD, "(Asia/Ho_Chi_Minh). (goal: G3)", "(Asia/Ho_Chi_Minh).")
    code, out = lint(example)
    assert code == 1 and "F01-FR3 does not trace to a PRD goal" in out


def test_multiline_ac_is_valid(example):
    edit(
        example,
        FRD,
        "- **F01-AC8** (FR: F01-FR4) Given a scored attempt, When",
        "- **F01-AC8** (FR: F01-FR4) Given a scored attempt,\n  When",
    )
    code, out = lint(example)
    assert "F01-AC8 is not written as Given" not in out, out


def test_placeholder_and_open_question(example):
    edit(example, FRD, "## Business rules", "## Business rules\n- Retry policy TBD")
    edit(example, FRD, "## Open questions\n- none", "## Open questions\n- Who owns streak reset?")
    code, out = lint(example)
    assert "placeholder" in out and "open question" in out and code == 1


def test_ac_without_test_case(example):
    edit(
        example,
        "docs/specs/features/F01-speaking-practice/test-cases.md",
        "| F01-TC10 | F01-AC8 |",
        "| F01-TC10 | F01-AC7 |",
    )
    code, out = lint(example)
    assert "F01-AC8 has no test case" in out


def test_stale_source_blocks(example):
    edit(example, "upstream/notion-prd-export.md", "VND 19,000", "VND 29,000")
    py(__import__("conftest").SYNC, example, "check")
    code, out = lint(example)
    assert code == 1 and "stale" in out


def test_constitution_requires_check(example):
    (example / "docs/specs/CONSTITUTION.md").write_text(
        "# Constitution\n- **C1** MUST use PostgreSQL for money and quotas\n"
    )
    code, out = lint(example)
    assert "Constitution check" in out and code == 1
    edit(
        example,
        "docs/specs/TRD.md",
        "## Open questions",
        "## Constitution check\n| C1 | ✅ PostgreSQL 16 |\n\n## Open questions",
    )
    code, out = lint(example)
    assert "Constitution" not in out, out


def test_change_proposal_unknown_id(example):
    (example / "docs/specs/changes").mkdir()
    (example / "docs/specs/changes/CHG-001-weekend.md").write_text(
        "---\nstatus: proposed\n---\n# CHG-001\n## MODIFIED\n- F01-FR3 weekend limit 5\n- F01-FR9 does not exist\n"
    )
    code, out = lint(example)
    assert "MODIFIED F01-FR9 does not exist" in out and "F01-FR3 does not exist" not in out


def test_module_prefixed_feature(example):
    edit(
        example,
        "docs/specs/PRD.md",
        "| F02 | Daily streak",
        "| PAY-F0101 | Checkout | P0 | G3 | |\n| F02 | Daily streak",
    )
    code, out = lint(example)
    assert "PAY-F0101 has no folder" in out


def _add_unspecified_feature(example):
    edit(
        example,
        "docs/specs/PRD.md",
        "| F02 | Daily streak",
        "| F03 | Leaderboard | P1 | G1 | |\n| F02 | Daily streak",
    )


def test_feature_without_folder_is_a_warning_before_frd(example):
    """Gate 1 must be passable: feature folders are created in the FRD phase."""
    _add_unspecified_feature(example)
    code, out = lint(example)
    assert "WARN" in out and "F03 has no folder" in out
    assert "ERROR  docs/specs/PRD.md: F03 has no folder" not in out


def test_feature_without_folder_is_an_error_when_strict(example):
    _add_unspecified_feature(example)
    code, out = lint(example, "--strict-features")
    assert code == 1
    assert "F03 has no folder" in out and "ERROR" in out


def test_feature_named_like_later_is_still_linted(example):
    """Only a cell that says deferred/later skips a feature; "Collateral" in a name must not."""
    edit(
        example,
        "docs/specs/PRD.md",
        "| F02 | Daily streak",
        "| F04 | Collateral top-up | P0 | G1 | |\n| F02 | Daily streak",
    )
    code, out = lint(example)
    assert "F04 has no folder" in out
    assert "F02 has no folder" not in out  # still deferred


def test_code_spans_and_line_breaks_are_not_placeholders(example):
    edit(example, FRD, "## Business rules", "## Business rules\n- `save()` returns `Promise<void>`; one<br>two")
    code, out = lint(example)
    assert "placeholder" not in out, out
    edit(example, FRD, "## Business rules", "## Business rules\n- Owner: <team name>")
    assert "placeholder" in lint(example)[1]
