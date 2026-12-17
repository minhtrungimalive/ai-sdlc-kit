---
status: approved
owner: dev
updated: 2026-12-17
---
# TRD (system): SpeakDaily

## Architecture
PWA (Vue 3 + Vite + TypeScript) → REST API (Node.js + Fastify + TypeScript) → PostgreSQL. Speech scoring via an external provider behind an interface. Object storage for audio, deleted after 30 days.

## Stack
| Layer | Choice | Why | Prior art / ADR |
|-------|--------|-----|-----------------|
| Frontend | Vue 3, `<script setup lang="ts">`, Pinia, Vue Router | team skill, small bundle | ADR-0001 |
| UI kit | shadcn-vue (Reka UI) + Tailwind tokens | accessible primitives, owned code | ADR-0001 |
| Backend | Fastify + zod validation | schema-first, fast | ADR-0001 |
| DB | PostgreSQL 16 | transactions for quota | STD-CON-01 |

## Data
Attempts kept 1 year; raw audio 30 days; PII = email only.

## Non-functional requirements
| Area | Requirement | How verified |
|------|-------------|--------------|
| Latency | Scoring round trip p95 ≤ 4 s for ≤ 30 s clips | k6 test with provider stub, F01-TC4 |
| Load | 200 concurrent recordings without errors | k6, thresholds in `load/attempts.js` |
| Security | OWASP ASVS L1; secrets only in server env; no keys in client bundle | review scanners (gitleaks, semgrep, audit) |
| Privacy | Audio deleted after 30 days; consent at first recording | scheduled job test |
| Cost | Speech cost per paid user ≤ 40% of price | cost metric per user (G3) |
| Observability | Log provider latency, errors, quota rejections (no audio, no tokens in logs) | dashboard |

## Environments & delivery
Local docker compose; CI runs lint, typecheck, tests, spec_lint, quality gate, secret scan; preview deploy per PR; prod behind flag.

## Open questions
- none
