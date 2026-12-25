# V4 engineering audit — incomplete release candidate

Decision: DO NOT MERGE. This document is an engineering review, not independent certification. Baseline: 18c0542e33784c47fb8ec9af7214276790f10675; latest measured implementation: fdfef9868f7997d5b20a130f74f989cf0898a52c, run 51699213627. Overall/core coverage 73%/73%; both fail. No numerical engineering score is assigned.

| Severity | Location | Finding and reproduction | Remediation/evidence |
|---|---|---|---|
| High | core/research_verify.py:5-36 (baseline), core/simulator.py:22-48 | Sparse checkpoints allow an incorrect peak or drawdown to pass; replace peak with an otherwise plausible larger value. | Full event trace and exact reconstruction; test_v4_trace_integrity.py; verifier 100% in run 51699213627. |
| High | core/experiment_store.py:28-36 (baseline) | Matching content digest alone did not prove valid data. Insert a malformed JSON record with matching digest. | Revalidate on read; regression tests passed. |
| High | core/research_jobs.py:17-51 (baseline) | Running jobs could not be cancelled; queue retained only process-local futures. | Cooperative cancellation, duplicate active submission coalescing, progress, deadline; cancellation race unit tests passed. Durable lifecycle still open. |
| High | stake_api/history.py:14-59 (baseline) | Duplicate JSON keys and returned identity not verified. Use nested duplicate keys in offline fixture. | Strict decoder implemented; provider identity unverified; leave gateway disabled. |
| High | .github/workflows/offline-ci.yml:39-50 | Overall gate failed at 69%; separate core gate absent. | Both thresholds enforced; latest measured 73%/73%. Open blocker. |
| Medium | core/experiment_store.py:10-55 (current) | Logical verified payload capacity was previously unbounded by bytes. | Transactional logical caps and schema marker; concurrent tests passed; filesystem quota still required. |
| Medium | static/js/offline.js (v4Panel, v4Action) | Manual job status, false cancellation status. | Automatic polling, terminal state controls and progress; browser validation pending. |
| High | static/js/offline.js (studioRenderer/studio simulation) | Separate browser engine remains; chart extrema/Oracle parity and unified execution not established. | Open. |
| High | the_gork_v2.py:24-98 | Single-process authentication/session state and in-memory worker state require single private process and deployment controls. | Deployment verification and security logging open. |

Reproduce Python tests: python -m unittest discover -s tests -v. Reproduce coverage with the workflow commands; do not exclude legacy substantive code to reach thresholds. See V4_TEST_REPORT.md, V4_SECURITY_REPORT.md and V4_RELEASE_GATES.md for evidence and limits.
