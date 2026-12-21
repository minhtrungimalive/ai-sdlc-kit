---
name: tdd-build
description: Implement (write code for) an approved feature - screens, API endpoints, jobs - as thin test-first slices, independent ones in parallel worktrees. Also use to split a feature into slices or tasks.
---

# tdd-build

Small vertical slices, tests first, evidence always.

## Steps
1. **Plan slices** once; append `## Slices` to the feature `trd.md` (lite flow: create it with only this section, from the FRD and the code map):
   `| # | P | Slice | ACs | Files (expected) | Risk retired |` — vertical (UI → API → data), small, risk order, slice 1 = walking skeleton, files in backticks, every AC covered. Mark `[P]` in column P when a slice touches no file of another unfinished slice and doesn't depend on it.
2. **Run in waves**: all `[P]` slices of the current wave start at once, one `implementer` (sonnet, own worktree) each, max 4; then the rest in order. Brief per slice: the row, `spec_index.py get` of its ACs/TCs, TRD rows, STD ids, `docs/stack-versions.md`.
3. **Each implementer**: **red** (tests from test-cases.md, AC id in names, show the right failure) → **green** (minimum code, show output) → **refactor** with `clean-code` (`quality_gate.py --base main` PASS) → commit `feat(scope): … (F01-AC6)`.
4. **Merge** worktrees in risk order; run the full suite after each merge. Conflicts → resolve, re-run.
5. **Escalate, don't guess**: spec wrong → FRD first (`change-proposal` if approved). Implementer returns `stuck` (same failure 2×, or no known way to do it) → run `prior-art stuck` with its brief and failing output, then re-brief the slice with the finding (once per slice); still failing → stop and report.

## Gate
All slices merged; `spec_lint.py --tests <dirs> --strict-tests --strict-features` 0 errors; full suite green with output.
