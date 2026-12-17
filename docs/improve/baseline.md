# Baseline (2026-12-17, before self-improvement)

Token estimate = characters / 4. Measured with `token_audit` on commit `6c59690` (workspace).

## Context cost
| What | Tokens | When it is paid |
|---|---|---|
| All skill + agent descriptions | 2,380 | every session, always in context |
| Typical size-M run: 15 skills loaded | 6,514 | when each skill triggers |
| References read in a size-M run (12 files) | 4,189 | on demand |
| Agent system prompts spawned in a size-M run (8) | 2,979 | per agent spawn |
| **Size-M total (kit instructions)** | **13,682** | per run |

## Largest skills (SKILL.md tokens · description tokens · references)
| skill | SKILL.md | desc | refs |
|---|---|---|---|
| autopilot | 770 | 87 | 284 |
| spec-sync | 626 | 95 | 0 |
| clean-code | 618 | 84 | 2,529 (7 files) |
| spec-tools | 546 | 93 | 0 |
| review | 511 | 83 | 1,081 |
| tdd-build | 459 | 74 | 0 |
| trd | 442 | 95 | 504 |
| perf-optimize | 429 | 98 | 1,056 |
| engineering-standards | 414 | 80 | 2,680 (6 files) |
Agents: prior-art-scout 601, code-reviewer 507, spec-syncer 398, security-reviewer 381, business-critic 374 (others 260–333).

## Gates and timings (wall clock, this container)
| Command | Result | Time |
|---|---|---|
| pytest (64 tests) | pass | 4.72 s |
| ruff check | pass | 0.06 s |
| quality_gate --all | PASS | 0.14 s |
| shellcheck | pass | 0.05 s |
| spec_lint (example, strict tests) | 1 planted error (F01-AC8) | 0.04 s |
| spec_index build / trace | ok | 0.03 s each |
| spec_sync check (1 file source) | in-sync | 0.06 s |

Note: on the bundled example the scripts are already near-instant, so concurrency inside scripts can only be shown on a synthetic benchmark (several slow sources / tools), not on the example.

## Trigger audit (subagent, routing judged from names + descriptions only; not a live measurement)
- should_trigger: 53/56 correct. Misses: 3 clean-code prompts ("Implement the history screen in Vue", "Implement POST /api/attempts with quota", "Write the backend API for quota") go to autopilot / engineering-standards. Root cause: in the real pipeline tdd-build loads clean-code, so these eval expectations are wrong.
- should_not_trigger: 2/44 wrongly load: spec-sync ("Summarise this Notion page"), prd ("Explain PRD vs FRD").
- Collisions: autopilot vs change-proposal / quick-fix / tdd-build; clean-code vs engineering-standards and review; review vs ship; prd vs spec-sync; trd vs prior-art; `ui-design` name clashes with general-purpose design skills a user may have installed.
- Descriptions spend more than half their words on "what it does"; trimming to "one clause + Use when…" saves an estimated 40–50% of description tokens.
