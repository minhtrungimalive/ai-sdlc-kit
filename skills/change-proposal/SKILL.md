---
name: change-proposal
description: Change the behaviour of an existing or approved feature through a CHG proposal (ADDED / MODIFIED / REMOVED by ID) with traced impact. Use whenever agreed behaviour changes ("now it should…", "change the limit to…") or an approved spec needs editing.
---

# change-proposal

Approved specs are never edited in place.

## Steps
1. **Write** `docs/specs/changes/CHG-NNN-<slug>.md` from `template.md` (`status: proposed`, why, size): `## ADDED` new IDs (never reuse removed ones) · `## MODIFIED` existing IDs with new text · `## REMOVED` IDs + why.
2. **Impact, in parallel**: `spec_index.py trace <id>` for every modified/removed ID in one message → `## Impact` (test cases, TRD rows, files, tests).
3. **Clarify** with `grill-me`; pricing or limits also via business-critic.
4. **Approve**: spec_lint clean, human approves → `status: approved`.
5. **Merge** into frd/test-cases/trd, `status: merged`, `spec_index.py build`, then `tdd-build` for the change only. Upstream specs: apply upstream (with permission), then `spec_sync.py check` → pull → `record`.

## Gate
CHG merged; spec_lint clean.

## Files
`template.md`
