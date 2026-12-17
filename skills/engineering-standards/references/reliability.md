# Reliability & performance standards

## STD-REL-01 Every network call has a timeout
Connect and total timeouts on every outbound call, shorter than the caller's own timeout. No unbounded waits.

## STD-REL-02 Retries only when safe
Retry idempotent operations (or ones protected by STD-API-02) on transient errors, with exponential backoff + jitter and a max attempt count. Never retry 4xx except 408/429. Respect `Retry-After`.

## STD-REL-03 Circuit breaker and fallbacks
Wrap flaky dependencies; fail fast when open; show a degraded but honest UI (e.g. "scoring unavailable, try again").

## STD-REL-04 Queues for slow or bursty work
Move slow work off the request path; jobs idempotent; dead-letter queue with alerting; visibility timeouts longer than job duration.

## STD-REL-05 Load test against the TRD's numbers
k6 (or similar) scripts with thresholds equal to the NFRs (e.g. `http_req_duration{p(95)}<4000`, error rate < 1%) run before release on a production-like environment. Results go into the review packet.

## STD-REL-06 No N+1, bounded queries
Every list query paginated and indexed; check query plans for hot paths; batch or join instead of per-row queries.

## STD-REL-07 Caching with a clear invalidation rule
Cache only with a defined TTL or invalidation event; never cache per-user data in shared caches without the user key.

## STD-REL-08 Observability
RED metrics (rate, errors, duration) per endpoint; traces across services; alerts on SLO burn, not on every error.
