# Review packet → `docs/reviews/<feature>-<YYYY-MM-DD>.md`

Machine-verified facts first; point the human only at what needs judgment. Keep it under ~2 screens; link to details.

1. **Summary**: feature, slices, commits, one paragraph of what changed.
2. **Decisions for the human** (first): assumptions, challenges (CH) and resolutions, anything uncertain.
3. **Plan vs diff**: output of `plan_vs_diff.py`; unplanned and untouched files as checkboxes.
4. **Spec coverage**: spec_lint `--tests --strict-tests` summary, link to TRACEABILITY.md, ACs covered only manually.
5. **Checks**: exact commands + summary lines (tests, typecheck, lint, build). Not run = **not verified**.
6. **Code quality**: quality_gate summary (tools run, not-verified tools, problems).
7. **Security**: report from `security.md`.
8. **Performance**: perf_check table, or "not run" + reason.
9. **UI**: screenshots (mobile + desktop, key states).
10. **Read these hunks**: 3–7 riskiest (money, auth, concurrency, migrations, deletes, external calls) with file:line and why.
11. **Checklist**
```
- [ ] Decisions acceptable
- [ ] Each unplanned change justified
- [ ] Risky hunks read and correct
- [ ] P0 flow demo matches the FRD (incl. one edge case)
- [ ] Security PASS, no high finding waived without reason
- [ ] Quality gate PASS; performance meets NFRs or the gap is accepted
```
