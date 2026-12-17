---
status: approved
owner: QC
feature: F01
updated: 2026-12-17
---
# Test cases: F01 Speaking practice

| ID | AC | Preconditions | Steps | Expected | Type | Priority |
|----|----|---------------|-------|----------|------|----------|
| F01-TC1 | F01-AC1 | Mic granted | Record, keep speaking 65 s | Stops at 60 s, clip submitted once | auto | P0 |
| F01-TC2 | F01-AC1 | Mic granted | Record 5 s, tap stop | Clip of 5 s submitted | auto | P0 |
| F01-TC3 | F01-AC2 | Mic denied in browser | Tap Record | Help screen + Retry, no MediaRecorder started | auto | P0 |
| F01-TC4 | F01-AC3 | Provider stub 1 s latency | Submit 30 s clip, 50 runs | p95 end-to-end ≤ 4 s | auto | P0 |
| F01-TC5 | F01-AC4 | Mic granted | Submit 0.5 s clip | Message shown, usage unchanged | auto | P0 |
| F01-TC6 | F01-AC5 | Provider stub hangs | Submit clip | After 8 s retry shown, usage unchanged | auto | P0 |
| F01-TC7 | F01-AC6 | Free user at 3/3 | Start session | Upgrade screen, provider not called | auto | P0 |
| F01-TC8 | F01-AC6 | Free user at 3/3 at 23:59 VN | Wait to 00:00 VN, start | Allowed, usage 1/3 | auto | P1 |
| F01-TC9 | F01-AC7 | Free user at 2/3 | Fire 2 requests in parallel | One 200, one 429; usage 3 | auto | P0 |
| F01-TC10 | F01-AC8 | 3 scored attempts | Open History | 3 rows newest first with date, prompt, score | auto | P1 |

## QC findings sent back to FRD
- Resolved: "score appears quickly" → F01-AC3 now 4 s p95 for clips ≤ 30 s.
- Resolved: no rule for failed attempts counting → F01-AC4, F01-AC5.
- Resolved: race at the daily limit → F01-AC7.

## Open questions
- none
