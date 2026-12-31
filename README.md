<div align="center">

# ai-sdlc-kit

**Spec-driven, autonomous software delivery for Claude Code.<br/>AI does the work. You approve at every gate.**

![license](https://img.shields.io/badge/license-MIT-green) ![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-black) ![skills](https://img.shields.io/badge/skills-20-blue) ![agents](https://img.shields.io/badge/agents-10-blue) ![tests](https://img.shields.io/badge/tests-95%20passing-brightgreen)

</div>

---

ai-sdlc-kit is a **Claude Code plugin** that runs the whole software delivery cycle — requirements, design, code, tests, review, pull request — with a team of AI agents, while a human approves at three gates.

- **Who it's for:** developers and small teams who use Claude Code and want AI output they can trust, not vibe-coded drafts.
- **What problem it solves:** plain AI coding guesses requirements, skips tests, grades its own work and burns tokens. This kit makes the AI ask before it builds, write the spec down, prove every claim with real command output, and get reviewed by agents that didn't write the code.
- **What you get per feature:** PRD / FRD / test cases / TRD in `docs/specs/`, code built test-first, a review packet in `docs/reviews/`, and a **draft** PR. Merging is always yours.

**Jump to:** [How it works](#how-it-works) · [Multi-agent](#multi-agent-who-does-what) · [Validation](#how-ai-output-is-validated) · [Quick start](#quick-start)

## How it works

### 1. Pick an entry point

```mermaid
flowchart TD
    Q{"What do you have?"}
    Q -->|"an idea or a new feature"| AP["/ai-sdlc-kit:autopilot"]
    Q -->|"an existing repo, new to the kit"| OB["/ai-sdlc-kit:onboard-codebase"]
    Q -->|"a spec in Notion, Confluence, Jira…"| SS["/ai-sdlc-kit:spec-sync"]
    Q -->|"a small bug or typo"| QF["/ai-sdlc-kit:quick-fix"]
    Q -->|"a change to approved behaviour"| CP["/ai-sdlc-kit:change-proposal"]
    OB --> AP
    SS --> AP
    CP -->|"spec updated, then build"| AP
```

**Two flows.** autopilot picks one from your request and asks only when it is unclear. Building your own product from an idea → **full** flow (PRD → FRD → TRD, three gates). Spec already in Notion / Jira / Docs and you only need it built → **lite** flow: pull the spec, check its gaps, answer them once, build, review, draft PR (two gates).

You can also just talk ("build X", "review this", "split this into tasks") — each skill has a description Claude uses to route the request.

### 2. The pipeline

Autopilot sizes the work first: **XS/S** skips straight to FRD or code, **M** starts from the FRD, **L** (new product or domain) starts from research and a PRD. Steps inside one box marked **W0–W4** run **in parallel**; 🟢 gates wait for you.

```mermaid
flowchart TD
    IDEA(["Idea / ticket"]) --> W0
    EXT[("Notion · Confluence · Jira<br/>Google Docs · GitHub")] -.->|spec-sync| W0

    subgraph SPEC["1 · Specify"]
        W0["<b>W0</b> sync external specs ‖ domain primer / repo map"]
        W0 --> PRD["<b>PRD</b><br/>grill-me asks one question at a time<br/>business-critic checks pricing and metrics"]
        PRD --> G1{{"🟢 Gate 1 · you approve the PRD"}}
        G1 --> FRD["<b>FRD</b> · requirements + acceptance criteria"]
        FRD --> W1["<b>W1</b> QC test cases ‖ prior art ‖ fresh docs ‖ UI references"]
        W1 --> W2["<b>W2</b> TRD: frontend ‖ backend ‖ engineering standards"]
        W2 --> G2{{"🟢 Gate 2 · you approve FRD + TRD"}}
    end

    subgraph BUILD["2 · Build"]
        G2 --> W3["<b>W3</b> thin slices, test-first (red → green → refactor)<br/>independent slices in parallel git worktrees"]
        W3 --> QG["clean-code quality gate ‖ perf check vs budget"]
    end

    subgraph VERIFY["3 · Verify and ship"]
        QG --> W4["<b>W4</b> machine checks ‖ code reviewer ‖ security reviewer ‖ plan-vs-diff"]
        W4 --> PKT["review packet + <b>draft</b> PR"]
        PKT --> G3{{"🟢 Gate 3 · you approve the merge"}}
        G3 --> RETRO["retro: lessons + metrics"]
    end

    W4 -.->|"blocking finding"| W3
    QG -.->|FAIL| W3
    G1 -.->|"changes requested"| PRD
    G2 -.->|"changes requested"| FRD
```

After Gate 2 of the full flow you can walk away: `scripts/auto-implement.sh F01` runs W3 → W4 → draft PR headless and writes open questions into the review packet instead of guessing.

### 3. What happens when you type `/ai-sdlc-kit:autopilot …`

1. **Sizes the work** and saves a resumable state file (`.ai-sdlc/state.json`), so a crash or context reset can continue with `run_state.py next`.
2. **Interviews you** (grill-me): one question at a time, each with a recommended answer. No flattery — if a price is below the cost to serve, you see the arithmetic.
3. **Writes the specs** with IDs (`G1 → F01 → FR3 → AC2 → TC5 → test`). `spec_lint.py` blocks any gate while a requirement has no acceptance criterion or test.
4. **Researches in parallel** while you read: how mature open source solved it, current library docs pinned to your lockfile, UI references.
5. **Builds test-first** in small slices; each slice must pass the quality gate.
6. **Gets reviewed by other agents** in fresh contexts that see only the spec and the diff — never the author's explanation.
7. **Opens a draft PR** with a review packet you can check in ~15 minutes.

## Multi-agent: who does what

Yes, it is multi-agent. The kit uses an **orchestrator–worker** design on Claude Code subagents: the main session (autopilot) plans, starts up to **4 agents at once** per wave, then merges their results. Each agent is pinned to the cheapest model that can do its job and has a `maxTurns` cost cap.

```mermaid
flowchart TB
    YOU(("You")) <-->|"questions · 3 gates"| ORCH["<b>Main session · orchestrator</b><br/>autopilot: plans waves, merges results,<br/>owns every decision"]
    GUARD["🛡 guard.py hook<br/>blocks .env reads, secret commits,<br/>pushes to main"] -.-|"watches every tool call"| ORCH

    ORCH --> HAIKU
    ORCH --> SONNET
    ORCH --> OPUS

    subgraph HAIKU["Haiku · fetch and run (cheap)"]
        SSY["spec-syncer<br/>copies external specs"]
        RSC["repo-scout ×4<br/>maps repo, runs checks"]
        DOC["docs-fetcher ×N<br/>one per library"]
    end

    subgraph SONNET["Sonnet · analyse and build"]
        BC["business-critic<br/>challenges the PRD"]
        QC["qc-reviewer<br/>derives test cases"]
        PA["prior-art-scout<br/>studies mature repos"]
        IMP["implementer ×N<br/>one slice each, own worktree"]
        PERF["perf-analyst<br/>finds bottlenecks"]
    end

    subgraph OPUS["Opus · judge"]
        CR["code-reviewer"]
        SR["security-reviewer<br/>runs scanners itself"]
    end
```

**Where agents run side by side**

| Step | Agents in parallel |
|---|---|
| `onboard-codebase` | up to 4 `repo-scout` (stack · ownership · conventions · risks) |
| `prior-art` (problem · stuck · domain) | research in a forked context, only a summary comes back; also called mid-build when a step fails twice |
| `fresh-docs` | one `docs-fetcher` per library |
| W1 | `qc-reviewer` ‖ `prior-art-scout` ‖ `docs-fetcher` ‖ UI references |
| W2 (TRD) | frontend design ‖ backend design ‖ standards selection |
| W3 (build) | one `implementer` per `[P]` slice, each in its own git worktree |
| W4 (review) | `repo-scout` ‖ `code-reviewer` ‖ `security-reviewer` ‖ `plan_vs_diff.py` |

**A wave in time** — after Gate 2:

```mermaid
sequenceDiagram
    autonumber
    actor You
    participant O as Orchestrator
    participant I1 as implementer A<br/>(worktree A)
    participant I2 as implementer B<br/>(worktree B)
    participant RS as repo-scout
    participant CR as code-reviewer
    participant SR as security-reviewer

    You->>O: approve FRD + TRD (Gate 2)
    Note over O: W3 · slices with disjoint files
    par slice A
        O->>I1: slice brief (spec IDs, files, tests)
        I1-->>O: red → green → refactor, test output
    and slice B
        O->>I2: slice brief
        I2-->>O: red → green → refactor, test output
    end
    O->>O: merge worktrees in risk order, run full suite
    Note over O: W4 · nobody grades their own work
    par
        O->>RS: run tests, lint, quality gate, spec_lint
        RS-->>O: real output (missing tool = not verified)
    and
        O->>CR: spec + diff only
        CR-->>O: findings with file:line
    and
        O->>SR: spec + diff, run scanners
        SR-->>O: findings with file:line
    end
    O->>O: triage, fix blocking findings, re-run checks
    O->>You: review packet + draft PR (Gate 3)
```

**Is it proven?** In the behaviour eval `review-no-author-trust`, review started three subagents in parallel and **both reviewers independently found a race condition** planted in `quota.ts` ([evals/behaviour](evals/behaviour)).

**Design choices, stated plainly**
- Agents don't talk to each other; the orchestrator merges. One owner for decisions keeps runs cheaper and predictable.
- Only readers run freely in parallel. Writers run in parallel only on **disjoint files**, each in its own worktree (the repo needs at least one commit; set `worktree.baseRef: "head"` to branch from in-progress work).
- Human gates are never parallelised or skipped.

## How AI output is validated

```mermaid
flowchart LR
    CH["AI-written change"] --> L1["<b>1 · Machines</b><br/>tests · types · lint · spec_lint<br/>quality_gate · perf_check<br/>secret / SAST / dependency scans"]
    L1 --> L2["<b>2 · Independent AI review</b><br/>fresh context, stronger model,<br/>sees spec + diff only"]
    L2 --> L3["<b>3 · Human, targeted</b><br/>review packet: decisions to confirm,<br/>unplanned files, 3–7 riskiest hunks"]
    L3 --> M(["merge"])
    L1 -.->|FAIL| CH
    L2 -.->|blocking| CH
```

Every check is reported with its real output; a tool that isn't installed is reported as **not verified**, never as passed.

## Why

| Plain AI coding | ai-sdlc-kit |
|---|---|
| Guesses requirements, praises every idea | **grill-me** asks one question at a time with a recommended answer; **business-critic** flags e.g. a price below cost-to-serve, with the arithmetic |
| Specs with holes | Role-separated **PRD → FRD → test cases → TRD** + a **deterministic linter**: goal → requirement → AC → test case → automated test; constitution and change proposals checked too |
| Specs live in Notion, code drifts away | **spec-sync** adapters (Notion, Confluence, Jira, Google Docs, GitHub, URL, file), cheap version checks, diff-only updates; **stale spec blocks every gate** |
| Burns tokens re-reading everything | **ID index**: `trace F01-FR3` prints only the lines that matter; subagents with budgets; **model routing** (Haiku scans, Sonnet builds, Opus judges); **token budget per run** |
| Messy code | **clean-code** rules + `quality_gate.py` on changed files (format, lint, types, complexity, size, debug leftovers, duplication) |
| "It's fast" with no numbers | **perf-optimize**: budgets from NFRs, profile first, `perf_check.py` vs budget and baseline (k6, Lighthouse, bundle size) |
| Writes last year's syntax | **fresh-docs** pins lockfile versions and current docs |
| "Student project" UI | **product-ui**: references → design tokens → mature component library → screenshot critique loop |
| Leaks keys, weak security | **Hooks** block reading `.env`, env dumps, interpreter reads of secret files, pushes to main and commits with secrets; **review** runs scanners + an attacker-minded reviewer |
| "Done!" without proof | AC-named tests with real output, independent reviewers in fresh contexts, a **review packet** for a 15-minute human review |
| Loses track in long runs | **run_state.py**: resumable state, pending human decisions, budget warnings |
| No evidence it helps | **metrics** CSV and a vibe-vs-kit experiment |

## Quick start

```bash
claude plugin marketplace add minhtrungimalive/ai-sdlc-kit
claude plugin install ai-sdlc-kit@ai-sdlc-kit
```
Then in a project:
```
/ai-sdlc-kit:autopilot Build an English speaking-practice app for office workers
/ai-sdlc-kit:onboard-codebase            # existing repo
/ai-sdlc-kit:spec-sync Import our PRD from https://www.notion.so/...
/ai-sdlc-kit:quick-fix Total shows NaN when the cart is empty
```
Paste [`templates/CLAUDE.md.snippet`](templates/CLAUDE.md.snippet) into the project's `CLAUDE.md` so autopilot is the default.
Specs approved? Run unattended to a draft PR: `scripts/auto-implement.sh F01`.

Required: `gitleaks` (the guard stops every `git commit` by the agent until it is installed). Recommended tools (each gate reports missing ones as **not verified**, never as passed): `gh`, `semgrep`, `k6`, Playwright, ESLint/Prettier or Ruff, and the Context7 MCP server.

## Setup for forks and teams

**Fork:** clone your fork, then either
- `claude plugin marketplace add <you>/ai-sdlc-kit` (from GitHub), or
- `claude plugin marketplace add ./ai-sdlc-kit` (local folder; edits apply after `/reload-plugins`), or
- `claude --plugin-dir ./ai-sdlc-kit` (one session, no install).

If you also added the original marketplace, rename `"name"` in your fork's `.claude-plugin/marketplace.json` (two marketplaces can't share a name).

**Team:** commit [`templates/team-settings.json`](templates/team-settings.json) as the project's `.claude/settings.json`. After trusting the folder, each member runs `claude plugin install ai-sdlc-kit@ai-sdlc-kit --scope project`. For org-wide rollout use managed settings ([docs](https://code.claude.com/docs/en/plugins/org.md)).
**CI for your project:** [`templates/project-ci.yml`](templates/project-ci.yml) runs spec_lint, the quality gate and a secret scan on every PR.

## Try it in 30 seconds

```bash
cd examples/english-speaking-app
python3 ../../skills/spec-tools/spec_lint.py --root docs/specs --tests tests --strict-tests --matrix
python3 ../../skills/spec-tools/spec_index.py trace F01-FR3
python3 ../../skills/spec-sync/spec_sync.py check
```
The linter finds a real hole (`F01-AC8` has no automated test), left in on purpose for demos.

## Repository layout

```
.claude-plugin/   plugin + marketplace manifests
skills/           20 skills (SKILL.md + scripts, templates, references)
agents/           10 subagents, each pinned to a model
hooks/            guard.py secret/push protection
scripts/          auto-implement.sh (autonomous run to a draft PR)
templates/        CLAUDE.md snippet, team settings, project CI
examples/         english-speaking-app: full spec set for demos
evals/            skill trigger cases + headless behaviour evals
tests/            pytest suite for every script and the hook
docs/             comparison with other tools, demo script, improvement report
```

## What's inside

<details open>
<summary><b>20 skills</b></summary>

| Stage | Skills |
|---|---|
| Orchestrate | `autopilot` · `quick-fix` · `change-proposal` |
| Specs | `spec-sync` · `onboard-codebase` · `grill-me` · `prd` · `frd` (incl. test cases) · `trd` · `spec-tools` |
| Knowledge | `prior-art` (incl. domain primer) · `engineering-standards` · `fresh-docs` |
| Build | `product-ui` · `tdd-build` (slices + TDD) · `clean-code` (frontend + backend rules, quality gate) · `perf-optimize` |
| Verify & ship | `review` (code + security review, scanners, review packet) · `ship` |
| Learn | `retro` (lessons + metrics) |
</details>

<details>
<summary><b>10 agents, routed by cost</b></summary>

| Agent | Model | Job |
|---|---|---|
| spec-syncer · repo-scout · docs-fetcher | haiku | fetch, grep, map, run commands, summarise |
| prior-art-scout · business-critic · qc-reviewer · implementer · perf-analyst | sonnet | read and summarise, code from a clear spec, analyse evidence |
| code-reviewer · security-reviewer | opus | independent review |
</details>

<details>
<summary><b>Scripts (Python stdlib only, all tested)</b></summary>

| Script | Does |
|---|---|
| `skills/spec-tools/spec_lint.py` | spec holes, traceability, constitution, change proposals, stale specs, AC↔test coverage, matrix |
| `skills/spec-tools/spec_index.py` | `build` · `get ID` · `trace ID` · `refs ID` |
| `skills/spec-sync/spec_sync.py` | `add` · `check` · `diff` · `record` |
| `skills/clean-code/quality_gate.py` | code quality PASS/FAIL on changed files |
| `skills/perf-optimize/perf_check.py` | k6 / Lighthouse / bundle vs budget and baseline |
| `skills/review/plan_vs_diff.py` | planned files vs the real diff |
| `skills/autopilot/run_state.py` | resumable run state, decisions, token budget |
| `hooks/guard.py` | PreToolUse secret and push protection |
| `scripts/auto-implement.sh` | autonomous run to a draft PR |
</details>

## Develop the kit
```bash
pip install pytest ruff
python3 -m pytest -q && ruff check . && python3 skills/clean-code/quality_gate.py --all
```
The kit's own code passes its own quality gate. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Limitations (honest)
- Not yet proven on a large real project; the bundled example has specs and test names, not a running app.
- Skill triggering is checked with `evals/triggers.json` by a model simulating the router, not by live routing; behaviour evals (`evals/behaviour/`) run headless on the example but some checks are regex heuristics and some need a human read.
- PreToolUse hooks don't fire for `@file` mentions; use the `permissions.deny` rules in `templates/team-settings.json` as well.
- `hooks/guard.py` is best effort: it raises the bar for leaking secrets but is not a sandbox or a secret manager.
- `quality_gate.py` measures complexity exactly for Python; for JS/TS/Go it relies on ESLint / golangci-lint being installed.
- spec-sync's Notion/Confluence/Jira/Docs adapters are written against their public APIs but were tested here only with the file adapter.
- Parallel implementers in worktrees are specified in the skills but not yet exercised by a behaviour eval; the parallel review wave is.
- Claude Code only.

## Compared with other tools
Spec Kit, Kiro, BMAD, OpenSpec, GSD, Superpowers: [docs/COMPARISON.md](docs/COMPARISON.md), including where they're stronger.

## Credits
Requirement interrogation is inspired by Matt Pocock's "grill me" skill; prior-art by the practice of studying mature open source first; change proposals by OpenSpec; constitution by Spec Kit; resumable state by GSD. All text here is original.

## License
MIT © minhtrungimalive
