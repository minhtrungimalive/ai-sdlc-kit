---
name: test-cases
description: Write QC test-case documents from an FRD and find vague, untestable or missing acceptance criteria (documents only, no test code). Use after an FRD draft, or when asked for test cases or a QC review of requirements.
---

# test-cases

Done when two engineers can't read the spec two ways.

## Steps
1. **Independent pass** via `qc-reviewer` (sonnet) with only the FRD and PRD paths. Runs in wave W1 alongside prior-art, fresh-docs and product-ui references.
2. **Write** `test-cases.md` from `template.md`: ≥ 1 case per AC; happy path + one negative per FR; boundaries (0, 1, max, max+1, empty); every category in `edge-cases.md` that applies. `auto` cases become tests named with the AC id.
3. **Feed back** untestable, ambiguous, contradictory or missing ACs to `frd`; repeat until QC has no findings.

## Gate
spec_lint shows every AC has a test case; QC findings: none.

## Files
`template.md` · `edge-cases.md`
