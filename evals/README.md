# Trigger evals

`triggers.json` lists, for every skill, prompts that should and should not activate it.

How to use (manual for now, not automated in CI):
1. Install the plugin, open Claude Code in `examples/english-speaking-app`.
2. For each prompt, start a fresh session and check which skill Claude loads first.
3. Record mismatches and tighten the skill's `description` (what it does + "Use when…" with the words users actually say).

Status: cases written; results not yet measured.
