---
name: trd
description: Write the technical design - system TRD (stack, architecture, NFRs, constitution check) and per-feature TRD mapping every FR to files, data, APIs, standards and tests. Use after the FRD is approved, or when asked for a TRD, technical design or architecture.
---

# trd

How, without changing what the FRD asks for.

## Steps
1. **Inputs**: W1 results (prior-art, stack-versions), FRD and test cases by ID, code map via `repo-scout`. Every file named exists or is marked *new*.
2. **Wave W2, in parallel**: frontend design ‖ backend design (each subagent returns FR → files/API/data rows) ‖ `engineering-standards` selection. You merge and resolve conflicts.
3. **System TRD** `docs/specs/TRD.md` (`template-system.md`): architecture, stack + reasons, data, NFRs with numbers and how each is verified, delivery; `## Constitution check` (one row per C item, ✅ or ❌ + ADR) if `CONSTITUTION.md` exists (`template-constitution.md`).
4. **Feature TRD** `features/Fxx/trd.md` (`template-feature.md`): FR → frontend and backend paths in backticks, data, API, STD IDs, tests; failure modes; rollout. Every FR present (spec_lint checks).
5. **Record** ADRs for hard-to-reverse choices and NFR numbers in `.ai-sdlc/perf-budget.json`. Infeasible FR → options + costs to the human; FRD changes first.

## Gate 2 (with the FRD)
spec_lint clean, Open questions none, user approves → `status: approved`; rebuild the index.

## Files
`template-system.md` · `template-feature.md` · `template-constitution.md`
