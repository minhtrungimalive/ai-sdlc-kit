---
name: perf-optimize
description: Measure and fix performance against budgets from the TRD, and catch regressions with perf_check.py. Use when a feature has latency, load or bundle-size targets, when something is slow, or before releasing a P0 flow.
---

# perf-optimize

No optimisation without a measurement; stop when the budget is met.

## Steps
1. **Budget**: NFR numbers → `.ai-sdlc/perf-budget.json` (format: `perf_check.py --help`); no NFR → ask via `grill-me`.
2. **Measure in parallel** (same environment before and after): Lighthouse ‖ k6 ‖ bundle size ‖ profiler, as relevant. How: `references/frontend.md`, `references/backend.md`, `references/load-testing.md`.
3. **Bottlenecks**: give the evidence to `perf-analyst` (sonnet) → top 3 with evidence; it doesn't edit code.
4. **Fix** one bottleneck at a time, tests green, `clean-code` gate passing.
5. **Check**: `python3 <this skill>/perf_check.py --k6 k6-summary.json --lighthouse lhr.json --size size.json` → FAIL on budget breach or regression > `regression_pct` (default 10%) vs `.ai-sdlc/perf-baseline.json`; `--save-baseline` only after the human accepts.
6. **Report** the table in the review packet; p95 and bundle KB in `docs/metrics.csv`.

## Gate
perf_check PASS for P0 flows with NFRs, or the gap accepted by the human.

## Files
`perf_check.py` · `references/`
