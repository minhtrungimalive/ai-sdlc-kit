# Frontend rules

Read when writing UI code. Framework idioms: `vue.md` or `react.md` in this folder.
## Before writing code
1. `fresh-docs` → `docs/stack-versions.md` exists and matches the lockfile.
2. Look at 2–3 existing components and follow their conventions (naming, folder, styling, tests). Existing project conventions beat generic advice.
3. The UI follows the design system from `product-ui` (tokens + component library). No ad-hoc colours, sizes or spacing.

## Framework idioms
Read only the file for your framework in this folder:
- `vue.md`: Vue 3 + TypeScript
- `react.md`: React + TypeScript
For others, derive the same kind of rules from official docs via `fresh-docs` and save them to `docs/stack-versions.md`.

## Always
- **Feature folders**: `src/features/<feature>/` with components, composables/hooks, api client, tests. Shared UI in `src/components/ui/`.
- **Typed API client** generated from the OpenAPI/contract (STD-API-09); no hand-written `any`.
- **Server state** via a query library (TanStack Query / Vue Query) with loading, error, empty states; client state in a store only when shared.
- **Forms**: schema validation (zod/valibot) shared with the API types; show field errors; disable double submit.
- **Every screen has 4 states**: loading (skeleton), empty, error (with retry), success.
- **Accessibility**: semantic elements, labels, focus visible, keyboard path, contrast ≥ 4.5:1, `prefers-reduced-motion`.
- **Performance budget** (from TRD NFR; default): LCP < 2.5 s, INP < 200 ms, CLS < 0.1 on mid-range mobile; route-level code splitting; images sized and lazy.
- **i18n-ready** strings if the PRD has more than one language.

## Security (STD-SEC-01, 05, 06)
- No secrets in the bundle. Anything in `VITE_*` / `NEXT_PUBLIC_*` / `import.meta.env` is public.
- No `v-html` / `dangerouslySetInnerHTML` with untrusted data; sanitise with DOMPurify when unavoidable.
- Tokens: prefer HttpOnly cookies set by the server; never store long-lived tokens in localStorage.
- Validate and encode URLs before using them in `href`/`src` (block `javascript:`).
- CSP compatible: no inline scripts or `eval`.

## Tests
- Component/unit tests (Vitest + Testing Library) named with AC ids.
- E2E for P0 flows (Playwright), including the error and empty states; screenshots attached to the review packet.
