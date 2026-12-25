# Private offline deployment — candidate instructions, not verified

Do not deploy as production until required gates pass. Single process only; worker/session state is process-local. Install supported Python in a dedicated virtual environment and install pinned requirements. Run regression and both coverage gates on the exact deployment commit. Run under a non-root account with restrictive file permissions. Bind to loopback, place behind authenticated private TLS reverse proxy, and enforce network egress deny and host CPU/memory/disk quotas. Never expose Flask's development server to the Internet.

Environment: GORK_USERNAME (local user), GORK_PASSWORD_HASH (Werkzeug password hash, not a plain password), GORK_SESSION_SECRET (high-entropy secret), GORK_RESEARCH_DB (absolute private SQLite path). Leave GORK_HISTORY_ENABLED unset or 0, GORK_HISTORY_API_TOKEN unset. Never provide gambling account credentials. Verify secure cookie configuration over TLS. Do not log secret environment variables.

Health: GET /health returns offline mode and real_money=false; it is not a database readiness check. Check authenticated history retrieval and local synthetic job completion separately. Monitor job failures, storage errors, disk use and login throttle. Keep service private.

Backup using ExperimentStore(configured_path).backup(new_private_path) while database is accessible; ensure restrictive directory permissions, verify SQLite integrity, and test restore on an isolated copy. See V4_ROLLBACK.md. Full deployment smoke and operational runbook validation are outstanding.

The checked-in .env.example deliberately contains no credential values. Fresh database and backup files are created with mode 0600 on POSIX; the parent directory still must be owner-only. The new operational recovery test exercises application stop/restart, database backup, isolated restore, session revocation, and verified historical job/experiment retrieval using Flask test clients. Actual host TLS/private-network deployment, service manager integration, and rollback to a prior executable release require an authorized deployment target.
