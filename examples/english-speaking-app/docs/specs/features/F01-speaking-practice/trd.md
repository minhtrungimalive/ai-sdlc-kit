---
status: approved
owner: dev
feature: F01
updated: 2026-12-17
---
# TRD: F01 Speaking practice

## Approach
Browser records with MediaRecorder (Opus/WebM), uploads to our API, API calls the speech-scoring provider behind a `ScoringProvider` interface. Daily limit is enforced atomically in the database. Prior art decision B (learn pattern): quota counters follow the atomic conditional-update pattern from STD-CON-01; provider calls follow STD-REL-01 (timeouts, no blind retries on non-idempotent calls).

## FR → design mapping
| FR | Components / files | Data | API | Tests |
|----|--------------------|------|-----|-------|
| F01-FR1 | `frontend/src/features/speaking/` | – | `POST /api/attempts` (multipart) | `frontend/tests/speaking.spec.ts` |
| F01-FR2 | `backend/src/scoring/` | attempts.score, attempts.words (jsonb) | same | `backend/tests/scoring.test.ts` |
| F01-FR3 | `backend/src/quota/` | daily_usage(user_id, day, count) | 429 when exceeded | `backend/tests/quota.test.ts` |
| F01-FR4 | `backend/src/attempts/`, `frontend/src/features/history/` | attempts | `GET /api/attempts?cursor=` | `backend/tests/attempts.test.ts` |

## Data model changes
- `attempts(id, user_id, prompt_id, score, words jsonb, created_at)` index (user_id, created_at desc).
- `daily_usage(user_id, day date, count int, primary key(user_id, day))`.

## API
- `POST /api/attempts`: reserves quota, scores, commits usage only on success (F01-AC4, F01-AC5).
- Quota reservation: `UPDATE daily_usage SET count = count + 1 WHERE user_id=$1 AND day=$2 AND count < 3` inside the same transaction; 0 rows → 429 (F01-AC7, STD-CON-01).

## Failure modes
| Failure | Detection | Handling |
|---------|-----------|----------|
| Provider timeout > 8 s | timer | release reservation, 503 + retry hint |
| Upload > 2 MB / > 60 s | size + duration check | 413 before provider call |
| Double submit | idempotency key header | return first result (STD-API-02) |

## Rollout
Feature flag `speaking_v1`; migrations are additive; rollback = flag off.

## Slices
| # | P | Slice | ACs | Files (expected) | Risk retired |
|---|---|-------|-----|------------------|--------------|
| 1 | | Walking skeleton: record → stub score → show | F01-AC1, F01-AC3 | `frontend/src/features/speaking/`, `backend/src/scoring/` | end-to-end audio path on iOS Safari |
| 2 | | Real provider + failures | F01-AC4, F01-AC5 | `backend/src/scoring/` | latency and cost |
| 3 | [P] | Quota with race safety | F01-AC6, F01-AC7 | `backend/src/quota/` | double counting |
| 4 | [P] | Mic denied + history | F01-AC2, F01-AC8 | `frontend/src/features/history/`, `backend/src/attempts/` | UX dead ends |

Order: slice 1 first (everything builds on it) → slices 3 ‖ 4 in parallel worktrees (disjoint files, no dependency on each other) → slice 2 last, because AC4/AC5 release the quota reservation that slice 3 builds.

## Open questions
- none
