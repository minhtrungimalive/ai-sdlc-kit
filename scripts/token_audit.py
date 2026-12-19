#!/usr/bin/env python3
"""Estimate the kit's instruction cost in tokens (characters / 4).

Usage: python3 scripts/token_audit.py [--root .] [--json]

Reports:
  descriptions  skill + agent `description` fields (always in context)
  skill_bodies  every SKILL.md minus frontmatter (paid when a skill loads)
  agent_bodies  every agent prompt minus frontmatter (paid per spawn)
  references    other text files inside skills/ (read on demand)
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

TEXT_SUFFIXES = {".md", ".json", ".yaml", ".yml", ".txt"}
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---\n?", re.S)


def tokens(text: str) -> int:
    return round(len(text) / 4)


def split_frontmatter(text: str) -> tuple[str, str]:
    match = FRONTMATTER.match(text)
    if not match:
        return "", text
    return match.group(1), text[match.end() :]


def description(frontmatter: str) -> str:
    for line in frontmatter.splitlines():
        if line.startswith("description:"):
            return line.split(":", 1)[1].strip()
    return ""


def audit(root: Path) -> dict:
    result = {"descriptions": 0, "skill_bodies": 0, "agent_bodies": 0, "references": 0, "skills": {}, "agents": {}}
    for skill_md in sorted(root.glob("skills/*/SKILL.md")):
        front, body = split_frontmatter(skill_md.read_text(encoding="utf-8"))
        name = skill_md.parent.name
        desc, size = tokens(description(front)), tokens(body)
        refs = sum(
            tokens(p.read_text(encoding="utf-8"))
            for p in skill_md.parent.rglob("*")
            if p.is_file() and p.name != "SKILL.md" and p.suffix in TEXT_SUFFIXES
        )
        result["skills"][name] = {"description": desc, "body": size, "references": refs}
        result["descriptions"] += desc
        result["skill_bodies"] += size
        result["references"] += refs
    for agent_md in sorted(root.glob("agents/*.md")):
        front, body = split_frontmatter(agent_md.read_text(encoding="utf-8"))
        desc, size = tokens(description(front)), tokens(body)
        result["agents"][agent_md.stem] = {"description": desc, "body": size}
        result["descriptions"] += desc
        result["agent_bodies"] += size
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    result = audit(Path(args.root))
    if args.json:
        print(json.dumps(result, indent=1))
        return 0
    print(f"skills: {len(result['skills'])}, agents: {len(result['agents'])}")
    for key in ("descriptions", "skill_bodies", "agent_bodies", "references"):
        print(f"{key}: {result[key]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
