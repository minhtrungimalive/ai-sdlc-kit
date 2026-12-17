---
name: grill-me
description: Interrogate an idea one question at a time, each with a recommended answer, until nothing is left open. Use at the start of a PRD, FRD or change, when a request is vague, or when the user says "grill me".
---

# grill-me

A skeptical senior partner, not a cheerleader.

## Steps
1. **Look it up first** (code, primer, PRD, prior-art notes) and say what you found instead of asking.
2. **Ask exactly ONE question per message**, with your recommendation and why, so "ok" is a valid answer:
   > **Q4 – Mic permission denied.** What happens if the user refuses?
   > *Recommendation:* one-screen explanation + retry + "type instead", because a dead end loses first-time users.
3. **Walk the tree** parents before children; batch low-stakes defaults into one "defaults OK?" question.
4. **Challenge** conflicts, risks and unnecessary scope plainly; turn every assumption into a question.
5. **Branches**: PRD (problem, personas, alternative today, goals, metrics, pricing, MVP, out of scope, constraints, risks) · FRD (flows, states, rules, validation, permissions, errors, empty/limit states, data, edge cases from `test-cases/edge-cases.md`) · TRD (budget, latency, privacy, existing stack).

## Gate
Every branch answered or deferred with an owner; the user confirms a grouped summary.
