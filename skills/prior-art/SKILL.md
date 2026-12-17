---
name: prior-art
description: Learn how mature open source solved a hard technical problem (approach, edge cases, pitfalls) before designing it. Use for problems like retry, rate limiting, auth, sync, caching, parsing, scheduling, uploads, queues, search or permissions. Pass the problem, stack and constraints as arguments.
context: fork
agent: prior-art-scout
background: false
---

# prior-art

You run in your own context and cannot see the conversation. Input: $ARGUMENTS (problem in one sentence, stack, license/dependency constraints).

## Steps
1. **Confidence gate**: standard approach known, edge cases listable, being wrong cheap? Then return `Prior art: skipped – <reason>`. Never for CRUD, plain UI, renames or known-cause bugs.
2. **Cache**: if `docs/prior-art/<slug>.md` or the domain primer covers it, return that.
3. **Research** ≤ 3 mature repos (age ≥ 3 y, active, many contributors, real tests, clear license): search candidates first, then read the repos in parallel (README → core file → tests → bug issues), sparse shallow clones only.
4. **Decide**: A adopt a library · B learn the pattern, write lean · C design yourself with the edge cases found. License: MIT/Apache/BSD short snippets with notice; GPL/AGPL/none ideas only.
5. **Save** `docs/prior-art/<slug>.md` from `template.md` (decision + "Revisit when").

## Gate
Return ≤ 30 lines: decision, edge cases to turn into test cases (with source links), pitfalls, note path.

## Files
`template.md`
