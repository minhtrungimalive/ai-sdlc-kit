# Improvement plan (awaiting approval)

Baseline: `docs/improve/baseline.md`. Sources for rules: code.claude.com/docs/en/skills, /sub-agents, /worktrees, /hooks; platform best-practices for Agent Skills.

| # | Change | Expected gain | Risk |
|---|---|---|---|
| 1 | **Parallel groups ("waves")** in autopilot: W1 after FRD draft = test-cases ‖ prior-art ‖ fresh-docs ‖ ui-design references; W2 TRD frontend ‖ backend ‖ standards; W3 slices marked `[P]` (disjoint files) run in worktrees; W4 review = code-reviewer ‖ security-reviewer ‖ scanners ‖ perf_check ‖ plan-vs-diff. Max 4 per wave, main model merges, human gates stay sequential. "Run in parallel" line in each affected skill. | wall-clock per M feature: estimated −30–50% in phases W1–W4 (estimate, not measured) | parallel writers conflicting → only disjoint-file writers, each in a worktree |
| 2 | **Agent frontmatter**: `implementer` gets `isolation: worktree`; every agent gets `maxTurns` (cost cap) and least-privilege `tools`. Document worktree prerequisites (needs a commit; `worktree.baseRef: "head"`). | bounded cost per agent | low |
| 3 | **Descriptions**: "one clause + Use when… / not for…", fix the 8 collisions found, fix 3 wrong eval expectations. | always-loaded tokens 2,380 → ~1,400 (−40%) | triggering regressions → re-run trigger audit, revert any worse case |
| 4 | **Bodies**: move long tables (spec-sync adapters, spec-tools check list, autopilot pipeline detail, clean-code rule details) into references read on demand; drop repeated rules. | size-M run 13,682 → ≤ 10,250 tokens (−25% target) | a rule gets lost → diff check that every rule still exists somewhere |
| 5 | **Scripts**: `spec_sync check` queries sources concurrently; `quality_gate` runs independent tools concurrently; deterministic output order; tests first. | no visible gain on the example (already ~0.1 s); measured on a synthetic benchmark (N slow sources / tools) | flaky ordering → sorted output + tests |
| 6 | **Security gap found**: PreToolUse hooks don't fire for `@file` mentions → add `permissions.deny` for `Read(./.env*)` etc. to `templates/team-settings.json` and document it. | closes a real bypass | low |
| 7 | **Behaviour evals**: 6–8 scenarios + rubric + runner (`claude -p … --output-format json`) on the example. | output quality becomes measurable | running them needs a logged-in Claude Code; if not possible here: written + "not verified" + exact command for you |

## Decisions I need from you
- **Rename `ui-design`** (clashes with general design skills a user may have installed)? Proposal: `product-ui`.
- **`context: fork`** for research-heavy skills (`prior-art`, `domain-primer`): they would run in their own subagent context and return only a summary, so the main context stays small. Proposal: yes for these two only.
