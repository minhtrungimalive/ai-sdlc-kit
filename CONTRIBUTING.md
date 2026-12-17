# Contributing

## Ground rules
- Scripts use the Python standard library only (no runtime dependencies). Tests use pytest.
- Every behaviour change to a script or hook comes with a test (write the failing test first).
- The kit must pass its own gates: `python3 -m pytest -q && ruff check . && python3 skills/clean-code/quality_gate.py --all`.
- `claude plugin validate .` must pass.

## Skills
- Every `SKILL.md` uses the same shape:
  ```
  ---
  name: <folder name>
  description: <what it does> - <key behaviours>. Use when <situations, words users type>.
  ---
  # <name>
  <one-line purpose>
  ## Steps      numbered, imperative
  ## Gate       what must be true to finish
  ## Files      scripts / templates / references in the folder (if any)
  ```
- `SKILL.md` stays short (aim < 150 lines): what to do and when. Details, templates and examples go in files next to it, read only when needed.
- The `description` says what the skill does and "Use when…" with words users actually type. Add or update cases in `evals/triggers.json`.
- Shared rules live in `skills/autopilot/references/rules.md`; reference them, don't copy them.
- Never claim a check passed without showing the command; missing tools are "not verified".

## Agents
Pick the cheapest model that can do the job (haiku for fetching/scanning, sonnet for summarising and coding from a clear spec, opus for judgment and review) and say why in the PR.

## Releasing
Update `CHANGELOG.md` and the version in `.claude-plugin/plugin.json`.
