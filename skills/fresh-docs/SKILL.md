---
name: fresh-docs
description: Pin exact library versions from lockfiles and record current-docs usage rules so code never uses outdated APIs. Use before coding with a framework or library, at project start, after upgrades, or when unsure an API is current.
---

# fresh-docs

Code against today's docs, not training data.

## Steps
1. **Versions** via `docs-fetcher` (haiku): lockfiles only; installed versions, not ranges.
2. **Docs, one docs-fetcher per library in parallel** (max 4): Context7 MCP (`resolve-library-id` → `get-library-docs`, narrow topic) → official docs or migration page → `node_modules/<pkg>` README or `.d.ts`.
3. **Record** `docs/stack-versions.md`, only rules that change how code is written: `| vue | 3.5.x | <script setup lang="ts">, defineModel | Options API in new code | vuejs.org/guide |`.
4. **While coding**: look up any API not verified this session; the table beats memory; a deprecation warning → fix + add a row. Major upgrade → migration guide and codemods first.

## Gate
`docs/stack-versions.md` matches the lockfile.
