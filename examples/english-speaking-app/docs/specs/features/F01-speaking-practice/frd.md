---
status: approved
owner: BA
feature: F01
updated: 2026-12-17
---
# FRD: F01 Speaking practice with pronunciation feedback

## Summary
The user picks a topic, reads or answers a short prompt aloud, and within seconds sees an overall pronunciation score and the words to fix.

## User flow
1. Choose a topic (Meetings, Interview, Small talk).
2. See a prompt sentence and tap Record.
3. Speak; recording stops on tap or at 60 s.
4. See score 0–100 and highlighted words; tap a word to hear the reference.
5. Retry or go to the next prompt.

## Functional requirements
- **F01-FR1** The system shall record the user's voice for one prompt, up to 60 seconds. (goal: G1)
- **F01-FR2** The system shall return an overall pronunciation score from 0 to 100 and word-level results. (goal: G2)
- **F01-FR3** The system shall let free users complete at most 3 sessions per calendar day (Asia/Ho_Chi_Minh). (goal: G3)
- **F01-FR4** The system shall store each scored attempt so the user can see their score history. (goal: G2)

## Acceptance criteria
- **F01-AC1** (FR: F01-FR1) Given microphone access is granted, When the user taps Record and speaks, Then recording stops automatically at 60 s and the clip is submitted.
- **F01-AC2** (FR: F01-FR1) Given the user denies microphone access, When they tap Record, Then a screen explains how to enable it and offers Retry; no recording starts.
- **F01-AC3** (FR: F01-FR2) Given a clip of up to 30 s is submitted, When scoring succeeds, Then score and word highlights appear within 4 s at p95.
- **F01-AC4** (FR: F01-FR2) Given the clip contains under 1 s of speech, When it is submitted, Then the user sees "We couldn't hear you" and the attempt does not count toward the daily limit.
- **F01-AC5** (FR: F01-FR2) Given the speech provider fails or times out after 8 s, When scoring is requested, Then the user sees a retry option, and the attempt does not count toward the daily limit.
- **F01-AC6** (FR: F01-FR3) Given a free user has completed 3 sessions today, When they start a 4th, Then an upgrade screen appears and no clip is sent for scoring.
- **F01-AC7** (FR: F01-FR3) Given a free user sends two attempts at the same moment from two devices while at 2 of 3 sessions, When both are processed, Then exactly one succeeds and the total today is 3.
- **F01-AC8** (FR: F01-FR4) Given a scored attempt, When the user opens History, Then the attempt shows date, prompt and score, newest first.

## Edge cases
| Case | Expected behaviour | AC |
|------|--------------------|----|
| Mic denied | Explain + retry, no recording | F01-AC2 |
| Silence / too short | Not counted, friendly message | F01-AC4 |
| Provider down / slow | Retry option, not counted | F01-AC5 |
| Limit reached | Upgrade screen, no API call | F01-AC6 |
| Concurrent attempts at limit | Exactly one succeeds | F01-AC7 |
| Day boundary | Limit resets at 00:00 Asia/Ho_Chi_Minh | F01-AC6 |

## Business rules
- A session = one scored attempt. Failed or empty attempts never count.

## Out of scope
- Free-form conversation with AI, accent selection, offline scoring.

## Open questions
- none
