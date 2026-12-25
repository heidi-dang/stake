# V4 architecture — current state

Private Flask dashboard -> authenticated CSRF-protected endpoints -> bounded ResearchConfig and ResearchJobs -> synthetic simulator and Guardian -> independent full event reconciliation -> ExperimentStore -> selected-record report.

- ResearchConfig limits starting/cap integers, events to 10,000 and seed to unsigned 64-bit. The legacy internal simulator also validates its allowed parameters; it accepts Decimal quantities, so configuration is not yet unified.
- Oracle reconstructs event counts, terminal value, peak and drawdown; experiment reporting separately checks every pre-event safety boundary and termination reason.
- Jobs use one in-process thread, up to 16 retained entries, cancellation before persistence, cooperative 15-second deadline, and automatic browser status polling. No persistent job metadata or restart recovery.
- SQLite verified_schema version 1; deterministic content hashes identify payloads. Verified experiment reads revalidate. Pagination and logical 64 MiB aggregate payload cap. Legacy RNG tables coexist.
- Fixed RNG validation is separate from bounded balance traces and cannot be treated as balance simulation parity.
- The browser Research Studio retains a separate legacy synthetic model; this is not the single authoritative engine required for release.
- Historical preview is disabled by default and provider contract unverified; no real-money endpoints are enabled.

Legacy retirement: default-branch code search found core.schemas used only by gork_state; no references to gork_state or core.utils imports were returned. The PR diff did not introduce consumers. These former financial request contracts, mutable live runtime state and prediction/seed helper implementations have been replaced with explicit fail-closed shims. Generic EMA arithmetic remains. This intentionally removes obsolete functionality rather than excluding it from coverage. Unseen external consumers of the old names will fail closed. Full repository reference audit remains outstanding.

Verified chart candidate: selected stored record retrieved only after authenticated reporting; client independently checks the complete integer trace, derives balance/peak/drawdown and uses bucket extrema of actual events. Canvas views offer responsive high-DPI rendering, pointer and keyboard inspection, zoom/reset and JSON export. Node integrity tests pass locally, new browser interactions await CI. Legacy Studio is not yet unified.

Studio migration: the separate client-side random walk, fair-reference option, local repetitions and sparse browser sampling have been removed. Research Studio now submits the bounded fixed-model job, retrieves persisted results, uses the same verified chart and exports the actual experiment/report. The UI only exposes event count; it is not a strategy testing or optimization surface. This intentionally changes the legacy Studio export format. Browser verification pending.

Shared contract migration: legacy internal simulator calls now parse the same immutable integer ResearchConfig (preserving the legacy 100-event default), reject alternate engine injection; fixed risk report uses execute. Schema v2 identifies bounded-unit-walk-v1; full-trace schema v1 remains readable. Execution itself verifies safety and stop reason before returning. Fractional legacy simulation configs are intentionally rejected; isolated Decimal settlement remains supported.

The candidate now migrates the database schema marker from 1 to 2 and adds a durable job journal, atomic result/job completion, authenticated bounded job history and explicit interrupted-by-restart states. It intentionally does not auto-resume interrupted experiments. A single application process owns the journal.
