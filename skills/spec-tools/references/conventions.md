# Spec conventions and lint checks

## Writing conventions (both scripts depend on them)
- Define items as `- **F01-AC1** …` or as the first cell of a table row `| F01-TC1 | …`.
- Reference the parent on the item: FR `(goal: G1)`, AC `(FR: F01-FR1)`, TC column = AC id.
- One item per line; continuation lines indented two spaces.
- Name automated tests with the AC id: `it("F01-AC3 …")`; if the language forbids hyphens, put `F01-AC3` in a docstring or comment.
- Test folders to scan: `.ai-sdlc/config.json` → `"test_dirs": [...]` (defaults: src, tests, test, spec, e2e, app, server, client, frontend, backend, packages, apps, services, lib).

## What spec_lint checks
- PRD: goals, features, success metrics.
- Every active feature has `frd.md`, `test-cases.md`, `trd.md`.
- FR → existing goal; each FR has ≥ 1 AC; each AC is Given/When/Then and → existing FR.
- Each AC has ≥ 1 test case; each test case → existing AC.
- Each FR appears in the feature TRD.
- FRD has non-empty Edge cases and Out of scope.
- No `TBD`, `TODO`, `???`, `<placeholders>` (quoted `>` guidance lines are ignored).
- `status: approved` only with zero open questions.
- CONSTITUTION items all addressed in the TRD's `## Constitution check` (❌ needs an ADR).
- Change proposals: MODIFIED/REMOVED IDs exist until merged.
- Synced specs (`sources.json`) not `changed` / `local-edited`.
- With `--tests`: every AC id appears in some test file (`--strict-tests` makes it an error).
- `--matrix` writes `TRACEABILITY.md` (Goal → Feature → FR → AC → TC → automated).
