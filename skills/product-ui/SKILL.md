---
name: product-ui
description: In this kit's pipeline, design a product's UI before it is built - reference products, a design system with tokens, every screen state, screenshot critique (design only, not implementation). Use when designing screens or a design system, or when the UI looks generic or amateur ("looks like a student project").
---

# product-ui

Unconstrained, a model averages everything it has seen; good UI comes from references and constraints.

## Steps
1. **References** (wave W1, human taste ~10 min): 3–5 real products the user likes that fit the audience, with what they like; propose some if none. Save to `docs/design/references/`.
2. **Design system before screens**: `docs/design/DESIGN.md` + tokens, mature accessible library (shadcn/ui or shadcn-vue) themed with them, one icon set, real copy (details: `references/critique.md`). Show a one-page style tile; get approval.
3. **Screens from FRD flows**, mobile first, with loading, empty, error, success, long-text and many-items states.
4. **Screenshot loop** (≤ 3 rounds): capture all screens at 390×844 and 1440×900 in one run → compare with references → critique with the checklist → fix.
5. Final screenshots go to the review packet.

## Gate
Human approves the style tile and key screens.

## Files
`references/critique.md`
