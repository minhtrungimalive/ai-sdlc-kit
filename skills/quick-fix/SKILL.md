---
name: quick-fix
description: Fix a small, well-understood bug, typo, config value or one-file tweak with a failing test first, the quality gate and a light review. Use for "fix this bug/typo"; not for new features or changes to agreed behaviour.
---

# quick-fix

Small change, same evidence.

## Steps
1. **Fits?** Behaviour already clear, few files, no data model / auth / payment / public API. Changes an approved AC → `change-proposal`; grows past S → `autopilot`.
2. **Locate** by grep, or `spec_index.py trace <AC>`.
3. **Reproduce** with a failing test (AC id in the name if any); show it fails for the right reason. (Pure text typos: skip the test, say so.)
4. **Fix** the minimum; run the test and related suite. Two fixes fail, or the cause is still unclear → `prior-art stuck` with the failing output before a third try.
5. **Gate**: `quality_gate.py --base main` PASS; scanners only if input handling, auth or dependencies changed; `code-reviewer` only for money, auth, concurrency or data.
6. **Commit** `fix(scope): … (F01-AC3)` on a branch; push/PR only with the human's OK.

## Gate
Cause in one sentence, failing-then-passing output, gate result, files changed.
