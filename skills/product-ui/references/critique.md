# UI critique checklist

- One clear primary action per screen; visual hierarchy readable when squinting.
- Alignment on a grid; consistent spacing from the scale only; generous whitespace.
- Max 1 accent colour on screen; no gradients unless the system defines one.
- Text: ≤ 75 characters per line, consistent sizes from the scale, no ALL CAPS paragraphs.
- Consistent radius/shadows; no random borders.
- Icons same set, same stroke, aligned with text.
- Empty and error states designed, not default text.
- Touch targets ≥ 44 px; focus states visible.
- Real, specific copy in the user's language.


## Design system contents
Write `docs/design/DESIGN.md` + a tokens file (`tokens.css` / Tailwind theme):
- **Colour**: 1 brand colour + neutrals (9–11 step scale) + semantic (success, warning, danger, info). Check contrast ≥ 4.5:1 for text.
- **Type**: 1 font family (2 max), a fixed scale (e.g. 12/14/16/20/24/30/36), 2–3 weights, line heights.
- **Space**: 4-pt grid (4, 8, 12, 16, 24, 32, 48, 64). Nothing else.
- **Radius, shadow, border**: 2–3 values each, used consistently.
- **Motion**: 150–250 ms, ease-out, respect reduced motion.
- **Components**: a mature accessible library (shadcn/ui or shadcn-vue on Radix/Reka) themed with the tokens. Don't hand-roll buttons, dialogs, selects.
- **Icons**: one icon set (e.g. Lucide). No emoji as icons.
- **Voice**: tone of UI copy; real copy only, never lorem.
Show the user a single "style tile" page (buttons, inputs, card, list, typography) and get approval before building screens.

