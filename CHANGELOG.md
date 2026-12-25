# Changelog

## GORK V4 — unreleased (Project 90+)

- Retain complete bounded synthetic event traces and independently verify accounting and extrema.
- Revalidate experiment history on retrieval and verify recorded boundary/termination behavior.
- Add logical verified storage limits, schema version marker, pagination and concurrent persistence tests.
- Add cooperative cancellation, progress, execution deadline, active duplicate coalescing and automatic polling.
- Reject ambiguous historical JSON in offline tests; provider remains unverified and disabled by default.
- Enforce separate 90% overall and 95% core branch-aware coverage gates; add browser matrix and screenshot artifacts.
- Document actual CI evidence, performance observations and unresolved deployment/security limitations.

Not released. Do not merge until all mandatory gates and residual-risk acceptance are satisfied.

- Retire dormant financial request schemas, legacy mutable state and outcome-derivation/seed-generation helpers; preserve explicit rejecting shims. Add gork_state to coverage scope.

- Add read-only verified chart rendering of selected persistent records with extrema-preserving sampling, accessible numerical inspection, zoom and export.

- Migrate Research Studio from separate browser execution to authoritative offline server jobs; remove obsolete local simulation controls and change Studio export to verified experiment/report.

- Add transactional job metadata and fail-closed interrupted-job recovery, including v1-to-v2 schema migration and atomic completion.

- Hard-disable unverified external transport at both gateway and client, add strict candidate completed-record fixture identity/schema checks and offline HTTP/network failure tests.
- Restrict database and backup permissions and add test-environment restart/restore and session-revocation regression.
- Surface recent durable jobs in the browser with explicit status inspection.

- Add fail-closed scanner and redacted evidence; private process-level rollback and measured API/cancellation probe.
- Add test-only browser clock/checkpoint control to exercise session expiry and cooperative cancellation.
- Repair pre-existing owned database permissions and reject unsafe database paths.

- Add digest-pinned history secret scanner and bounded supplementary scan of all reachable tracked blob/path pairs, with redacted evidence and fail-closed resource limits. Verified twelve-job CI checkpoint documented.
