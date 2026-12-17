---
status: draft
owner: tech lead
updated: YYYY-MM-DD
---
# Constitution: <product>

Project-wide rules every phase follows. MUST items are checked: the system TRD needs a `## Constitution check` row for each (✅, or ❌ with an ADR).

## Rules
- **C1** MUST: stack is <framework + version>, <DB>; new runtime dependencies need an ADR.
- **C2** MUST: money, quotas and balances use atomic DB updates (STD-CON-01) and integer minor units (STD-PAY-01).
- **C3** MUST: every endpoint validates input with a schema and checks per-object authorization (STD-API-01, STD-API-07).
- **C4** MUST: no secrets in code, client bundles or logs (STD-SEC-01).
- **C5** MUST: every AC has an automated test named with its ID; quality_gate passes on changed files.
- **C6** SHOULD: p95 latency budgets from the TRD are checked with perf_check before release.

## Open questions
- none
