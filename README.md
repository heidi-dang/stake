# GORK offline research edition

Seven-screen mobile and desktop workspace: overview, simulation (Legendary),
historical fairness, research history, audit centre, settings and local access.
Real-money execution, legacy routes, external gambling APIs and executable
strategies are disabled. All statistical research uses bounded synthetic virtual units.

## Local run
Install requirements in a virtual environment. Generate a Werkzeug scrypt password
hash locally and configure GORK_USERNAME, GORK_PASSWORD_HASH and a random
GORK_SESSION_SECRET. Use a private single-process HTTPS deployment (loopback-only
development server). The authenticated session is revoked at logout, new login,
expiry (15 minutes absolute) or process restart. Do not run multiple workers;
the in-memory session registry and research lock are process-local.
Verified experiments and job metadata are persisted in a private SQLite database configured by GORK_RESEARCH_DB. Legacy session-only history is temporary. Export is explicit. Historical provider transport is hard-disabled until the contract is verified; no gambling credentials are required.

## Validation
Run python -m unittest discover -s tests -v and node --check static/js/offline.js.
Browser tests use playwright==1.51.0, Chromium, Firefox and WebKit: install browsers with
python -m playwright install --with-deps chromium firefox webkit, then run
PYTHONPATH=. python tests/browser_smoke.py. Set GORK_BROWSER_PROFILE to select a CI matrix profile. CI runs these checks on pull requests, collects browser screenshots and enforces overall and core branch-aware coverage. See docs/V4_RELEASE_GATES.md.
Emulated mobile browsers are not physical-device testing.

## Release limits
Historical fairness comparison remains experimental until independent completed
platform-record fixtures establish parity. The fixed report is not a gambling
strategy or live benchmark. No production acceptance or security certification
is implied by passing these tests. Revoke old tokens and quarantine legacy data.
Before production deployment, review the dependency lock, deployment network
isolation, HTTPS/proxy configuration and independent fairness fixtures.
