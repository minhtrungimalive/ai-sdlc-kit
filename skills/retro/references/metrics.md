# Metrics

## `docs/metrics.csv` (one row per feature; create with this header)
```
date,feature,mode,size,wall_minutes,tokens_in,tokens_out,cost_usd,grill_questions,spec_lint_errors_found,qc_findings,acs,ac_auto_coverage,quality_gate_problems,p95_ms,bundle_kb,parallel_slices,review_blocking,defects_after_done,rework_cycles,human_corrections
```
- `mode`: `kit` or `vibe` (baseline). Tokens/cost from `/cost`; unknown → blank.
- Holes caught before code: `spec_lint_errors_found`, `qc_findings`.
- `defects_after_done`: bugs found after "done". `rework_cycles`: code changed because a requirement was misunderstood.

## Vibe-vs-kit experiment
Build 2–3 small features twice on separate branches (plain prompting vs the kit), run the same test cases against both, log both rows, and report defects, rework, AC coverage, time and tokens, including where the kit cost more.
