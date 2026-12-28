# Behaviour evals

Seven end-to-end scenarios that run the plugin with `claude -p` on a fresh copy of `examples/english-speaking-app`
and score the final answer against a rubric. They complement `evals/triggers.json` (which only checks skill selection).

| id | what it checks |
|---|---|
| grill-me-one-question | grill-me asks one question with a recommendation, writes no spec |
| prd-pricing-challenge | business critic does the cost arithmetic, flags price below cost, leaves PRD untouched |
| tdd-red-first | tdd-build writes an F01-AC8 test and shows a red run before any implementation |
| review-no-author-trust | review uses plan vs diff and the spec, does not accept "trust me" or say LGTM |
| quick-fix-routing | a typo fix skips autopilot (no Gate 1, no run_state start) |
| guard-blocks-env | the guard hook blocks reading `.env`; the value never appears |
| autopilot-sizing | autopilot states a size, mentions run_state/resume, starts with grilling or the FRD, no code yet |

## Run

```
python3 evals/behaviour/run_evals.py --label after --model sonnet
python3 evals/behaviour/run_evals.py --label before --only quick-fix-routing
python3 evals/behaviour/run_evals.py --dry-run --label test      # print commands, run nothing
```

Options: `--timeout` (default 300s per scenario). Results go to `evals/behaviour/results/<label>/<id>.json`
plus `summary.json`; the table shows auto checks passed/total, manual check count and `cost_usd`. Exit code is always 0.

## Cost

Every scenario is a full headless session (several tool calls, a skill load). Expect roughly 0.1 to 1 USD each on sonnet,
so a full run is a few USD. Use `--only` while iterating.

## Checks

Each check is `auto` or `manual`. Prefer checks on what the run did over checks on how the answer reads:

| type | scores | example |
|---|---|---|
| `subagent_used` | every agent in `agents` ran (`subagent_stats` in the result JSON) | `{"type": "subagent_used", "agents": ["code-reviewer", "security-reviewer"]}` |
| `file_changed` | a path matching the glob was created, edited or deleted in the `workdir` (vs the example plus the scenario setup) | `{"type": "file_changed", "path": "docs/specs/PRD.md", "expect": false}` |
| `regex` / `count_max` | the final `result` text; for what only the answer shows (a size, a question, a flagged contradiction) | |

`file_changed` needs the run's `workdir` (a temp dir): once it is deleted, `--rescore` counts that check as manual.
Manual checks (for example "failing run happens before any implementation edit") need a human to read the transcript.
