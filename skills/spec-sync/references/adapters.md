# spec-sync adapters

| Adapter | ref | Version check (script, no LLM tokens) | Pull (spec-syncer) |
|---|---|---|---|
| notion | page id or URL | `last_edited_time` (env `NOTION_TOKEN`) | Notion MCP `notion-fetch` |
| confluence | page id | `version.number` (env `CONFLUENCE_BASE_URL`, `CONFLUENCE_EMAIL`, `CONFLUENCE_TOKEN`) | Atlassian MCP / REST body |
| jira | issue key | `fields.updated` (env `JIRA_BASE_URL`, `JIRA_EMAIL`, `JIRA_TOKEN`) | Atlassian MCP / REST |
| gdoc | file id | `modifiedTime,version` (env `GOOGLE_ACCESS_TOKEN`) | Drive MCP export as text |
| github | `owner/repo:path@branch` | blob sha via `gh api` | `gh api` raw content |
| url | URL | ETag / Last-Modified | WebFetch |
| file | path | sha256 | read |
| manual | description | human confirms | human pastes |

- No credentials or network → state `agent-check`; spec-syncer reads the version through the MCP connector. Notion's MCP has no metadata-only call, so spec-syncer reads the page in its own context and returns only the timestamp.
- Credentials come from the shell environment, never `.env` files (blocked by the guard hook and the team deny rules).
- States: `in-sync` · `changed` · `local-edited` · `agent-check` · `new`. `check` exits 1 on `changed` / `local-edited` / `new`; spec_lint errors on `changed` / `local-edited`.
- New source = one function in `ADAPTERS` (spec_sync.py) + one row here.
