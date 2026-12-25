# V4 security review — provisional

Reference: OWASP ASVS 5.0.0 (https://asvs.owasp.org/downloads/). This is a scoped engineering review, not ASVS conformance or certification.

- Authentication/session (ASVS V7.2): server-side session allowlist, cryptographically random session identifiers, new login revokes old login, 900-second lifetime, secure HttpOnly SameSite Strict cookie. One-process design; complete expiry tests and deployment validation open.
- Authorization/CSRF: protected endpoints check session and CSRF on POST; cross-site mutation reject based on Fetch Metadata when present. Public health, application shell and fixed assets intentionally unauthenticated; no verified public data. Cross-origin matrix remains open.
- XSS/CSP: self-only script/style/connect, frame denial, nosniff. Dynamic rendering escapes several data fields; complete browser regression and DOM sink review open.
- Limits: 8 KiB request cap, login throttling, bounded queue and trace, record count/byte limit. No production reverse-proxy rate policy or filesystem quota proven.
- SQL/path: inspected verified storage uses parameterized queries, configured local DB path, bounded pagination. Backup destination is operator-supplied; operator-only execution and restrictive permissions required.
- SSRF/subprocess: hardcoded HTTPS historical destination, default SSL context, no redirects, credential isolated subprocess environment, time/size bounds. Provider compatibility remains unverified; the candidate fixture enforces identity/schema and the transport is hard-disabled in production source. No live provider request made.
- Secrets/errors: credentials only from server environment; generic research failures; no verified secret scan or deployment secret management yet. Security event logging (ASVS V16.3) not complete.
- Dependencies: pip-audit succeeded in run 51699213627; this is not evidence of independent application security.
- Open release blockers: no complete threat-model validation, high-severity issues cannot yet be ruled out, no complete dependency/secret/static-analysis/deployment evidence, and deployment verification remain open. Both branch coverage gates now pass at run 51700994193.


Run [51700994193](https://github.com/heidi-dang/stake/actions/runs/51700994193), head `7329bd48de69ea6f1d55412db532321bee430223`: 106 Python tests passed (4.259 s test job; 5.526 s coverage job); 93% overall and 95% core combined branch-aware coverage. All six Playwright profiles and security-performance succeeded. pip-audit reported no known vulnerabilities. Screenshot artifact IDs: Android 17815252556, desktop WebKit 17815191669, desktop Firefox 17814812755, desktop Chromium 17814757672, iPhone 17814592593, tablet 17814363645. These are browser emulations, not physical-device tests.

Database and backups are owner-only; restored application and replacement sessions exercised in a test environment. No independent security certification or complete high/critical finding clearance claimed.

New CI scan gate uses Bandit for tracked Python and detect-secrets for current tree, with redacted finding metadata; high Bandit findings or unreviewed secret candidates block release. First scanner invocation failed before producing a report (run 51702289794); report handling corrected, not yet verified. Existing database permission gap identified (core/research_store.py constructor): existing broad mode files retained their permissions and symlinks were followed. Repair owned regular files to 0600 on POSIX; reject symlinks/nonregular files. Local regression passed. Host ownership and private parent directory remain required. Full commit-history secret scanning and independent assessment still open.

Run 51702461961: Bandit completed on 73 tracked Python files, 49 findings, zero HIGH severity. Seven detect-secrets current-tree alerts blocked CI; individual source review identified one public rollback commit SHA, one synthetic disclosed fixture commitment, and five dummy test-only credential lines in four test files. Each is matched by exact source-line SHA-256 fingerprint plus path and detector type (changed lines are not accepted automatically). No broad file or detector suppression. Medium findings require review; no complete clearance claimed.
