import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location(
    "token_audit", Path(__file__).resolve().parents[1] / "scripts" / "token_audit.py"
)
token_audit = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(token_audit)


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_counts_descriptions_bodies_and_references(tmp_path):
    write(tmp_path / "skills/a/SKILL.md", "---\nname: a\ndescription: " + "x" * 40 + "\n---\n" + "y" * 80)
    write(tmp_path / "skills/a/ref.md", "z" * 40)
    write(tmp_path / "agents/b.md", "---\nname: b\ndescription: " + "x" * 8 + "\n---\n" + "y" * 20)
    result = token_audit.audit(tmp_path)
    assert result["skills"]["a"] == {"description": 10, "body": 20, "references": 10}
    assert result["agents"]["b"] == {"description": 2, "body": 5}
    assert result["descriptions"] == 12


def test_file_without_frontmatter_is_all_body(tmp_path):
    write(tmp_path / "skills/c/SKILL.md", "y" * 40)
    assert token_audit.audit(tmp_path)["skills"]["c"] == {"description": 0, "body": 10, "references": 0}
