# Security standards (baseline: OWASP Top 10 / ASVS level 1–2)

## STD-SEC-01 Secrets never in code, client bundles, logs or the AI's context
Secrets only in server-side env or a secret manager. `.env*` git-ignored, `.env.example` with fake values committed. Frontend build variables (e.g. `VITE_*`, `NEXT_PUBLIC_*`) are public by definition: never put secrets there. Validate required env at boot and fail fast. Pre-commit secret scan (gitleaks) and CI scan.

## STD-SEC-02 Authentication
Use a proven library/provider. Passwords hashed with Argon2id (or bcrypt with adequate cost). Sessions: HttpOnly, Secure, SameSite cookies; rotate on login. JWT: short expiry, verify `alg`, `iss`, `aud`, `exp`; never `alg: none`; refresh tokens rotated and revocable. MFA for admin.

## STD-SEC-03 Authorization
Deny by default; check per object and tenant (STD-API-07); centralise policy; test "user A cannot read user B's data" for every resource.

## STD-SEC-04 Injection
Parameterised queries / ORM only; no string-built SQL, shell or LDAP. Escape output by context. No `eval`.

## STD-SEC-05 XSS & browser
Framework auto-escaping; no raw HTML (`v-html`, `dangerouslySetInnerHTML`) with untrusted data unless sanitised (DOMPurify). Strict CSP, `X-Content-Type-Options: nosniff`, `frame-ancestors`, HSTS.

## STD-SEC-06 CSRF & CORS
Cookie-authenticated state-changing requests protected by SameSite + CSRF token or origin check. CORS allow-list exact origins; never `*` with credentials.

## STD-SEC-07 SSRF & file uploads
Outbound URLs from users go through an allow-list; block internal IP ranges and metadata endpoints. Uploads: size/type limits, content sniffing, random names, stored outside web root, scanned if risky.

## STD-SEC-08 Logging without leaking
Structured logs with request id; never log passwords, tokens, full card numbers, raw audio or PII beyond need. Security events (login fail, permission denied, admin actions) logged and alerted.

## STD-SEC-09 Dependencies & supply chain
Lockfiles committed; `npm audit` / `pip-audit` / `osv-scanner` in CI; pin GitHub Actions by SHA; review new dependencies (maintenance, downloads, license).

## STD-SEC-10 Security testing in CI
SAST (semgrep), secret scan (gitleaks), dependency audit; DAST (OWASP ZAP baseline) on preview environments for web apps.
