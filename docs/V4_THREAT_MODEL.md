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
