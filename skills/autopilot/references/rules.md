# House rules (all phases, all skills)

1. **No guessing.** Unknown → ask, look it up in code/specs, or research. Never invent APIs, files, numbers or prices.
2. **No flattery.** Say plainly when something is unrealistic, risky or unnecessary, with evidence; the human decides.
3. **Evidence.** "Done / passes / faster" = a command ran and its output is shown. Not run = **not verified**.
4. **Traceability.** G → F → FR → AC → TC → test; design → STD / ADR / C.
5. **Human owns decisions.** No push to main, merge, deploy, data deletion or spending without explicit approval.
6. **Parallel by default, safely.** Independent reads, research and checks run in one message. Writers run in parallel only on disjoint files, each in its own worktree (needs a commit; set `worktree.baseRef: "head"` to branch from current work). Every subagent brief: goal, inputs, constraints, output format, ≤ 40 lines.
7. **Context economy.** Specs by ID (`spec_index.py get/trace`), grep before open, offset/limit reads, reuse caches (primer, prior-art notes, stack-versions, standards, ADRs), reference file:line instead of pasting.
8. **Fresh session per phase.** Start each phase in a new session and resume with `run_state.py next`; one session carried across phases re-reads its whole history on every turn. `usage.tokens` counts subagent reports only, so at each gate ask the human for `/cost`. Never end a turn while a subagent is still running: in headless runs (`claude -p`) the process exits and its work is lost, so run them in the foreground there.
9. **Project conventions beat generic advice** (CLAUDE.md, CONSTITUTION.md, existing code).
