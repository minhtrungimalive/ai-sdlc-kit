#!/usr/bin/env python3
"""run_state: durable state for long autopilot runs, so a new session (or a context reset) can resume.

File: .ai-sdlc/state.json (commit it on the feature branch; it is small and human-readable).

  start F01 --size M [--mode interactive|autonomous] [--flow full|lite]
                                                        begin a run; budget from size; lite = spec exists, build it
  phase <name> <pending|running|done|skipped|blocked> [--note TEXT]
  decide "<question>" [--answer TEXT]                   record a decision waiting for (or given by) the human
  cost --tokens N [--minutes M]                         add usage (from /cost); warns when over budget
  show                                                  print the state
  next                                                  print the next phase to run (for resuming)
  times                                                 phase durations, wall clock, time saved by parallel waves
"""

import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

STATE = Path(".ai-sdlc/state.json")
PHASES = [
    "spec-sync",
    "gap-check",
    "domain-primer",
    "prd",
    "frd",
    "test-cases",
    "trd",
    "product-ui",
    "tdd-build",
    "perf-optimize",
    "review",
    "ship",
    "retro",
]
SIZE_PHASES = {
    "XS": ["tdd-build", "review", "ship"],
    "S": ["frd", "test-cases", "tdd-build", "review", "ship"],
    "M": ["frd", "test-cases", "trd", "tdd-build", "perf-optimize", "review", "ship", "retro"],
    "L": [p for p in PHASES if p != "gap-check"],
}
# lite: the spec already exists upstream; pull it, check its gaps, build (same phases for every size)
LITE_PHASES = ["spec-sync", "gap-check", "tdd-build", "review", "ship"]
# default token budgets per run (override in .ai-sdlc/config.json {"budgets": {"M": 600000}})
BUDGETS = {"XS": 60_000, "S": 200_000, "M": 800_000, "L": 2_500_000}


def now():
    fixed = os.environ.get("RUN_STATE_NOW")  # tests only
    return fixed or dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def load():
    if not STATE.exists():
        sys.exit("no run in progress: start one with `run_state.py start F01 --size M`")
    return json.loads(STATE.read_text(encoding="utf-8"))


def save(s):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    s["updated_at"] = now()
    STATE.write_text(json.dumps(s, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def budget_for(size):
    cfg = Path(".ai-sdlc/config.json")
    custom = json.loads(cfg.read_text(encoding="utf-8")).get("budgets", {}) if cfg.exists() else {}
    return int(custom.get(size, BUDGETS[size]))


def cmd_start(a):
    s = {
        "feature": a.feature,
        "size": a.size,
        "mode": a.mode,
        "flow": a.flow,
        "started_at": now(),
        "phases": {p: "pending" for p in (LITE_PHASES if a.flow == "lite" else SIZE_PHASES[a.size])},
        "notes": {},
        "decisions": [],
        "usage": {"tokens": 0, "minutes": 0},
        "budget_tokens": budget_for(a.size),
    }
    save(s)
    phases = ", ".join(s["phases"])
    print(f"run started: {a.feature} size {a.size} · phases: {phases} · budget {s['budget_tokens']:,} tokens")


def cmd_phase(a):
    s = load()
    if a.name not in s["phases"]:
        s["phases"][a.name] = "pending"  # allow adding a phase mid-run (e.g. size upgraded)
    s["phases"][a.name] = a.status
    times = s.setdefault("times", {}).setdefault(a.name, {})
    if a.status == "running":
        times["started"] = now()
        # shortcut: a phase sent back keeps only its last span, sum the spans if rework time matters
        times.pop("ended", None)
    elif a.status in ("done", "skipped") and "started" in times:
        times["ended"] = now()
    if a.note:
        s["notes"][a.name] = a.note
    save(s)
    print(f"{a.name}: {a.status}")
    if a.status == "done" and "started" not in times:
        print(f"warning: {a.name} was never marked running, so it is not timed; mark a phase running when it starts")


def cmd_decide(a):
    s = load()
    open_q = next((d for d in s["decisions"] if d["question"] == a.question), None)
    if open_q is None:
        open_q = {"question": a.question, "answer": None, "asked_at": now()}
        s["decisions"].append(open_q)
    if a.answer:
        open_q.update(answer=a.answer, answered_at=now())
    save(s)
    print(f"decision {'answered' if a.answer else 'waiting'}: {a.question}")


def cmd_cost(a):
    s = load()
    s["usage"]["tokens"] += a.tokens
    s["usage"]["minutes"] += a.minutes
    save(s)
    used, budget = s["usage"]["tokens"], s["budget_tokens"]
    print(f"usage {used:,}/{budget:,} tokens ({used / budget:.0%})")
    if used > budget:
        print("OVER BUDGET: stop and ask the human whether to continue, cut scope, or switch cheaper models.")
        return 1
    return 0


def next_phase(s):
    waiting = [d["question"] for d in s["decisions"] if not d["answer"]]
    if waiting:
        return f"blocked: waiting for the human on: {waiting[0]}"
    blocked = [p for p, st in s["phases"].items() if st == "blocked"]
    if blocked:
        return f"blocked: {blocked[0]} ({s['notes'].get(blocked[0], 'see notes')})"
    todo = [p for p, st in s["phases"].items() if st in ("pending", "running")]
    return f"next: {todo[0]}" if todo else "done: all phases complete"


ICONS = {"done": "✅", "skipped": "⏭", "blocked": "⛔", "running": "▶"}


def cmd_show(a):
    s = load()
    tokens = f"{s['usage']['tokens']:,}/{s['budget_tokens']:,}"
    print(f"{s['feature']} · size {s['size']} · flow {s.get('flow', 'full')} · {s['mode']} · tokens {tokens}")
    for p, st in s["phases"].items():
        note = f" — {s['notes'][p]}" if p in s["notes"] else ""
        print(f"  {ICONS.get(st, '·')} {p}: {st}{note}")
    for d in s["decisions"]:
        print(f"  ? {d['question']} → {d['answer'] or 'WAITING'}")
    print(next_phase(s))


def cmd_next(a):
    print(next_phase(load()))


def fmt(seconds):
    m, sec = divmod(int(seconds), 60)
    return f"{m // 60}h {m % 60}m {sec}s" if m >= 60 else f"{m}m {sec}s"


def timed_spans(s):
    """(name, start, end) for each phase with both stamps; prints each, then the done phases that have none."""
    spans = []
    for name, t in s.get("times", {}).items():
        if "started" in t and "ended" in t:
            start, end = dt.datetime.fromisoformat(t["started"]), dt.datetime.fromisoformat(t["ended"])
            spans.append((name, start, end))
            print(f"  {name}: {fmt((end - start).total_seconds())}")
    timed = {name for name, _, _ in spans}
    for name in (p for p, st in s["phases"].items() if st == "done" and p not in timed):
        print(f"  {name}: not timed (never marked running)")
    return spans


def cmd_times(a):
    spans = timed_spans(load())
    if not spans:
        print("no timed phases yet: mark phases `running` then `done`")
        return 0
    wall = (max(e for _, _, e in spans) - min(s for _, s, _ in spans)).total_seconds()
    total = sum((e - s).total_seconds() for _, s, e in spans)
    saved = fmt(max(total - wall, 0))
    print(f"wall clock: {fmt(wall)} · sum of phases: {fmt(total)} · saved by parallel waves: {saved}")
    return 0


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("start")
    st.add_argument("feature")
    st.add_argument("--size", choices=list(SIZE_PHASES), required=True)
    st.add_argument("--mode", choices=["interactive", "autonomous"], default="interactive")
    st.add_argument("--flow", choices=["full", "lite"], default="full")
    ph = sub.add_parser("phase")
    ph.add_argument("name")
    ph.add_argument("status", choices=["pending", "running", "done", "skipped", "blocked"])
    ph.add_argument("--note")
    de = sub.add_parser("decide")
    de.add_argument("question")
    de.add_argument("--answer")
    co = sub.add_parser("cost")
    co.add_argument("--tokens", type=int, default=0)
    co.add_argument("--minutes", type=int, default=0)
    sub.add_parser("show")
    sub.add_parser("next")
    sub.add_parser("times")
    return ap.parse_args()


def main():
    a = parse_args()
    handlers = {
        "start": cmd_start,
        "phase": cmd_phase,
        "decide": cmd_decide,
        "cost": cmd_cost,
        "show": cmd_show,
        "next": cmd_next,
        "times": cmd_times,
    }
    return handlers[a.cmd](a) or 0


if __name__ == "__main__":
    sys.exit(main())
