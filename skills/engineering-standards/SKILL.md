---
name: engineering-standards
description: Cite proven engineering standards by ID (payments/ledgers, concurrency, API contracts, security, reliability, data) in designs and reviews. Use when choosing a standard or pattern for money movement, balances, counters, API contracts, auth, integrations or data changes.
---

# engineering-standards

Don't invent what the industry already settled; cite it.

## Steps
1. List the feature's risk areas (money? counters? external calls? personal data?).
2. `grep -n "^## STD-" references/<file>.md` for titles; read only the standards that apply (several files → one message).
3. Copy them once to the project's `docs/standards/` (so `spec_index.py` indexes them) and cite IDs next to design choices: `… one transaction (STD-CON-01)`. Deviation → ADR.

Files in `references/`: `payments-ledger.md` (STD-PAY: money types, double entry, idempotency, webhooks, reconciliation) · `concurrency.md` (STD-CON: atomic updates, locks, isolation, outbox, sagas) · `api.md` (STD-API) · `security.md` (STD-SEC) · `reliability.md` (STD-REL: timeouts, retries, queues, load, caching) · `data.md` (STD-DATA: migrations, constraints, indexes, PII).

## Gate
Every risky design choice cites an STD ID or an ADR.

## Files
`references/`
