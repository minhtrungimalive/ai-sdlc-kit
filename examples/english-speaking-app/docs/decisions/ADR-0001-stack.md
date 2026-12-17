# ADR-0001 Stack: Vue 3 + Fastify + PostgreSQL

Status: accepted · 2026-12-17

## Context
Team of 2 with Vue experience, 8-week MVP, need transactional quota and a small mobile bundle.

## Decision
Vue 3 (Composition API, script setup, TypeScript) with shadcn-vue on Tailwind tokens; Fastify + zod; PostgreSQL.

## Consequences
Owned UI components (no vendor theme lock-in); must keep the design tokens file as the single source for colour, type and spacing.
