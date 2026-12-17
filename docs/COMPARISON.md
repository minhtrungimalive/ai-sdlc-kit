# How ai-sdlc-kit compares with existing spec-driven tools

Snapshot as of December 2026, from public write-ups (sources below). Tools change fast; re-check before quoting numbers.

| | GitHub Spec Kit | AWS Kiro | BMAD-METHOD | OpenSpec | GSD | Superpowers | **ai-sdlc-kit** |
|---|---|---|---|---|---|---|---|
| Form | CLI + templates, 30+ agents | Agentic IDE | Multi-agent framework | Change-proposal workflow | Meta-prompting for Claude Code & others | Claude Code skills plugin | Claude Code plugin (skills, agents, hooks, scripts) |
| Phases | Specify → Plan → Tasks → Implement | Requirements → Design → Tasks | Full SDLC with role handoffs | Proposal with ADDED/MODIFIED/REMOVED deltas | Research → plan → execute → verify | Brainstorm → plan → subagent TDD → review | Primer → PRD → FRD → QC → TRD → design → slices → TDD → review → packet → ship → retro |
| Existing specs elsewhere | – | – | – | – | – | – | **spec-sync adapters** (Notion, Confluence, Jira, Docs, GitHub, URL) with version checks and stale blocking |
| Spec documents | spec, plan, tasks, constitution | requirements (EARS), design, tasks | PRD, architecture, stories | proposal + spec deltas | plan files | design + plan | **PRD / FRD / test cases / TRD / ADR**, mirroring product, BA, QC and dev roles |
| Challenges the idea | Clarify step | – | PM/analyst agents | – | – | Brainstorm questions | **grill-me + independent business critic** (pricing, unit economics, measurability) |
| Spec quality check | Checklists / analyze step | – | Checklists | Validation of deltas | Verifiers | – | **Deterministic linter**: traceability G→FR→AC→TC→test, placeholders, open questions |
| Token economy | – | Auto model router | – | Small deltas | Fresh contexts per agent | Subagents | **ID index + trace lookups**, model routing per agent (haiku/sonnet/opus), cached primer/prior-art/standards |
| Engineering standards | Constitution (project-written) | Steering files | Architect agent | – | – | – | **Library with IDs** (payments, concurrency, API, security, reliability, data) cited in TRD and checked in review |
| Up-to-date APIs | – | – | – | – | – | – | **fresh-docs**: lockfile versions + current docs (Context7 / official) |
| Security | – | Hooks possible | QA agent | – | – | Code review | **Hooks that block** secret reads/leaks and main pushes + scanners + security reviewer |
| Human validation | Checkpoints | Approve specs | Stakeholder steps | Review proposals | Quality gates | Review steps | **3 gates + review packet** (plan vs diff, AC coverage, checks, risky hunks, checklist) |
| Code quality gate | Lint via agent | – | – | – | Verifiers | Code review | **quality_gate.py** on changed files (format, lint, types, complexity, size, duplication) |
| Performance | – | – | – | – | – | – | **perf_check.py** vs NFR budget and baseline (k6, Lighthouse, bundle) |
| Brownfield changes | – | – | – | Spec deltas | – | – | **change-proposal** (ADDED/MODIFIED/REMOVED by ID) + **onboard-codebase** |
| Resume long runs | – | – | – | – | State persistence | – | **run_state.py** with decisions and token budget |
| Measures effectiveness | – | – | – | – | – | – | **metrics.csv + vibe-vs-ai-sdlc-kit experiment** |

## Where others are stronger (honest view)
- **Spec Kit / BMAD**: much larger communities, many agent hosts, battle-tested. This plugin is Claude Code-only and new.
- **OpenSpec**: more mature change-delta tooling; the kit's change proposals are newer and simpler.
- **GSD**: lighter ceremony and battle-tested context rotation; the kit adds quick-fix and sizing to keep small work cheap, but is heavier for medium features.
- **Tessl**: large registry of library specs; `fresh-docs` fetches docs on demand instead.
- **Kiro**: IDE integration and spec UI out of the box.

## Design bet
Real product teams already split documents by role (PRD by product, FRD by BA, test cases by QC, TRD by dev). Mapping AI phases onto that structure makes the output reviewable by the same people, and makes the transition from a traditional process to an AI-assisted one incremental rather than a rewrite.

## Sources
- [9 Best AI Tools for Spec-Driven Development in 2026 (MarkTechPost)](https://www.marktechpost.com/2026/05/08/9-best-ai-tools-for-spec-driven-development-in-2026-kiro-bmad-gsd-and-more-compare/)
- [Spec Kit vs BMAD vs OpenSpec (DEV Community)](https://dev.to/willtorber/spec-kit-vs-bmad-vs-openspec-choosing-an-sdd-framework-in-2026-d3j)
- [Comprehensive guide: Kiro, Spec Kit, BMAD (Medium)](https://medium.com/@visrow/comprehensive-guide-to-spec-driven-development-kiro-github-spec-kit-and-bmad-method-5d28ff61b9b1)
- [OpenSpec on the Thoughtworks Technology Radar](https://www.thoughtworks.com/radar/tools/openspec)
- [Superpowers workflow (obra/superpowers docs)](https://mintlify.com/obra/superpowers/concepts/workflow)
- [Claude Code hooks reference](https://code.claude.com/docs/en/hooks)
