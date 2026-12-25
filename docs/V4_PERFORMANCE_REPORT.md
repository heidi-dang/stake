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
