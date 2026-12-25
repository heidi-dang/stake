# Rollback and restoration — candidate procedure

Before deployment record exact source commit, dependency versions and verified database backup. Stop service before replacing database or rolling back schema. Preserve current database and logs in a private directory; do not overwrite an existing backup. Restore a copy of a verified backup in an isolated private directory, run PRAGMA integrity_check, verify representative stored experiment payloads, then start the previous known-good version on loopback. Run authenticated health, history and offline research smoke tests. Validate schema compatibility before switching the active database; never fabricate missing historic event points.

Local unit backup/restore test passes for complete verified experiment records. Full service rollout/rollback, filesystem permissions, interrupted writes and failure recovery not yet independently validated. Jobs are lost on restart; do not promise resumed jobs.

New operational test restarts the app against a backed-up database and verifies durable job history, exact experiment retrieval, and session invalidation. This validates database-level restoration with the same candidate version; it does not certify rollback from a new deployed executable to an older executable or production host controls.
