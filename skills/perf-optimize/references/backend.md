# Backend performance

**Measure under realistic load (k6), not idle**: Node `clinic doctor|flame` or `0x` · Python `py-spy record -o profile.svg -- python app.py` · Go `pprof` · DB `EXPLAIN (ANALYZE, BUFFERS)` per hot query and `pg_stat_statements` · OpenTelemetry spans around DB and external calls. Look at p95/p99, not averages.

**Fixes, biggest first**
1. Queries: missing index, N+1 (join / `IN (...)` / dataloader), select only needed columns, paginate (STD-API-05).
2. External calls: timeouts (STD-REL-01), independent calls in parallel, cache stable responses with TTL/invalidation (STD-REL-07), batch.
3. Request path: slow work to a queue (STD-REL-04), stream large responses, compress JSON > ~1 KB.
4. Resources: pools sized to DB limits, reused clients, no heavy per-request init.
5. Concurrency: no global locks on hot paths; atomic conditional updates (STD-CON-01).

Every per-user cache key includes the user/tenant, with an invalidation test.
