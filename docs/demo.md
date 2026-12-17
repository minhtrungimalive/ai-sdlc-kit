# Demo script (15–20 minutes, live)

A walkthrough that answers three questions people usually ask about AI-assisted development: **(1) can the workflow implement on its own, (2) is it current with the industry, (3) how is the AI's output validated?**

## Preparation (1–2 days before)
1. Install the plugin in Claude Code on the demo machine.
2. Create a small real repo (for example the SpeakDaily app from `examples/english-speaking-app`), run `autopilot` for F01 **once end to end**, and keep everything it produced: specs, review packet, draft PR. If the live run is slow, open the saved results.
3. Run the measurement experiment (`retro` skill, `references/metrics.md`): build one small feature twice (plain prompting vs ai-sdlc-kit) and fill in `docs/metrics.csv`. **Real numbers are the strongest evidence.**
4. Install `gitleaks`, `semgrep`, `k6` and Playwright so the security and load checks run for real.

## 1. Industry context (2 min): "is this current?"
> "In 2025 people vibe-coded: prompt, accept the code. In 2026 the shift is to agentic engineering and spec-driven development: GitHub Spec Kit, AWS Kiro, BMAD, OpenSpec. The newest layer is harness engineering: rules, skills, tools, hooks and tests around the agent so it behaves. This kit sits in that layer, and I compared it with the tools on the market."

Open `docs/COMPARISON.md` and point out three differences: **business critic**, **spec linter + token-saving index**, **review packet for the human approver**. State the weaknesses too (Claude Code only, more ceremony than GSD) — it builds trust.

## 2. Specs without holes (5 min)
- Type `/ai-sdlc-kit:autopilot Build an English speaking-practice app for office workers`.
- Show grill-me asking **one question at a time**, each with a recommendation.
- Propose a price of **VND 19,000/month** on purpose. The business critic pushes back with the speech-scoring API cost arithmetic (see CH1 in the example PRD).
- Open the FRD: FR → goal, Given/When/Then acceptance criteria, the edge-case table, the race condition in F01-AC7.
- Run the linter live:
```bash
python3 skills/spec-tools/spec_lint.py --root docs/specs --tests tests --strict-tests --matrix
```
→ it catches **F01-AC8 has no automated test**. Add the test, re-run: 0 errors. Open `TRACEABILITY.md`.

## 2b. Specs that live in Notion: the sync layer (2 min)
> "In real teams the PRD isn't written by AI; it lives in Notion. The kit doesn't make the team move it. It imports specs through adapters, records the source and version, and refuses to build on a stale copy."
```bash
python3 skills/spec-sync/spec_sync.py check      # metadata only, no LLM tokens
```
Edit the price in `upstream/notion-prd-export.md` (simulating an edit in Notion) and run `check` again: the state is `changed`. `spec_lint` now blocks: the spec is stale. `diff` shows exactly the changed lines, so the AI only reads those.

## 3. Saving tokens (2 min)
```bash
python3 skills/spec-tools/spec_index.py trace F01-FR3
```
> "When there's a bug in the 3-sessions-a-day limit, the AI doesn't read every spec. It traces one ID and gets the goal, acceptance criteria, test cases, design rows and test files. Scanning goes to Haiku, coding to Sonnet, decisions and review to Opus."

## 4. Autonomous implementation (3 min): "can it implement on its own?"
- Open the TRD: FRs mapped to frontend/backend files, citing **STD-CON-01** (atomic conditional update) for the quota and **STD-API-02** for idempotency.
- Run `scripts/auto-implement.sh F01` (or open the log of a saved run): implementers write a failing test, make it pass, commit. It ends with a **draft** PR.
- Try `cat .env` in Claude: the hook blocks it. "Security doesn't rely on the prompt alone."

## 4b. Clean code and performance (3 min)
- Run `python3 skills/clean-code/quality_gate.py --all` on this repo: the kit's own code must pass the gate too (ruff, complexity ≤ 10, functions ≤ 50 lines).
> "The kit applies its rules to itself. On its first run the gate caught 13 functions that were too long or too complex in the kit's own code; I wrote tests first and refactored, with the tests keeping behaviour unchanged."
- Open `skills/perf-optimize/SKILL.md`: "measure first, then optimise". Run `perf_check.py` on the sample k6 output to show it FAILs when p95 exceeds the TRD budget or regresses more than 10% from the baseline.

## 5. Validating output (4 min): the hardest question
Open the review packet and walk the **verification pyramid**:
1. **Machine checks (no trust in the AI needed):** tests, typecheck, lint, spec linter, gitleaks/semgrep/audit, k6 against the TRD thresholds.
2. **Independent AI review:** code-reviewer and security-reviewer in fresh contexts, on a stronger model, given only the spec and the diff.
3. **Human judgement where it matters:** decisions taken, **plan vs diff** (unplanned files), the 3–7 riskiest hunks to read, a demo of the P0 flow plus one edge case.

Then show `metrics.csv`: plain prompting vs ai-sdlc-kit on bugs after "done", rework, AC coverage, time and tokens. **Be honest where spec-driven costs more.**

## Common questions
- **"Isn't it slower and more expensive?"** Work is sized: XS skips the specs. Specs cost up front but cut rework later. The numbers are in the metrics.
- **"What if the AI makes things up?"** Every claim needs command output. The spec linter and scanners are fixed checks that don't depend on the model. Reviewers are independent.
- **"How does an existing team adopt it?"** PRD, FRD, test cases and TRD keep their owners: product, BA, QC, dev. AI assists each role; humans still approve at the three gates. Adopt step by step, no rewrite.
- **"AI design looks bad."** Pick real reference products, fix design tokens, use a mature component library, and let the AI screenshot and compare against the references. Taste stays with a human.
- **"Outdated syntax?"** fresh-docs reads versions from the lockfile and the latest docs and writes a "use this, not that" table.
