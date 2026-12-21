---
name: review
description: Independent verification by fresh-context reviewers (not a self-check) - machine checks, code and security review, scanners, plan-vs-diff and a review packet. Use before shipping or a PR, or when asked for a code review or security check.
---

# review

The author never grades its own work.

## Steps
1. **Wave W4, all in one message** (each returns ≤ 40 lines; never pass your own explanation of the code):
   - `repo-scout` (haiku): tests, typecheck, lint, `quality_gate.py --base main`, `spec_lint.py --tests … --strict-tests --strict-features`, `perf_check.py` if NFRs. Real output; missing tools = *not verified*.
   - `code-reviewer` (opus): spec folder + diff range + cited STD ids → conformance, correctness, tests, maintainability.
   - `security-reviewer` (opus): same inputs; runs the scanners in `references/security.md` itself → authz, injection, secrets, business-rule abuse.
   - `python3 <this skill>/plan_vs_diff.py docs/specs/features/Fxx-<slug>/trd.md main` → unplanned files, untouched planned files.
2. **Merge** the four results (you own this step), then **triage**: fix / won't fix (evidence) / follow-up. Fix blocking ones, re-run the affected checks, show output.
3. **Packet** → `docs/reviews/<feature>-<date>.md` per `references/packet.md`.

## Gate
No blocking findings; security and quality PASS; every check listed with its real result or "not verified". FAIL blocks `ship`.

## Files
`plan_vs_diff.py` · `references/security.md` · `references/packet.md`
