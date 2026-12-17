# Backend rules

## Before writing
`fresh-docs` for framework/ORM/drivers; read only this slice's TRD rows and cited standards (`spec_index.py get STD-…`). Follow the existing structure; otherwise `handlers` (HTTP only) → `services` (rules, transactions) → `repositories` (DB) → `clients` (external APIs, with timeouts).

## Always
- Validate at the edge with a schema, reject unknown fields on writes (STD-API-01).
- Authorize per object on every handler, with a test that user A can't touch user B's data (STD-API-07, STD-SEC-03).
- Transactions around multi-step writes; counters/balances/quotas via atomic conditional updates (STD-CON-01); idempotency keys on value-moving POSTs (STD-API-02).
- External calls: timeout, safe retry, circuit breaker, never inside a DB transaction holding locks (STD-REL-01..03).
- One error format, no stack traces to clients (STD-API-03). Env validated at boot.
- Structured logs with request id, no secrets/PII (STD-SEC-08). Migrations additive first, DB constraints, indexes for new queries (STD-DATA-01..03).
- Secrets: never read or print `.env` values (learn names from `.env.example`); production secrets come from the platform's secret manager (STD-SEC-01).
- Load: a k6 script per P0 endpoint with NFR thresholds in `load/` (perf-optimize); never report numbers you didn't measure.

## Tests
Unit tests for services; integration tests against a real DB (Testcontainers / docker compose) for transactions and constraints; a concurrency test for every STD-CON item used; AC ids in test names.
