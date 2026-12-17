# Security checks

Tools decide, reviewers explain. The plugin's guard hook already blocks `.env` reads, env dumps, pushes to main and commits with leaked secrets; the team settings template adds `permissions.deny` for `.env` (hooks don't fire for `@file` mentions).

## Scanners (run what's installed, in parallel; missing = not verified + install command)
```bash
gitleaks detect --redact --no-banner
semgrep scan --config p/owasp-top-ten --config p/secrets --error
npm audit --audit-level=high   # or pnpm audit
pip-audit || osv-scanner -r .
```
Optional on a preview URL: `docker run -t ghcr.io/zaproxy/zaproxy:stable zap-baseline.py -t <url>`.

## Report → `docs/reviews/<feature>-security.md`
```
Security: PASS | FAIL
Scanners: gitleaks ✅ 0 · semgrep ⚠ 2 (1 high) · npm audit ✅ · pip-audit — not installed
Reviewer: 1 blocking (IDOR on GET /api/attempts/:id) · 2 non-blocking
```
FAIL blocks ship.
