---
name: autopilot
description: Drive a NEW product or feature through the spec-driven pipeline - full flow with three human gates, or lite when the spec already exists (a Notion/Jira/Docs link) and it only needs building. Use when the user asks to build, start or add a product or feature; not for typos or small bugs (quick-fix) or changes to approved behaviour (change-proposal).
---

# autopilot

AI does the legwork, the human approves at three gates (two in lite), the spec is the source of truth. House rules: `references/rules.md` (read once per session).

## Steps
0. **Pick the flow and size first** (skip when resuming). Your first reply of a new run starts with this line, before any question: "Flow: full · Size: M" (size XS, S, M or L). A spec link or file given with "build this" → **lite**. An idea with no written spec in the request or the repo → **full**, without asking. Only when the request leaves it unclear, ask once: "Is the spec already written (link or file) and you only need it built?"
1. **Resume or start**: `python3 <this skill>/run_state.py next || python3 <this skill>/run_state.py start F01 --size M --flow full|lite`. Update: each phase `running` when it starts and `done` when it ends (this times the waves), each human question (`decide "…"`), ~30 min (`cost --tokens N` from `/cost`); over budget → stop and ask.
2. **Route by size** (full flow): M feature → from `frd`; L product, new domain or repo new to the kit → `onboard-codebase` / `prior-art domain` → `prd`.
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

   **Lite flow** (spec exists; one gate before code, one before merge):

| Step | Run | Merge point (must be true) |
|---|---|---|
| spec-sync | `spec-sync` register + pull + normalise the linked spec into `frd.md` (authors' wording, IDs, never invent); no `PRD.md` yet → a minimal one: goals + feature row from the spec's own words | snapshot recorded |
| gap-check | `spec_lint` ‖ `frd` QC pass + test cases (qc-reviewer) ‖ `fresh-docs` ‖ code map (`repo-scout`) | gaps listed |
| — | one message to the human: gaps as Open questions + the slice plan | **Gate L: human answers the gaps** |
| build | `tdd-build` (slices planned from FRD + code map, no system TRD) | suite green |
| review | as W4 | no blocking findings |
| — | `ship` (draft PR) | **Gate 3: human approves merge** |

   Skipped in lite: primer, PRD, grill-me, business-critic, product-ui, full TRD, retro (optional); perf-optimize only if the spec has NFR numbers. Never skipped, however small the diff: `spec_lint`, the qc-reviewer pass, a red test run before code, code-reviewer ‖ security-reviewer. Gap answers go into the FRD (or back upstream with permission), never into code alone. The spec has no testable criteria, or its core flow is undefined → say so and offer full.
4. **Autonomous mode** after Gate 2 (full flow only: it needs an approved TRD): `scripts/auto-implement.sh F01` runs W3 → W4 → draft PR; open questions go to `decide`. Never merges.
5. **Models** are pinned in each agent (haiku fetch/run, sonnet analyse/code, opus decide/review); a low-confidence result → escalate one level.

## Gate
One summary block: flow, size, waves (with `run_state.py times`), spec_lint + AC coverage, quality, perf, security, review findings, packet path, PR state, tokens vs budget.

## Files
`run_state.py` · `references/rules.md`
