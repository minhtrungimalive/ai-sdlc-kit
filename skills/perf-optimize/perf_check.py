#!/usr/bin/env python3
"""perf_check: compare measured performance with the budget and the last accepted baseline.

Usage:
  python3 perf_check.py [--budget .ai-sdlc/perf-budget.json] [--baseline .ai-sdlc/perf-baseline.json]
                        [--k6 k6-summary.json] [--lighthouse lhr.json] [--size size-limit.json]
                        [--save-baseline] [--json]

Inputs (any subset):
  --k6          `k6 run --summary-export=k6-summary.json` or a handleSummary() JSON
  --lighthouse  Lighthouse JSON report (`lighthouse <url> --output=json`, or LHCI's lhr-*.json)
  --size        `size-limit --json` output
Budget (.ai-sdlc/perf-budget.json), numbers from the TRD's NFRs, e.g.
  {"k6": {"http_req_duration.p(95)": 4000, "http_req_failed.rate": 0.01},
   "lighthouse": {"largest-contentful-paint": 2500, "cumulative-layout-shift": 0.1,
                  "total-blocking-time": 200, "performance-score": 0.9},
   "bundle": {"app": 200000},
   "regression_pct": 10}
Rules: a metric FAILS when it breaks its budget, or when it is worse than the baseline by more than
regression_pct. "performance-score" is higher-is-better; everything else lower-is-better.
--save-baseline writes the current numbers as the new baseline (only after the human accepts them).
Exit 1 on FAIL.
"""

import argparse
import json
import sys
from pathlib import Path

HIGHER_IS_BETTER = {"performance-score"}


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def k6_metrics(d):
    out = {}
    for name, m in d.get("metrics", {}).items():
        vals = m.get("values", m)  # handleSummary nests under "values"; --summary-export doesn't
        for k, v in vals.items():
            if isinstance(v, (int, float)):
                key = "rate" if k in ("value", "rate") and name.endswith(("failed", "_rate", "checks")) else k
                out[f"{name}.{key}"] = float(v)
    return out


def lighthouse_metrics(d):
    lhr = d.get("lhr", d)
    out = {}
    for k, a in lhr.get("audits", {}).items():
        if isinstance(a, dict) and isinstance(a.get("numericValue"), (int, float)):
            out[k] = float(a["numericValue"])
    perf = lhr.get("categories", {}).get("performance", {}).get("score")
    if isinstance(perf, (int, float)):
        out["performance-score"] = float(perf)
    return out


def size_metrics(d):
    return {item.get("name", f"bundle{i}"): float(item["size"]) for i, item in enumerate(d) if "size" in item}


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget", default=".ai-sdlc/perf-budget.json")
    ap.add_argument("--baseline", default=".ai-sdlc/perf-baseline.json")
    ap.add_argument("--k6")
    ap.add_argument("--lighthouse")
    ap.add_argument("--size")
    ap.add_argument("--save-baseline", action="store_true")
    ap.add_argument("--json", action="store_true")
    return ap.parse_args()


def collect(a):
    readers = {
        "k6": (a.k6, k6_metrics),
        "lighthouse": (a.lighthouse, lighthouse_metrics),
        "bundle": (a.size, size_metrics),
    }
    return {group: fn(load(path)) for group, (path, fn) in readers.items() if path}


def judge(k, v, budget, base, reg):
    """Returns (status, delta_pct). Budget breaks win over regressions."""
    hib = k in HIGHER_IS_BETTER
    status = "over budget" if budget is not None and ((v < budget) if hib else (v > budget)) else "ok"
    delta = (v - base) / abs(base) * 100 if base not in (None, 0) else None
    if delta is not None and status == "ok" and (-delta if hib else delta) > reg:
        status = f"regressed >{reg:g}%"
    return status, delta


def evaluate(current, budget, baseline, reg):
    rows = []
    for group, metrics in current.items():
        gbudget, gbase = budget.get(group, {}), baseline.get(group, {})
        for k in sorted(set(gbudget) | (set(metrics) & set(gbase))):
            v = metrics.get(k)
            if v is None:
                rows.append((group, k, None, gbudget.get(k), None, None, "missing"))
                continue
            status, delta = judge(k, v, gbudget.get(k), gbase.get(k), reg)
            rows.append((group, k, v, gbudget.get(k), gbase.get(k), delta, status))
    return rows


def fmt(x):
    return "-" if x is None else (f"{x:.3g}" if abs(x) < 10 else f"{x:,.0f}")


def render(rows, failed, reg, has_budget):
    print(f"perf_check: {'FAIL' if failed else 'PASS'} (regression limit {reg:g}%)")
    print(f"| {'metric':42} | {'value':>10} | {'budget':>10} | {'baseline':>10} | {'Δ%':>7} | status |")
    print(f"|{'-' * 44}|{'-' * 12}|{'-' * 12}|{'-' * 12}|{'-' * 9}|--------|")
    for g, k, v, b, base, d, s in rows:
        print(
            f"| {g + ':' + k:42} | {fmt(v):>10} | {fmt(b):>10} | {fmt(base):>10} | "
            f"{'-' if d is None else f'{d:+.1f}':>7} | {'✅' if s == 'ok' else '❌ ' + s} |"
        )
    if not has_budget:
        print("No budget file: take the numbers from the TRD's NFRs and write .ai-sdlc/perf-budget.json.")


def save_baseline(path, baseline, current, quiet):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    merged = dict(baseline)
    for g, m in current.items():
        merged.setdefault(g, {}).update(m)
    Path(path).write_text(json.dumps(merged, indent=1) + "\n", encoding="utf-8")
    print(f"baseline saved → {path}", file=sys.stderr if quiet else sys.stdout)


def main():
    a = parse_args()
    current = collect(a)
    if not current:
        print("perf_check: no measurements given (--k6 / --lighthouse / --size). Nothing verified.")
        return 2
    budget = load(a.budget) if Path(a.budget).exists() else {}
    baseline = load(a.baseline) if Path(a.baseline).exists() else {}
    reg = float(budget.get("regression_pct", 10))
    rows = evaluate(current, budget, baseline, reg)
    failed = any(r[6] != "ok" for r in rows)
    if a.json:
        keys = ("group", "metric", "value", "budget", "baseline", "delta_pct", "status")
        print(
            json.dumps(
                {"result": "FAIL" if failed else "PASS", "rows": [dict(zip(keys, r, strict=True)) for r in rows]},
                indent=1,
            )
        )
    else:
        render(rows, failed, reg, bool(budget))
    if a.save_baseline:
        save_baseline(a.baseline, baseline, current, a.json)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
