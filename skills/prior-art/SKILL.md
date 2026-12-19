---
name: prior-art
description: Look up how others solved it before guessing - a hard technical problem (mature open-source repos), a build stuck on the same failure, or an unfamiliar domain (one-page primer). Use for retry, rate limiting, auth, sync, caching, queues, permissions; when stuck; or a new domain (games, fintech...).
context: fork
agent: prior-art-scout
background: false
---

# prior-art

You run in your own context and cannot see the conversation. Input: $ARGUMENTS = mode + details:
- `problem`: the problem in one sentence, stack, license/dependency constraints.
- `stuck`: the same, plus what was tried and the exact failing output.
- `domain`: the domain and the product idea.

## Steps (problem, stuck)
1. **Confidence gate** (problem only): standard approach known, edge cases listable, being wrong cheap? Then return `Prior art: skipped – <reason>`. Never for CRUD, plain UI, renames or known-cause bugs. `stuck` always researches.
2. **Cache**: if `docs/prior-art/<slug>.md` or the domain primer covers it, return that (for `stuck`, only if it explains the failure).
3. **Research** ≤ 3 mature repos (age ≥ 3 y, active, many contributors, real tests, clear license): search candidates first, then read the repos in parallel (README → core file → tests → bug issues), sparse shallow clones only. For `stuck`, start from the failing output: search issues and tests for the same error or case.
4. **Decide**: A adopt a library · B learn the pattern, write lean · C design yourself with the edge cases found. License: MIT/Apache/BSD short snippets with notice; GPL/AGPL/none ideas only.
5. **Save** `docs/prior-art/<slug>.md` from `template.md` (decision + "Revisit when").

## Domain mode
Read `domain.md` and follow it instead of the steps above.

## Gate
Return ≤ 30 lines: decision (for `stuck`: the likely cause and the next thing to try), edge cases to turn into test cases (with source links), pitfalls, note path.

## Files
`template.md` · `domain.md` · `domain-template.md`
