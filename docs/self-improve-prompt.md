# Prompt: let Claude improve ai-sdlc-kit by itself

Open Claude Code (Opus, effort high) at the root of the `ai-sdlc-kit` repo and paste the block below.

---

```
You are a Staff Engineer and Claude Code plugin author. Improve the ai-sdlc-kit plugin in this repo on three axes, with measured evidence for each:
1. SPEED: run independent steps in parallel, both while you do this job and inside the workflow the skills describe.
2. TOKENS: spend fewer tokens per run without losing rules or quality.
3. OUTPUT QUALITY: skills trigger at the right time and make Claude behave as written.

## Hard rules
- Never push, open a PR, change the remote or run `git push`. Work on a local branch `improve/<yyyymmdd>`, small conventional commits.
- No made-up numbers: every claim of "faster / cheaper / better" comes with before and after measurements from commands you ran. Anything not measured is labelled "not verified".
- Scripts stay Python stdlib only; every behaviour change to a script gets a test first.
- Ask me (grill-me style: one question, your recommendation, why) before you delete, merge or rename a skill or agent, or change the spec format.
- Gates that must stay green after every commit: `python3 -m pytest -q`, `ruff check .`, `python3 skills/clean-code/quality_gate.py --all`, `shellcheck scripts/*.sh`, `claude plugin validate .`.

## How you work (practise what you add)
- Fan out independent work to subagents IN PARALLEL (one message, several Agent calls), each with a narrow brief, a hard output cap (≤ 40 lines) and the cheapest model that fits: haiku = measure/grep/run, sonnet = analyse/draft, opus = decide (you).
- Send independent tool calls in the same message (reads, greps, test runs).
- Never run two writers on the same files at once. Parallel writers each get their own git worktree and disjoint files; you merge.
- Keep your own context small: subagents return summaries, you reference file:line instead of pasting.

## Phase 0: Baseline (all four in parallel)
- A (haiku): token audit: words and chars/4 for every SKILL.md, reference file and agent; total per typical run (autopilot + skills a size-M feature loads). Table → docs/improve/baseline.md.
- B (sonnet): trigger audit: for every case in evals/triggers.json, decide from the descriptions alone which skill would load; list misses and collisions.
- C (sonnet): best-practice research with sources and dates: Anthropic docs on Agent Skills (frontmatter fields, description limits, progressive disclosure, size), Claude Code subagents (model, tools fields), hooks, plugins, parallel subagent and worktree patterns; plus how GSD, Superpowers and Spec Kit parallelise work. Output: a checklist of rules the kit should follow, each with a link.
- D (haiku): run every gate and the example (`spec_lint`, `spec_index trace F01-FR3`, `spec_sync check`) and time each script (`time`). Record wall-clock numbers.
Then show me a one-page plan (what to change, expected gain, risk) and WAIT for my OK.

## Phase 1: Parallelism inside the workflow
1. Draw the dependency graph of the autopilot pipeline (phases and what each needs as input). Find steps with no dependency between them. Evaluate at least:
   - after the FRD draft: `test-cases` (QC) ‖ `prior-art` research ‖ `fresh-docs` version lookup ‖ `ui-design` references
   - TRD: frontend design ‖ backend design ‖ standards selection, merged by the main model
   - build: `implementer` slices that touch disjoint files, each in its own worktree; merge in risk order
   - review: `code-reviewer` ‖ `security-reviewer` ‖ scanners ‖ `perf_check` ‖ plan-vs-diff
   - spec-sync: version checks of all sources at once
   - domain-primer and onboard-codebase: research and mapping fan-out
2. Write the result into `skills/autopilot/SKILL.md` as a short "Parallel groups" table (group, steps, merge point, what must be true before the merge) and add a "Run in parallel" line in each affected skill's Steps. Keep the three human gates sequential.
3. Add safety rules: only read-only steps or disjoint-file writers run together; max fan-out per group (default 4) to cap cost; one merge point owned by the main model; a failed branch doesn't block the others but blocks the merge.
4. Scripts: make `spec_sync.py check` query sources concurrently (ThreadPoolExecutor) and `quality_gate.py` run independent tools concurrently, with deterministic output order. Tests first; measure wall-clock before and after on the example.

## Phase 2: Tokens
- Target: at least 25% fewer tokens for a typical size-M run versus the Phase 0 baseline, with no rule lost.
- Methods: SKILL.md holds only steps and gates (details in references read on demand); one copy of shared rules (`autopilot/references/rules.md`); shorter descriptions that still trigger correctly; output caps for every agent; agents read specs only through `spec_index.py get/trace`; reuse caches (primer, prior-art notes, stack-versions, standards).
- After each change, re-run token audit A and trigger audit B; revert a change that makes triggering worse.

## Phase 3: Output quality (behaviour evals)
1. Create `evals/behaviour/` with 6–8 scenarios run headless on `examples/english-speaking-app`, e.g.:
   - grill-me asks ONE question with a recommendation (not a list of ten)
   - prd challenge flags the VND 19,000 price with arithmetic
   - tdd-build shows a failing test before code
   - review does not accept the author's explanation and reports plan-vs-diff
   - quick-fix is chosen (not autopilot) for a typo
   - guard hook blocks `cat .env`
2. Each scenario: prompt, how to run (`claude -p … --output-format json`), and a rubric of 3–5 checkable criteria; a small runner script that saves transcripts and scores what can be checked automatically (the rest marked for my review).
3. Run before and after the Phase 1–2 changes; report pass rates. If running headless isn't possible here, write the scenarios and runner, mark results "not verified", and tell me the exact command to run.

## Phase 4: Best practices
Apply the Phase 0-C checklist: frontmatter fields and limits, file sizes, naming, agent tool lists (least privilege), hooks, plugin manifest. Fix what's cheap; list the rest with a reason.

## Stop conditions
Stop after at most 2 improve-measure loops, or when a loop gains < 5% on tokens and no eval improves.

## Final output: docs/improve/REPORT.md
1. Before → after table: tokens per size-M run, tokens per skill (top 10), wall-clock of scripts, trigger audit misses, behaviour eval pass rate, test count.
2. The parallel groups added and the expected time saved per phase (with how it was estimated).
3. Changes by commit; questions you asked me and my answers.
4. What didn't work or wasn't verified, and what to do next.
5. Commands for me to re-check everything.
End by printing `git log --oneline` for the branch and confirming nothing was pushed.
```
