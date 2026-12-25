# V4 security review — provisional

Reference: OWASP ASVS 5.0.0 (https://asvs.owasp.org/downloads/). This is a scoped engineering review, not ASVS conformance or certification.

- Authentication/session (ASVS V7.2): server-side session allowlist, cryptographically random session identifiers, new login revokes old login, 900-second lifetime, secure HttpOnly SameSite Strict cookie. One-process design; complete expiry tests and deployment validation open.
- Authorization/CSRF: protected endpoints check session and CSRF on POST; cross-site mutation reject based on Fetch Metadata when present. Public health, application shell and fixed assets intentionally unauthenticated; no verified public data. Cross-origin matrix remains open.
- XSS/CSP: self-only script/style/connect, frame denial, nosniff. Dynamic rendering escapes several data fields; complete browser regression and DOM sink review open.
- Limits: 8 KiB request cap, login throttling, bounded queue and trace, record count/byte limit. No production reverse-proxy rate policy or filesystem quota proven.
- SQL/path: inspected verified storage uses parameterized queries, configured local DB path, bounded pagination. Backup destination is operator-supplied; operator-only execution and restrictive permissions required.
- SSRF/subprocess: hardcoded HTTPS historical destination, default SSL context, no redirects, credential isolated subprocess environment, time/size bounds. Provider compatibility and full response identity unverified; keep disabled. No live provider request made.
- Secrets/errors: credentials only from server environment; generic research failures; no verified secret scan or deployment secret management yet. Security event logging (ASVS V16.3) not complete.
- Dependencies: pip-audit succeeded in run 51699213627; this is not evidence of independent application security.
- Open release blockers: no complete threat-model validation, high-severity issues cannot yet be ruled out, no complete dependency/secret/static-analysis/deployment evidence, and branch coverage fails.
