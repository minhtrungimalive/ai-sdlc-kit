#!/usr/bin/env bash
# Autonomous phases 5–8 for one feature, after Gate 2 (FRD + TRD approved).
# Ends with a review packet and a DRAFT PR. Merge is always a human decision (Gate 3).
#
# Usage: scripts/auto-implement.sh F01 [base-branch]
# Requires: Claude Code CLI logged in, the ai-sdlc-kit plugin installed, git, gh (for the PR).
# Verify flags against `claude --help` for your CLI version.
set -euo pipefail

FEATURE="${1:?usage: auto-implement.sh F01 [base]}"
BASE="${2:-main}"
DIR=$(find docs/specs/features -maxdepth 1 -type d -name "${FEATURE}-*" 2>/dev/null | head -1)
[ -n "$DIR" ] || { echo "no spec folder for $FEATURE"; exit 1; }

for f in frd.md test-cases.md trd.md; do
  grep -qi '^status: *approved' "$DIR/$f" || { echo "$DIR/$f is not approved (Gate 2). Stop."; exit 1; }
done

FEATURE_LC=$(printf "%s" "$FEATURE" | tr "[:upper:]" "[:lower:]")
BRANCH="feat/${FEATURE_LC}-$(date +%Y%m%d-%H%M)"
git switch -c "$BRANCH" "$BASE"

LOG="docs/reviews/${FEATURE}-auto-$(date +%Y%m%d-%H%M).log"
mkdir -p docs/reviews

PROMPT="Run the autopilot skill in autonomous mode for ${FEATURE} (spec folder ${DIR}), after Gate 2 only:
tdd-build (plan slices, implementer agents, clean-code quality_gate per slice), perf-optimize for flows with NFRs,
review (code-reviewer, security-reviewer, scanners, review packet), then ship as a DRAFT PR against ${BASE}.
Use run_state.py: resume with 'next' if a run exists, record every phase and decision, stop if over the token budget.
Do not ask questions; if a decision is needed that the spec does not settle, stop, write it under 'Decisions for the human' in the review packet, and finish.
Never push to ${BASE}, never merge, never read .env files."

claude -p "$PROMPT" \
  --permission-mode acceptEdits \
  --allowedTools "Read,Edit,Write,Grep,Glob,Bash(git *),Bash(npm *),Bash(pnpm *),Bash(npx *),Bash(python3 *),Bash(pytest *),Bash(gh pr create *),Bash(k6 *),Bash(gitleaks *),Bash(semgrep *),Agent" \
  --output-format text | tee "$LOG"

echo
echo "Done. Review packet in docs/reviews/, draft PR on branch $BRANCH. Gate 3 is yours."
