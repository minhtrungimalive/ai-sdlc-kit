# Changelog

## 0.2.0 (unreleased)
### Security gates fail closed
- The guard blocks `git commit` when gitleaks is not installed or fails to run; it used to let the commit through without a word.
- `templates/project-ci.yml` also runs semgrep, osv-scanner and the project's tests (a placeholder that fails until it is replaced), as STD-SEC-10 asks.
- Every GitHub Action in the kit's CI and in the project template is pinned by commit (STD-SEC-09); `tests/test_workflows.py` keeps it so.
### Stuck → prior art, leaner kit (see docs/improve/REPORT-20261219.md)
- Same failure twice or no known approach → `prior-art stuck` (tdd-build, implementer, quick-fix, autopilot).
- `domain-primer` merged into `prior-art` (domain mode); `test-cases` merged into `frd`. 20 skills; always-loaded descriptions −12%.
- Trigger wording fixes for product-ui, tdd-build, ship; all frontmatter parses as strict YAML.
- **Lite flow** (`run_state.py start … --flow lite`): spec already exists → pull, gap-check, one human gate, build, review, draft PR. autopilot opens with `Flow: … · Size: …` and asks only when the request leaves the flow unclear; lite never skips spec_lint, QC, the red run or the two reviewers.
- `run_state.py` warns on `done` without `running` and `times` lists untimed phases. Behaviour evals isolate the user's own settings (`--setting-sources project,local`) and report sessions that never ran as `ERROR`.
- Fixes from a repo audit: `quality_gate` exits 2 when the `--base` branch does not exist (it used to PASS with 0 files); the guard blocks `.env.production.local`-style files and `printenv NAME`; `spec_lint` skips a feature only when a PRD cell says deferred/later, so names like "Collateral" are linted.
- Behaviour evals score actions, not only wording: `subagent_used` (which subagents ran) and `file_changed` (what the run wrote); four scenarios moved to them.
- Remaining audit fixes: `plan_vs_diff` keeps the dot of `.github/…`; `spec_lint` no longer reads `Promise<void>` in a code span or `<br>` as a placeholder; `spec_sync` reports `local-edited` even when upstream moved too; `spec_index` rebuilds an index older than the specs; eval `summary.json` merges by scenario on `--only` and keeps the run's model on `--rescore`; a phase sent back to `running` no longer shows negative time; the guard catches `git -c k=v push … main`.
- 5 harder behaviour scenarios; `run_state.py times` measures wave durations; `scripts/token_audit.py`.
- Lean pass: `run_state` phases name only existing skills (`domain-primer` → `prior-art`, `test-cases` is part of `frd`); `plan_vs_diff` exits 2 when the base branch does not exist (it used to report 0 unplanned files); autopilot no longer offers `auto-implement.sh` for lite, which always stopped at the missing TRD.
- Removed, unused by any skill: `run_state start --mode`, `run_state cost --minutes`, `spec_sync status`, `spec_sync check --json`; two finished working papers in `docs/`; rules repeated between files read together.
### Self-improvement round (see docs/improve/REPORT.md)
- Parallel waves W0–W4 in autopilot; `[P]` slices in parallel worktrees (`implementer` has `isolation: worktree`); `maxTurns` on every agent.
- Tokens per size-M run −25% (13,682 → 10,249); always-loaded descriptions −37% (2,380 → 1,498); no rule lost (32/32 key rules checked).
- `ui-design` renamed `product-ui`; `prior-art` and `domain-primer` run with `context: fork`.
- `spec_sync check` and `quality_gate` tools run concurrently (benchmarks: 2.08 s → 0.92 s, 4.12 s → 1.25 s).
- `templates/team-settings.json` adds `permissions.deny` for `.env` and keys (hooks don't see `@file` mentions).
- Behaviour evals (`evals/behaviour/`, 7 headless scenarios) and corrected trigger eval cases.
### Cleanup
- 28 → 22 skills: `review` now includes security scanning and the review packet; `retro` includes metrics; `tdd-build` includes slice planning; `clean-code` includes the frontend and backend rules (as references).
- Every SKILL.md follows one format (purpose, Steps, Gate, Files) with shorter, trigger-focused descriptions; total skill text ≈ 10,000 → ≈ 5,500 words.
- Folders: `templates/` (CLAUDE.md snippet, team settings, project CI), `docs/demo.md`; removed the one-off optimisation prompts and the generated `index.json` from the example.
### Added
- `clean-code` skill with `quality_gate.py` (changed-files gate: format, lint, types, complexity, size, debug leftovers, duplication) and TS/Python/Go references.
- `perf-optimize` skill with `perf_check.py` (k6, Lighthouse, size-limit vs budget and baseline), frontend/backend/load-testing references, `perf-analyst` agent.
- `quick-fix`, `change-proposal` (ADDED/MODIFIED/REMOVED by ID) and `onboard-codebase` skills.
- Constitution (`CONSTITUTION.md` + `## Constitution check` in the TRD), enforced by spec_lint.
- `run_state.py`: resumable runs, pending decisions, token budget per size.
- Test suite (64 tests) for every script and the guard hook; CI for the kit; CI template for projects; team settings template; trigger eval cases.
### Changed
- `autopilot` rewritten shorter (≈950 → ≈650 words); shared rules moved to `references/rules.md`.
- All scripts refactored to pass the kit's own quality gate and ruff.
- IDs: features `F01`–`F9999` and optional module prefix (`PAY-F01-AC1`).
### Fixed
- Guard: bare `git push` on main, `node -e`/`python -c` reading `.env`, `export | grep` were not blocked; `cp .env.example .env` was wrongly blocked.
- spec_lint: multi-line acceptance criteria were reported as not Given/When/Then.
- `auto-implement.sh` failed on macOS bash 3.2 (`${var,,}`); now shellcheck-clean.
- spec_index: test folders are configurable (`.ai-sdlc/config.json`) and skip node_modules/dist.

## 0.1.0
- First version: spec-driven pipeline, spec-sync, spec tools, security hook, review packet, example project.
