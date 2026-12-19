---
name: ship
description: Open the draft PR for a reviewed change and stop for human approval before merge. Use for "open the PR", "create a PR" or a release; not for code review or security checks (review).
---

# ship

Machines prepare, humans merge.

## Steps
1. **Preconditions**: `review` gate passed (packet exists, security PASS); not on `main`/`master`; clean tree; tests green again (show output).
2. **Commits** conventional, ideally one per slice; never rewrite pushed history.
3. **PR body** from `pr-template.md` (what & why, AC → test table, review summary, rollout, packet link); changelog entry if the repo keeps one.
4. **Push the feature branch, open a draft PR** (the guard hook blocks main and force pushes).

## Gate 3
The human reviews packet and PR; ready-for-review, merge and deploy only after an explicit yes.

## Files
`pr-template.md`
