---
name: clean-code
description: Refactor or clean up messy code and self-check code quality with the quality gate before asking for review; holds the coding rules tdd-build and quick-fix follow. Use for refactoring, clean-up, or "is my code clean enough?".
---

# clean-code

Readable, consistent code, enforced by a gate.

## Rules (priority order)
1. Existing conventions first: read 2–3 neighbouring files before writing.
2. Names say what and why; no team-unknown abbreviations.
3. Function ≤ 50 lines, complexity ≤ 10, nesting ≤ 4, file ≤ 400 lines; early returns.
4. Logic apart from side effects: DB, HTTP, files, time and randomness at the edges, injected.
5. No premature abstraction (rule of three); explicit errors, nothing swallowed; no magic values; comments say why; delete dead code.
Read only what applies: `references/frontend.md` (+ `vue.md` / `react.md`), `references/backend.md`, `references/typescript.md` · `python.md` · `go.md`.

## Steps
1. Write or refactor following the rules; refactor only with tests green, small behaviour-preserving steps, `refactor:` commits apart from `feat:`; big moves need an ADR.
2. Run the gate (tools run concurrently; missing tools = *not verified*):
   ```bash
   python3 <this skill>/quality_gate.py --base main     # changed files only
   python3 <this skill>/quality_gate.py --all           # whole repo
   ```
   Thresholds: `.ai-sdlc/quality.json`.

## Gate
quality_gate PASS on changed files; FAIL blocks review and ship.

## Files
`quality_gate.py` · `references/`
