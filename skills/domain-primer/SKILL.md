---
name: domain-primer
description: Research an unfamiliar product domain and write a one-page primer before the PRD. Use when the user starts a project in a domain they don't know well (games, language learning, fintech, health...). Pass the domain and product idea as arguments.
context: fork
model: sonnet
background: false
---

# domain-primer

You run in your own context and cannot see the conversation. Input: $ARGUMENTS (domain + product idea). Write the primer to `docs/specs/domain-primer.md` and return ≤ 15 lines: file path, "5 things to understand", and decisions the PRD must make.

## Steps
1. If `docs/specs/domain-primer.md` exists and fits, return its summary instead of researching.
2. Research in parallel (one message): leading products ‖ typical architecture and hard problems ‖ reference open source (≤ 3 repos, README + structure, with license) ‖ pitfalls and regulations. ~10 sources total.
3. Write from `template.md`, about one page: glossary (10–20 terms), how 3–5 leading products do it, architecture, hard problems, reference repos, pitfalls, decisions for the PRD, 5 things to understand. Cite sources; mark uncertain points.

## Gate
File written; the summary returned.

## Files
`template.md`
