---
name: frd
description: Write the functional spec (FRD) for one approved PRD feature - requirements traced to goals, Given/When/Then criteria - and its QC test cases. Use for an FRD, functional spec, test cases or a QC review of requirements (documents only, no test code).
---

# frd

What the system must do, never which library or table. Done when two engineers can't read the spec two ways.

## Steps
1. **Read** the PRD row and primer by ID; interview with `grill-me` (FRD branches).
2. **Write** `docs/specs/features/F01-<slug>/frd.md` from `template.md`:
   - `- **F01-FR1** The system shall … (goal: G1)`: one behaviour each.
   - `- **F01-AC1** (FR: F01-FR1) Given … When … Then …`: measurable; "fast", "friendly", "properly" banned; continuation lines indented two spaces.
   - `## Edge cases` from `edge-cases.md` (each → AC or Out of scope) and `## Out of scope`.
   - **Size to the feature:** a P0 feature aims for ≤ 10 FR and ≤ 25 AC. More means it is two features or carries design detail that belongs in the TRD: split it, or mark the extras `deferred`.
   - **Cover the flow:** every step of the user flow ("they open a profile", "they export") maps to at least one FR with an AC, including navigation between screens. A flow step with no FR is a gap; QC must report it.
3. **QC pass (wave W1)**: `qc-reviewer` (sonnet) with only the FRD and PRD paths, alongside prior-art, fresh-docs and product-ui references.
4. **Test cases** → `test-cases.md` from `test-cases-template.md`: ≥ 1 case per AC; happy path + one negative per FR; boundaries (0, 1, max, max+1, empty); every category in `edge-cases.md` that applies. `auto` cases become tests named with the AC id.
5. **Fix here**: untestable, ambiguous, contradictory or missing ACs and feasibility issues go back into the FRD, never silently into the TRD, in **one** revision round. Findings still open after it become Open questions for the human, not another rewrite: each extra round cost ~0.9M tokens in a measured run and grew the spec, not its quality.

## Gate
spec_lint clean for the feature and every AC has a test case; QC findings none blocking (left-overs are Open questions, answered by the human); user approves → `status: approved`.

## Files
`template.md` · `test-cases-template.md` · `edge-cases.md`
