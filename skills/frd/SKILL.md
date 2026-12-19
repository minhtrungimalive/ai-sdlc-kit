---
name: frd
description: Turn one approved PRD feature into a functional spec with requirements traced to goals and testable Given/When/Then acceptance criteria. Use per feature after the PRD is approved, or when asked to write an FRD or functional spec.
---

# frd

What the system must do, never which library or table.

## Steps
1. **Read** the PRD row and primer by ID; interview with `grill-me` (FRD branches).
2. **Write** `docs/specs/features/F01-<slug>/frd.md` from `template.md`:
   - `- **F01-FR1** The system shall … (goal: G1)`: one behaviour each.
   - `- **F01-AC1** (FR: F01-FR1) Given … When … Then …`: measurable; "fast", "friendly", "properly" banned; continuation lines indented two spaces.
   - `## Edge cases` from `test-cases/edge-cases.md` (each → AC or Out of scope) and `## Out of scope`.
   - **Size to the feature:** a P0 feature aims for ≤ 10 FR and ≤ 25 AC. More means it is two features or carries design detail that belongs in the TRD: split it, or mark the extras `deferred`.
   - **Cover the flow:** every step of the user flow ("they open a profile", "they export") maps to at least one FR with an AC, including navigation between screens. A flow step with no FR is a gap; QC must report it.
3. **Then start wave W1** (see autopilot) and fix QC findings and feasibility issues here first, never silently in the TRD.

## Gate
spec_lint clean for the feature, Open questions none, user approves → `status: approved`.

## Files
`template.md`
