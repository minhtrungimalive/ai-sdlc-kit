---
name: spec-sync
description: Import and keep in sync specs that live in Notion, Confluence, Jira, Google Docs or another repo, blocking work on stale copies. Use when given a link to an external spec to import, or asked whether specs are up to date; not for summarising a page, or for building from it (autopilot lite).
---

# spec-sync

Upstream is the source of truth; the repo keeps an indexed snapshot that never silently goes stale.

## Steps
1. **Register**: `python3 <this skill>/spec_sync.py add docs/specs/PRD.md --adapter notion --ref <id> --url <link>` (adapters: `references/adapters.md`).
2. **Pull** via `spec-syncer` (haiku): raw text unchanged → `docs/specs/_upstream/<name>.raw.new.md`, returns the version. Several specs → one spec-syncer per spec, all at once.
3. **Normalise** into the prd/frd/trd templates: authors' wording, IDs, `## Source map`, provenance front matter. Never invent; gaps → Open questions + `grill-me`.
4. **Record**: `spec_sync.py record <spec> --version <v>`, then `spec_index.py build` and `spec_lint.py`.
5. **Every run**: `spec_sync.py check` (metadata only, all sources concurrently). `changed` → pull, `spec_sync.py diff`, read **only the diff**, update affected IDs, `trace` impact, `record`; approved specs drop back to draft. `local-edited` → ask: push upstream or discard. `agent-check` → spec-syncer reads the version via MCP.
6. **Write back** upstream only after the human says yes.

## Gate
`check` shows no `changed` / `local-edited`.

## Files
`spec_sync.py` · `references/adapters.md`
