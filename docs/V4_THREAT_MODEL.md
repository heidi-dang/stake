# V4 threat model — review required

Assets: local authentication secrets, session and CSRF tokens, synthetic configurations and results, experiment database/backups, application availability, audit evidence. No real funds or wagering credentials are required.

Trust boundaries: browser to authenticated local Flask process; worker threads; SQLite filesystem; optional historical subprocess/network (disabled by default); CI runners and artifacts.

| Threat actor/scenario | Entry point | Control | Residual risk / required control |
|---|---|---|---|
| Unauthenticated caller accesses saved research | API endpoints | Session and CSRF validation | Private network, HTTPS, test all endpoints |
| Cross-site submission/script injection | Browser and JSON fields | SameSite Strict, CSRF, CSP, escaping | Full DOM and cross-origin review |
| Local attacker alters records | SQLite or backup | Digest, independent trace verification | Owner-only permissions, backups; hash is not authentication |
| Authenticated user exhausts resources | Jobs, history, fixed studies | Queue/event/byte limits, deadlines | Process and disk quotas, proxy rate-limit, restart recovery |
| Malformed external record or credential leak | Disabled historical gateway | HTTPS, subprocess isolation and strict JSON | No provider identity contract; leave disabled |
| Malicious dependency or CI mutation | Build pipeline | Read-only CI token, dependency scan | Pin and audit dependencies/actions; secret scan; signed release evidence |
| Operator misconfigures deployment | Environment/host | Private single-process design | Fail-closed configuration validation, TLS, no public port, operational testing |

Residual risks must be accepted explicitly before release; no acceptance has been obtained.

## Verified release-hardening checkpoint
Run [51703348369](https://github.com/heidi-dang/stake/actions/runs/51703348369) on PR head cc4f10e36bec92cb3a709c92d32e454658734d99: all twelve jobs succeeded. 107 Python tests; overall 93% and core 95% combined branch-aware coverage. Six browser emulations passed, including cooperative cancellation and simulated server-clock expiry. Static and dependency checks passed. Bandit: 75 Python files, 55 findings, zero HIGH; detect-secrets: seven individually source-fingerprint-reviewed fixtures, zero unreviewed. Gitleaks patch scan 80/82 reachable commits, zero findings; supplementary tree scan independently enumerated all 82 reachable commits and materialized 12,578 distinct tracked blob/path pairs (83,471,102 bytes), zero findings. This covers reachable tracked content subject to scanner rules, not GitHub server-side deleted refs or unknown secrets. Isolated process-level executable rollback and five accepted cancellations passed; terminal cancellation 13.189–13.406 ms. Artifacts: security-scan-evidence 17816545083; operational-probe-evidence 17816261955; browser-evidence-desktop-webkit 17816241129; browser-evidence-tablet 17816131276; browser-evidence-android 17815837082; history-security-evidence 17815512829; browser-evidence-iphone 17815388713; browser-evidence-desktop-chromium 17815179274; browser-evidence-desktop-firefox 17815069486; branch-coverage 17815053614; fixed-rng-benchmarks 17815038877.
