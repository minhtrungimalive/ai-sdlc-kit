# Concurrency standards

## STD-CON-01 Atomic conditional update for counters, quotas, stock, balances
Prefer one statement that checks and changes: `UPDATE t SET n = n + 1 WHERE id = :id AND n < :limit` and check affected rows. Never read-then-write in application code without a lock. Test it with parallel requests (two at the limit → exactly one succeeds).

## STD-CON-02 Pessimistic lock when several rows must change together
`SELECT … FOR UPDATE` inside a transaction, locking rows in a consistent order (e.g. by id ascending) to avoid deadlocks. Keep the transaction short; no network calls while holding locks.

## STD-CON-03 Optimistic locking for user-edited records
A `version` column; `UPDATE … WHERE id = :id AND version = :v` and bump version. 0 rows → conflict (HTTP 409) and the client re-reads.

## STD-CON-04 Know your isolation level
Default READ COMMITTED allows lost updates if you read-then-write. Use STD-CON-01/02/03, or SERIALIZABLE with retry on serialization failure. Document the choice in the TRD.

## STD-CON-05 Unique constraints are the last line of defence
Enforce business uniqueness (one active subscription per user, one ledger entry per provider event) with DB unique indexes, not only app checks.

## STD-CON-06 Distributed locks only when the DB can't do it
If needed, use a lease with expiry and a fencing token; the protected resource must reject stale tokens. Redis lock without fencing is not safe for correctness, only for efficiency.

## STD-CON-07 Transactional outbox for "write DB + publish event"
Write the event to an outbox table in the same transaction; a relay publishes it. Consumers are idempotent (dedupe by event id). Never dual-write DB and broker.

## STD-CON-08 Sagas for multi-service workflows
Each step has a compensating action; state persisted; steps idempotent. No distributed transactions (2PC) across services.
