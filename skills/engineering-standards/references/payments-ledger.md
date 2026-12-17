# Payments & ledger standards

## STD-PAY-01 Money is never a float
Store amounts as integer minor units (e.g. VND has 0 decimals, USD cents) or a fixed-precision decimal type, always with an ISO 4217 currency code next to the amount. Never add amounts of different currencies. Round once, at a defined step, with a documented rounding mode.

## STD-PAY-02 Double-entry ledger, append-only
Every money movement is a journal transaction with ≥ 2 entries whose debits and credits sum to zero. Entries are immutable: corrections are new reversing entries, never UPDATE/DELETE. Keep `transaction_id`, `account_id`, `amount`, `currency`, `direction`, `created_at`, `reference` (business id).

## STD-PAY-03 Balance = derived, cached safely
The source of truth is the ledger. A cached `balance` column is allowed only if it is updated in the **same DB transaction** as the entries, with a conditional update that prevents overdraft: `UPDATE accounts SET balance = balance - :amt WHERE id = :id AND balance >= :amt` → 0 rows means insufficient funds (see STD-CON-01). Reconcile cache vs ledger sum nightly.

## STD-PAY-04 Idempotency on every money-moving request
Clients send an `Idempotency-Key`; the server stores key + request hash + response with a unique constraint and returns the stored response on retry. Same key with a different payload → 409/422. Keys expire after a documented window (e.g. 24 h). See STD-API-02.

## STD-PAY-05 Provider calls and webhooks
Outbound payment calls carry our idempotency key to the provider. Webhooks: verify signature, dedupe by provider event id, process asynchronously, and treat them as at-least-once and possibly out of order (use state machines: pending → succeeded/failed, never back).

## STD-PAY-06 State machine for payments
Explicit states and allowed transitions enforced in code and DB (check constraint or transition table). Unknown provider result = `pending`, resolved by polling or webhook, never guessed.

## STD-PAY-07 Daily reconciliation
Compare internal ledger with provider settlement reports; mismatches create alerts and a review queue, never auto-fixes.

## STD-PAY-08 Audit and access
Every money operation logs actor, reason, before/after, request id. Admin adjustments require a second approver. PCI: never store card numbers; use the provider's tokens.
