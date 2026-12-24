# Stake offline audit remediation

This branch is in maintenance mode. The legacy web application, real-money API,
terminal, AI dispatch, and all legacy routes are disabled. No external credentials
are required. Do not deploy the original main branch.

Install requirements in an isolated environment and run `sh start.sh`.
The local health endpoint reports maintenance mode. This is not a completed
production application. The old simulator and strategy modules are not exposed
by the server and must not be used until their accounting and risk tests pass.

Revoke previously supplied external tokens and quarantine the old SQLite database
and custom strategy files. Do not copy them into a new deployment.

Remaining work: validated offline ledger, bounded simulation, historical fairness
fixtures, authentication, replacement UI, dependency review and full CI.
