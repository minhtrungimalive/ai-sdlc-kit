---
name: prd
description: Write or update the PRD (problem, users, goals, metrics, pricing, feature list) with an independent business challenge. Use when starting a product, adding to the roadmap, or asked to write a PRD (not to explain what a PRD is).
---

# prd

Why, for whom, and does the business make sense. Never how.

## Steps
1. **Interview** with `grill-me`; read the primer by section (`spec_index.py get`).
2. **Draft** `docs/specs/PRD.md` from `template.md`: goals `- **G1** <outcome>` each with a metric; features `| F01 | … | P0 | G1 |`; later ones `deferred`.
3. **Challenge** via `business-critic` (sonnet, no conversation context): unit economics, price and targets vs comparable products, scope vs team and time, measurability, legal/privacy/platform risks. Example: VND 19,000/month flagged when speech-API cost per heavy user exceeds the price.
4. **Raise, don't decide**: `- **CH1** <issue, numbers, sources> Resolution: …`; never change the user's numbers silently. Unresolved → Open questions.

## Gate 1
spec_lint clean for the PRD, every CH resolved, Open questions none, user approves → `status: approved`; rebuild the index.

## Files
`template.md`
