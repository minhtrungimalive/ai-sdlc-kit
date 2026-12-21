---
name: spec-tools
description: Look up spec items by ID and lint spec files for holes with deterministic scripts (spec files only, not code). Use after any spec edit, before every gate, and whenever you need a requirement, acceptance criterion or its impact.
---

# spec-tools

Scripts check the spec: same answer every time, near-zero tokens.

## Steps
1. **Look up by ID; never read whole specs.** Run independent lookups in one message.
   ```bash
   python3 <this skill>/spec_index.py build             # after any spec edit
   python3 <this skill>/spec_index.py get F01-AC7 PRD#pricing
   python3 <this skill>/spec_index.py trace F01-FR3     # goal ↑, ACs/TCs ↓, design rows, tests
   python3 <this skill>/spec_index.py refs STD-CON-01
   ```
   Keys: `G1`, `F01`, `F01-FR1`, `F01-AC1`, `F01-TC1`, `PAY-F01-AC1`, `CH1`, `C1`, `CHG-001`, `STD-PAY-01`, `ADR-0001`, headings as `<doc>#<slug>`. Incident: find the AC → `trace` → read only what it lists.
2. **Lint before every gate**
   ```bash
   python3 <this skill>/spec_lint.py --root docs/specs --matrix
   python3 <this skill>/spec_lint.py --root docs/specs --tests src tests --strict-tests --strict-features --matrix   # once code exists
   ```
   What it checks and the writing conventions: `references/conventions.md`.

## Gate
ERROR lines block the gate; report the summary line.

## Files
`spec_lint.py` · `spec_index.py` · `references/conventions.md`
