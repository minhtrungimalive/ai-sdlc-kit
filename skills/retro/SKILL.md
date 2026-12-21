---
name: retro
description: Turn a finished run's corrections into rules and log its metrics. Use at the end of a feature, for a retro or lessons learned, or to measure or prove the AI workflow works.
---

# retro

Every mistake becomes a rule once; every run leaves a number.

## Steps
1. **Collect**: user corrections, wrong tests, review findings, wrong assumptions, wasted steps, steps that could have run in parallel but didn't.
2. **Propose**, apply only what the user approves: convention → one line in `CLAUDE.md` (merge or remove stale lines) · architecture → `docs/decisions/ADR-NNNN-<slug>.md` · spec gap → FRD template / edge-case catalog / grill-me branches · workflow gap → edit to this plugin's skill · one-off → drop.
3. **Measure**: one row in `docs/metrics.csv` (columns and the vibe-vs-kit experiment: `references/metrics.md`); tokens from `/cost`, `wall_minutes` from `run_state.py times`, never estimated.
4. **One-line summary**: `retro: F01 | grill questions 9 | slices 4 (2 parallel) | review blocking 1 | corrections 3 | tokens 410k/800k`.

## Gate
Approved changes applied; metrics row written (unknown fields blank, not guessed).

## Files
`references/metrics.md`
