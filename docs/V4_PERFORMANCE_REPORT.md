# Measured local fixed RNG validation performance

Linux x86_64, Python 3.12.16; each workload was measured in a separate process using perf_counter, process_time, and Linux ru_maxrss. Peak RSS includes interpreter memory. Same seed (42) repeated; full result equality checked. Single measurements, not a performance guarantee. This is fixed RNG validation, NOT the full balance-ledger workload or a live system.

| Events | Seconds | CPU seconds | CPU/wall | Events/sec | Peak RSS KiB | Repeat equal |
|---:|---:|---:|---:|---:|---:|---|
| 10,000 | 0.003602 | 0.003583 | 99.45% | 2,776,054 | 9984 | yes |
| 100,000 | 0.028566 | 0.028564 | 99.99% | 3,500,663 | 9984 | yes |
| 1,000,000 | 0.232786 | 0.232776 | 100.00% | 4,295,795 | 9984 | yes |

Fingerprints:
- 10,000: 5929cd3f2dc1b6541080fe64dae707d7998867da06156c3c75f509a77010721c
- 100,000: 0a7518e6b4a3ed2e4110089ca444a9c6918f9a91789665977da6f1599b4ae99b
- 1,000,000: e21a0e28e849b261a12ac276a7353cf3271785eab2ff0b9a3efd0a05bfe97742

Separate database trial: 20 distinct default bounded synthetic records saved and re-read with exact equality, insertion plus verification median 0.913 ms, maximum 3.017 ms, temporary local SQLite database. Not a load or worst-case test.

CI now requests all three fixed RNG sizes using core.research_benchmark. User-facing balance traces remain capped at 10,000 events. API latency, measured cancellation responsiveness and complete production resource limits remain release blockers. Do not extrapolate beyond these workloads or use them to infer financial performance.

## Process-level loopback exercise
CI [51702289794](https://github.com/heidi-dang/stake/actions/runs/51702289794), PR head c47b0e720752915aac01d1f2df278add6f1e29cf, actual PR merge checkout 5238c517680927fb035338658eb692c290deaadc. Runtime dependency scan passed. The operational-smoke job launched candidate and previous known-good executable (9a6ef11963c01c22a9b8d7e6d94e54be7f4a68a9) as separate Waitress processes, isolated temporary copies, authenticated HTTP on 127.0.0.1. Backup integrity check and exact record retrieval through previous executable succeeded. Five accepted cancellation requests all reached cancelled terminal state without result. This is a CI loopback exercise, not actual private TLS reverse-proxy or production host certification.

| Request | Count | Median ms | Max ms |
|---|---:|---:|---:|
| Login | 2 | 64.504 | 65.864 |
| Submit | 6 | 2.996 | 3.706 |
| Status | 12 | 0.829 | 1.282 |
| Journal | 10 | 1.184 | 1.231 |
| Cancel | 5 | 0.810 | 0.899 |
| History | 1 | 1.974 | 1.974 |
| Previous-version history | 1 | 2.352 | 2.352 |

Measured accepted cancellation request-to-terminal range 12.561–12.758 ms. CI gates: max measured API sample <= 5 seconds, at least one real accepted cancellation, every accepted cancellation reaches cancelled state within 5 seconds. Short loopback sample only; no unmeasured load extrapolation. Production performance targets still require approval and host measurement.

Run [51702697378](https://github.com/heidi-dang/stake/actions/runs/51702697378) on PR head fa83df1eaea84cac833e52f679b87febbf22e87d: all 11 jobs completed successfully. 107 tests; 93% overall and 95% core branch-aware coverage. Six browser profiles passed including real UI cancellation (test-only checkpoint gate) and server-side session expiry (injected test clock). Bandit scanned 73 files, 49 findings, zero HIGH and no unreviewed current-tree secret candidates. Runtime dependency audit, process-level rollback, and API/cancellation thresholds passed. Security evidence artifact 17815113650, operational probe artifact 17814793641, coverage artifact 17814814563. Not physical-device or production-host testing.

Repeat process probe 51702697378: submit median 2.372 ms/max 3.924 ms; status 1.137/2.569 ms; cancel 1.072/1.232 ms; history 2.444 ms (one sample); five accepted cancellation terminal times range 13.229–14.434 ms. Scope is isolated loopback CI.
