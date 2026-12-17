# TypeScript / JavaScript / Vue / React
Verify rule names and versions with `fresh-docs`; the project's existing config wins.

- **Tools**: Prettier (or Biome); ESLint flat config + `typescript-eslint` type-aware rules + `eslint-plugin-vue` / `react-hooks`, `--max-warnings 0`; `strict: true`, `noUncheckedIndexedAccess`; `vue-tsc --noEmit` for Vue; `knip` (dead code), `jscpd` (duplication), `dependency-cruiser` (feature boundaries).
- **Rules worth enabling**: `complexity: 10`, `max-depth: 4`, `max-lines-per-function: 50`, `no-console` (allow in scripts), `no-floating-promises`, `no-explicit-any`, `consistent-type-imports`.
- **Idioms**: discriminated unions for states instead of boolean soup; validate external data with zod/valibot and infer types; await every promise with explicit error handling; no default exports in shared modules; Vue logic in composables, React effects only for external systems.
