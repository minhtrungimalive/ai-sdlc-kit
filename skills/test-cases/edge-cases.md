# Edge-case catalog (skip what clearly doesn't apply)

- **Empty**: no data, first-time user, empty input, zero results
- **Boundaries**: 0, 1, max, max+1, negative, very long text, unicode/emoji, RTL
- **Invalid input**: wrong type/format, missing or extra fields, injection strings
- **Duplicates**: double click/submit, retry after timeout, same request on two devices
- **Concurrency**: two users edit one thing; two requests hit a limit/balance at once
- **Time**: time zones, day/month boundary, DST, clock skew, expired sessions/tokens
- **Network**: offline, slow, response lost after success, partial upload
- **Dependencies**: third-party API down, slow, rate-limited, returns garbage
- **Permissions**: logged out, wrong role, other user's object (IDOR), access revoked mid-session
- **Device**: mobile Safari quirks, mic/camera/notification prompts, small screens, keyboard only, screen reader
- **Money / quotas**: rounding, currency, refunds, limit reached, plan change mid-period
- **Data lifecycle**: deleted/archived items, retention expiry, export, account deletion
- **Scale**: 10× data, long lists, large files
- **Localization**: language switch, number/date/currency formats
