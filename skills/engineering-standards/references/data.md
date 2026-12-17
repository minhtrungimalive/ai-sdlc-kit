# Data standards

## STD-DATA-01 Migrations are versioned, reviewed and reversible in practice
Use a migration tool; never edit applied migrations. Breaking changes use expand → migrate → contract across releases (add column, backfill, switch reads, drop later).

## STD-DATA-02 Constraints in the database
NOT NULL, foreign keys, check constraints and unique indexes express the business rules the FRD states.

## STD-DATA-03 Index for the queries you run
Each new query on a hot path has a supporting index; verified with the query plan.

## STD-DATA-04 Time
Store timestamps in UTC (`timestamptz`); convert at the edge. Business "days" use an explicit time zone stated in the FRD.

## STD-DATA-05 PII and retention
Classify fields (public, internal, PII, sensitive). Retention period per class written in the TRD and enforced by a job. Support export and deletion on user request.

## STD-DATA-06 Backups that are tested
Automated backups with point-in-time recovery; a restore drill at least once per quarter.
