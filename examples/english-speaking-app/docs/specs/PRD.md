---
status: approved
owner: product
updated: 2026-12-17
source: notion (simulated by upstream/notion-prd-export.md)
source_url: https://www.notion.so/example-SpeakDaily-PRD
---
# PRD: SpeakDaily (example)

> Example spec set for the plugin demo. Figures marked "assumption" are illustrative and must be verified for a real product.

## Problem
Vietnamese office workers can read English but freeze when speaking. Classes are expensive and fixed-time; existing apps focus on vocabulary, not speaking with feedback.

## Target users
- **Office worker, 24–35**: 10–15 free minutes a day (commute, lunch), needs English for meetings and interviews.

## Goals
- **G1** Users speak English every day, in short sessions.
- **G2** Users can see their pronunciation improve.
- **G3** The paid plan covers its own running cost with a healthy margin.

## Success metrics
| Goal | Metric | Target | How measured |
|------|--------|--------|--------------|
| G1 | Day-7 retention | ≥ 25% | analytics cohort |
| G1 | Median speaking minutes per active day | ≥ 8 min | session events |
| G2 | Users whose pronunciation score rises ≥ 10 points in 30 days | ≥ 40% | score history |
| G3 | Gross margin on paid plan | ≥ 60% | billing − speech API cost |

## Features
| ID | Feature | Priority | Goals | Notes |
|----|---------|----------|-------|-------|
| F01 | Speaking practice with pronunciation feedback | P0 | G1, G2 | MVP core loop |
| F02 | Daily streak and reminder | P1 | G1 | deferred |
| F03 | Subscription and payment | P1 | G3 | deferred |

## Pricing
Paid plan proposed by the founder: VND 19,000/month. See challenge CH1; final price is VND 79,000/month with a free tier of 3 sessions per day.

## Challenges raised
- **CH1** Pricing VND 19,000/month is below running cost. Assumption: a heavy user speaks 10 min/day ≈ 5 h audio/month; at an assumed speech-scoring cost of about 1 USD per audio hour, cost ≈ 5 USD ≈ VND 125,000 per heavy user, before store fees (15–30%). Comparable apps in the market price speaking plans well above this. Resolution (accepted by product): VND 79,000/month, free tier capped at 3 sessions/day, cache reference audio, track cost per user (G3).
- **CH2** "Score pronunciation like a native teacher" is not measurable. Resolution: use a 0–100 score from the speech provider plus word-level highlights; no claims of teacher-level judgement.

## Out of scope (this release)
- Live tutors, grammar lessons, writing practice, desktop app.

## Constraints
- Mobile web first (PWA), Vietnamese UI, team of 2, launch in 8 weeks.

## Risks
- Speech API cost or latency; mitigated by caps and a provider abstraction.
- Microphone permission friction on iOS Safari.

## Source map
| ID | Upstream block |
|----|----------------|
| G1 | Goals: "Daily speaking habit" |
| G2 | Goals: "visible pronunciation progress" |
| G3 | Goals: "paid plan pays for itself" |
| F01 | MVP: "Speaking practice with pronunciation score" |
| F02, F03 | MVP: "Later: streaks, subscription" |
| CH1 | Pricing: "VND 19,000/month" (challenged; decision recorded here, to be written back upstream after approval) |

## Open questions
- none
