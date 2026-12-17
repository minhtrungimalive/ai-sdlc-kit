---
name: onboard-codebase
description: Bring an existing repository into the kit - map it, write a short CLAUDE.md and constitution, seed specs from what exists and baseline quality. Use when starting with a project that already has code, or when Claude keeps guessing project conventions.
---

# onboard-codebase

Learn the repo once, cheaply, and write it down.

## Steps
1. **Map, in parallel** (≤ 4 `repo-scout` agents, haiku, ≤ 40 lines each): (a) stack + versions from lockfiles and commands from package.json/Makefile/CI; (b) folder ownership + conventions with one example path each; (c) tests: locations, runner, coverage; (d) existing docs (README, ADRs, OpenAPI, wiki links).
2. **Write** (human edits after): `CLAUDE.md` < 150 lines with `templates/CLAUDE.md.snippet`; `docs/specs/CONSTITUTION.md` from `trd/template-constitution.md` (rules the team already follows); `.ai-sdlc/config.json` (`test_dirs`, budgets); `.ai-sdlc/quality.json` (thresholds matching today's code).
3. **Seed specs without inventing**: upstream docs → `spec-sync`; else `PRD.md` with existing features as `draft`, only what code/tests/docs confirm, unknowns as Open questions; `spec_index.py build`. Behaviour changes from now on → `change-proposal`.
4. **Baseline, in parallel**: `quality_gate.py --all` ‖ security scanners ‖ perf measurements (save baseline only after the human accepts).

## Gate
Map, files written, baseline numbers, top 5 risks.
