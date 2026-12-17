# Vue 3 + TypeScript rules
Verify against the installed version with `fresh-docs`; newer minor versions may add better APIs.

## Use
- Single-file components with `<script setup lang="ts">` and the Composition API.
- `defineProps<{...}>()` with type-only declaration and defaults via destructuring (Vue 3.5+) or `withDefaults`; `defineEmits<{...}>()` typed.
- `defineModel()` for v-model on components (3.4+); `useTemplateRef()` for template refs (3.5+).
- Composables (`useXxx`) for reusable logic, returning refs; no mixins.
- Pinia for shared client state (setup-store style); Vue Router 4 with lazy routes `() => import(...)`.
- `computed` for derived state; `watch` only for side effects, with explicit sources.
- `v-for` always with a stable `:key` (never the index for editable lists).
- Vite + `vue-tsc --noEmit` in CI; ESLint with `eslint-plugin-vue` recommended rules.
- UI primitives: shadcn-vue / Reka UI (headless, accessible) styled with design tokens.

## Avoid in new code
- Options API, mixins, filters, `Vue.extend`, event bus (`$on/$off`), Vuex for new stores.
- `v-html` with user content (XSS, STD-SEC-05); `v-if` and `v-for` on the same element.
- Mutating props; deep watchers on large objects; reactive() on huge non-reactive data (use `shallowRef`/`markRaw`).

## Testing
Vitest + @vue/test-utils or Testing Library for Vue; test behaviour through the DOM, not internal state.
