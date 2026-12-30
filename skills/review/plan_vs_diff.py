#!/usr/bin/env python3
"""plan_vs_diff: compare the files the TRD planned to touch with the files the diff actually touched.

Usage: python3 plan_vs_diff.py docs/specs/features/F01-<slug>/trd.md [base-ref]   (default base: main)

Planned files = paths in backticks inside the TRD's "FR → design mapping" table and "Slices" table.
A planned entry ending in "/" matches any file under that folder. Glob "*" is allowed.
Exit code 1 if there are unplanned changes (for CI); the human decides whether they are OK.
"""

import fnmatch
import re
import subprocess
import sys
from pathlib import Path


def planned(trd: Path):
    text = trd.read_text(encoding="utf-8")
    rows = [line for line in text.splitlines() if line.startswith("|")]
    out = set()
    for line in rows:
        for m in re.findall(r"`([^`\s]+)`", line):
            if "/" in m or re.search(r"\.[a-z]{1,5}$", m):
                out.add(m.removeprefix("./"))  # lstrip would also eat the dot of .github/
    return sorted(out)


def changed(base):
    r = subprocess.run(["git", "diff", "--name-only", f"{base}...HEAD"], capture_output=True, text=True)
    if r.returncode != 0:  # a missing base would report 0 unplanned files
        print(f"plan_vs_diff: cannot diff against base '{base}': {r.stderr.strip()[-200:]}", file=sys.stderr)
        sys.exit(2)
    files = [f for f in r.stdout.split() if f]
    unstaged = subprocess.run(["git", "status", "--porcelain"], capture_output=True, text=True).stdout
    files += [line[3:].strip() for line in unstaged.splitlines() if line[3:].strip()]
    return sorted(set(files))


def match(f, pat):
    return f.startswith(pat) if pat.endswith("/") else (f == pat or fnmatch.fnmatch(f, pat))


IGNORE = ("docs/", "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "poetry.lock", "uv.lock")


def compare(plan, diff):
    unplanned = [f for f in diff if not f.startswith(IGNORE) and not any(match(f, p) for p in plan)]
    untouched = [p for p in plan if not any(match(f, p) for f in diff)]
    return unplanned, untouched


def render(trd, base, plan, diff, unplanned, untouched):
    print(f"## Plan vs diff ({trd}, base {base})")
    print(
        f"Planned: {len(plan)} · Changed: {len(diff)} · Unplanned: {len(unplanned)} · "
        f"Planned but untouched: {len(untouched)}\n"
    )
    print("### Unplanned changes (human: is each one justified?)")
    print("\n".join(f"- [ ] `{f}`" for f in unplanned) or "- none")
    print("\n### Planned but untouched (missing work or stale plan?)")
    print("\n".join(f"- [ ] `{p}`" for p in untouched) or "- none")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    trd = Path(sys.argv[1])
    base = sys.argv[2] if len(sys.argv) > 2 else "main"
    plan, diff = planned(trd), changed(base)
    unplanned, untouched = compare(plan, diff)
    render(trd, base, plan, diff, unplanned, untouched)
    return 1 if unplanned else 0


if __name__ == "__main__":
    sys.exit(main())
