# Self-improvement report (2026-12-17)

Branch `improve/20261217`, workspace only. **Nothing was pushed.**

## 1. Before → after
| Metric | Before | After | Change |
|---|---|---|---|
| Tokens, typical size-M run (skills + references + agent prompts) | 13,682 | 10,259 | **−25.0%** |
| Tokens always in context (all skill + agent descriptions) | 2,380 | 1,521 | **−36.1%** |
| Key rules present (32 checked by pattern) | 32 | 32 | no rule lost |
| Trigger audit, should_trigger (simulated router) | 53/56 | round 1: 53/58 → round 2: **57/58** | 3 wrong expectations fixed, 4 cases added |
| Trigger audit, should_not_trigger wrongly loaded | 2/44 | round 2: **0/46** | −2 |
| Behaviour evals, auto checks (7 headless scenarios, sonnet) | 20/20 | 20/20 | no regression (ceiling) |
| Behaviour evals, total cost of the 7 sessions | $1.14 | $1.04 | −9% (grill-me −43%, autopilot −14%) |
| Review scenario: how reviewers ran | 2 subagents, sequential, 10 turns | 3 subagents in background, 1 turn | W4 wave works as designed |
| `spec_sync check`, 5 slow sources (0.4 s each) | 2.08 s | 0.92 s | −56% |
| `quality_gate`, 4 tools (1 s each) | 4.12 s | 1.25 s | −70% |
| Tests | 64 | 66 | +2 |

- Token method: characters / 4 over the files a size-M run loads (`docs/improve/baseline.md`).
- Behaviour-eval regexes were corrected once; the saved "before" transcripts were re-scored with the same rubric; the review scenario (now with a real git diff) was re-run on the baseline.
- Manual checks read: grill-me asked exactly one question with a recommendation; review merged two independent reviewers who both found the planted race condition (STD-CON-01) and refused the author's "trust me".

## 2. Parallel groups added (autopilot)
| Wave | Runs together | Time saved |
|---|---|---|
| W0 | spec-sync check ‖ primer / repo mapping | source checks concurrent (measured −56% on 5 sources) |
| W1 | QC test cases ‖ prior-art ‖ fresh-docs ‖ UI references | estimate: sum of 4 → max of 4 |
| W2 | TRD frontend ‖ backend ‖ standards | estimate: −40–60% of TRD drafting time |
| W3 | `[P]` slices in parallel worktrees (max 4) | estimate: up to n× for independent slices, minus merge time |
| W4 | machine checks ‖ code review ‖ security review (+ scanners) ‖ plan-vs-diff | estimate: max instead of sum; a hidden dependency (reviewers waiting for scanner output) was removed |
Wave savings are estimates; no end-to-end feature run has measured them yet.

## 3. Changes by commit
- `38d7927` baseline measurements and plan.
- `399e000` shorter descriptions and bodies; parallel waves; `maxTurns` on every agent and `isolation: worktree` on implementer; `ui-design` → `product-ui`; `context: fork` for prior-art and domain-primer; `.env` deny rules in the team settings template.
- `ae26480` concurrent `spec_sync check` and `quality_gate` tools (tests written first, seen failing at 2.08 s / 4.12 s); round-2 trigger wording.
- `a0b38de` README parallel section, limitations, changelog. `6ae29ac` behaviour evals. `966c1ae` merge. `6a730ab` deduplicated trigger cases. Final commit: this report.

Decisions asked and answered: approve the 7-item plan → **all 7**; rename `ui-design` → **product-ui**; `context: fork` for prior-art and domain-primer → **yes**.

## 4. Not done or not verified
- One trigger miss remains: "The UI looks generic, make it look like a real product" may go to a user's generic `frontend-design` / `ui-design` skill. Suggested next wording (not applied, not measured): product-ui leads with "Design a product's UI before it is built … or when the UI looks generic/amateur"; tdd-build leads with "Implement (write code for)…"; ship adds "not for security checks (review)".
- Behaviour evals hit the ceiling (20/20 before and after): they show no regression but can't show improvement; harder scenarios are needed.
- CLI-reported durations for runs with background subagents aren't comparable, so no wall-clock speed-up is claimed from the evals.
- Headless runs use `--permission-mode acceptEdits`, so skills needing Bash (`run_state.py`) ask for permission and skip it.
- `context: fork` for prior-art / domain-primer follows the docs but no scenario exercises it yet.

## 5. Re-check commands
```bash
python3 -m pytest -q && ruff check . && python3 skills/clean-code/quality_gate.py --all && shellcheck scripts/*.sh && claude plugin validate .
python3 evals/behaviour/run_evals.py --label after --model sonnet    # about $1 per full run
python3 evals/behaviour/run_evals.py --label after --rescore         # re-score saved transcripts
```
