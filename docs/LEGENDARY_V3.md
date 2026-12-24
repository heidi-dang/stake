# Legendary V3: research foundation

The aggregate benchmark computes theoretical sampling uncertainty up to one billion independent observations, not actual simulated events. The cumulative failure calculation assumes independent sessions with fixed hypothetical success probability. Historical accounting accepts only supplied confirmed reward totals; it does not retrieve or predict rewards. Cortex includes a deterministic risk interpretation.

No live execution, loss-chasing controller, parameter optimization, new UI, persistent storage or high-performance simulation is included. Existing Guardian limits remain unchanged.

Phase 2: distinct capital-loss, peak-drawdown and insufficient-balance reasons; eight-place quantity validation; local settlement precision; unique chart timestamps. Existing fixed synthetic model only.

Phase 3: CLI-only streaming fixed Bernoulli RNG validation. Run python -m core.hpc_research --events 10000 --seed 42. Exact rational theoretical moments, three convergence checkpoints and SHA-256 reproducibility fingerprint. The one-billion input ceiling is not a measured throughput claim; no web endpoint or strategy selection. Runtime is linear and may be substantial.

Phase 4: local SQLite persistence for fixed RNG experiments. Use python -m core.research_store --db research.sqlite record --events 10000 --seed 42, then list, get ID, or compare ID ID. JSON output can be redirected to a file. Identical payloads deduplicate; SHA-256 detects payload corruption, not malicious replacement of both hash and data. Keep the database outside public directories; no dashboard access or automatic scheduling. Database size is not capped.

Phases 5–7 initial integration: configure GORK_RESEARCH_DB to a private writable SQLite path. Settings contains fixed 10,000-event research, list, get, compare, benchmark and JSON export. Browser cannot request arbitrary event counts. Cortex remains deterministic. No standalone dashboard charts, throughput benchmark or production certification yet.

Dedicated V3 research page includes summary metrics and convergence table. Cortex adds descriptive drawdown and expected-loss comparisons. Local throughput measurement: python -m core.research_benchmark --events 100000. Benchmark is capped at one million and reports actual elapsed time on the executing machine. No measured production throughput is claimed.
