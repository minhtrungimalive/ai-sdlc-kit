from conftest import INDEX, py


def test_build_get_trace_refs(example):
    code, out = py(INDEX, example, "build")
    assert code == 0 and "indexed" in out
    code, out = py(INDEX, example, "get", "F01-AC7", "PRD#pricing")
    assert "exactly one succeeds" in out and "VND 19,000" in out
    code, out = py(INDEX, example, "trace", "F01-FR3")
    for x in ("G3", "F01-AC6", "F01-AC7", "F01-TC9", "backend/src/quota/", "quota.test.ts"):
        assert x in out, x
    code, out = py(INDEX, example, "refs", "STD-CON-01")
    assert "trd.md" in out


def test_unknown_id(example):
    py(INDEX, example, "build")
    code, out = py(INDEX, example, "get", "F99-AC1")
    assert "not found" in out


def test_get_rebuilds_an_index_older_than_the_specs(example):
    """Line numbers shift when a spec is edited; `get` must not print the old range."""
    import os
    import time

    py(INDEX, example, "build")
    frd = example / "docs/specs/features/F01-speaking-practice/frd.md"
    new_ac = "- **F01-AC0** (FR: F01-FR1) Given a, When b, Then c.\n- **F01-AC1**"
    frd.write_text(frd.read_text().replace("- **F01-AC1**", new_ac, 1))
    later = time.time() + 5
    os.utime(frd, (later, later))
    code, out = py(INDEX, example, "get", "F01-AC7")
    assert "exactly one succeeds" in out, out
