---
name: autopilot
description: Drive a NEW product or feature through the spec-driven pipeline with three human gates. Use when the user asks to build, start or add a product or feature; not for typos or small bugs (quick-fix) or changes to approved behaviour (change-proposal).
---

# autopilot

AI does the legwork, the human approves at three gates, the spec is the source of truth. House rules: `references/rules.md` (read once per session).

## Steps
1. **Resume or start**: `python3 <this skill>/run_state.py next || python3 <this skill>/run_state.py start F01 --size M`. Update: each phase `running` when it starts and `done` when it ends (this times the waves), each human question (`decide "…"`), ~30 min (`cost --tokens N` from `/cost`); over budget → stop and ask.
2. **Route by size**: M feature → from `frd`; L product, new domain or repo new to the kit → `onboard-codebase` / `prior-art domain` → `prd`.
3. **Run the pipeline in waves.** Inside a wave, start every step at once (one message, several Agent/Skill calls; max 4). The main model merges at the end of the wave. Gates never run in parallel.

| Wave | Run together | Merge point (must be true) |
|---|---|---|
| W0 | `spec-sync` check ‖ `prior-art domain` (primer) / `onboard-codebase` mapping | primer and specs current |
| — | `prd` + `grill-me` + business-critic | **Gate 1: human approves PRD** |
| — | `frd` + `grill-me` | FRD draft |
| W1 | `frd` QC pass + test cases (qc-reviewer) ‖ `prior-art` ‖ `fresh-docs` ‖ `product-ui` references | QC findings fixed in FRD |
| W2 | `trd` frontend design ‖ backend design ‖ `engineering-standards` selection | **Gate 2: human approves FRD + TRD** (+ style tile) |
| W3 | `tdd-build` slices marked `[P]` (disjoint files), each implementer in its own worktree | slices merged in risk order, suite green |
| W4 | `review`: code-reviewer ‖ security-reviewer ‖ scanners ‖ `perf_check` ‖ plan-vs-diff | no blocking findings |
| — | `ship` (draft PR) | **Gate 3: human approves merge** |
| — | `retro` | |

   A failed branch doesn't stop the others but blocks the merge. Run `spec-tools` (index + lint) after every spec edit; no gate passes with spec_lint errors. Any step stuck (same failure 2×, or no known approach) → `prior-art stuck` before guessing again.
4. **Autonomous mode** after Gate 2: `scripts/auto-implement.sh F01` runs W3 → W4 → draft PR; open questions go to `decide`. Never merges.
5. **Models** are pinned in each agent (haiku fetch/run, sonnet analyse/code, opus decide/review); a low-confidence result → escalate one level.

## Gate
One summary block: size, waves (with `run_state.py times`), spec_lint + AC coverage, quality, perf, security, review findings, packet path, PR state, tokens vs budget.

## Files
`run_state.py` · `references/rules.md`
