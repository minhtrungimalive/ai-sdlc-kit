# API standards

## STD-API-01 Validate at the edge with a schema
Every request body, query and header validated by a schema (zod, pydantic, JSON Schema) before business logic. Reject unknown fields for writes. Limit sizes (body, arrays, strings, uploads).

## STD-API-02 Idempotency keys for non-idempotent writes
POST that creates or moves value accepts `Idempotency-Key`; stored with unique constraint, request hash and response; replay returns the same response.

## STD-API-03 One error format
Use RFC 9457 Problem Details (`type`, `title`, `status`, `detail`, `instance`) plus a stable machine `code`. Never leak stack traces, SQL or internal hostnames.

## STD-API-04 Correct status codes
400 validation, 401 unauthenticated, 403 forbidden, 404 not found (also for resources the caller may not see), 409 conflict, 422 semantic error, 429 rate limited with `Retry-After`, 5xx only for server faults.

## STD-API-05 Cursor pagination for lists
Opaque cursor over a stable sort (created_at, id); max page size enforced. Offset pagination only for small admin lists.

## STD-API-06 Versioning and compatibility
Additive changes only within a version; breaking changes get a new version or a deprecation period with a `Deprecation`/`Sunset` header.

## STD-API-07 Authorization per resource
Check that the caller may access *this* object (owner/tenant) on every request, not just that they are logged in (prevents IDOR / BOLA, OWASP API1).

## STD-API-08 Rate limiting
Per user and per IP limits on auth, expensive and write endpoints; return 429 with `Retry-After`.

## STD-API-09 Contract first
OpenAPI (or typed RPC schema) is generated from or checked against code in CI; the frontend uses generated types.
