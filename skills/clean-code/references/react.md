# React + TypeScript rules
Verify against the installed version with `fresh-docs` (React and meta-frameworks change quickly).

## Use
- Function components and hooks only; strict TypeScript.
- Server state with TanStack Query (or the framework's data layer, e.g. Next.js server components / actions, if the project uses it, following its current docs).
- Forms: react-hook-form + zod resolver, or the framework's form actions.
- UI primitives: shadcn/ui (Radix) styled with design tokens.
- Derive state during render instead of syncing with `useEffect`; effects only for external systems.
- Stable keys; memoise only after measuring.

## Avoid in new code
- Class components, legacy context, string refs, `componentWillMount`-style lifecycles.
- `useEffect` for data fetching without cancellation / a query library.
- `dangerouslySetInnerHTML` with untrusted data (STD-SEC-05).
- Secrets in `NEXT_PUBLIC_*` / `VITE_*` (STD-SEC-01).

## Testing
Vitest/Jest + Testing Library; Playwright for E2E.
