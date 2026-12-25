# V4 architecture — current state

Private Flask dashboard -> authenticated CSRF-protected endpoints -> bounded ResearchConfig and ResearchJobs -> synthetic simulator and Guardian -> independent full event reconciliation -> ExperimentStore -> selected-record report.

- ResearchConfig limits starting/cap integers, events to 10,000 and seed to unsigned 64-bit. The legacy internal simulator also validates its allowed parameters; it accepts Decimal quantities, so configuration is not yet unified.
- Oracle reconstructs event counts, terminal value, peak and drawdown; experiment reporting separately checks every pre-event safety boundary and termination reason.
- Jobs use one in-process thread, up to 16 retained entries, cancellation before persistence, cooperative 15-second deadline, and automatic browser status polling. No persistent job metadata or restart recovery.
- SQLite verified_schema version 1; deterministic content hashes identify payloads. Verified experiment reads revalidate. Pagination and logical 64 MiB aggregate payload cap. Legacy RNG tables coexist.
- Fixed RNG validation is separate from bounded balance traces and cannot be treated as balance simulation parity.
- The browser Research Studio retains a separate legacy synthetic model; this is not the single authoritative engine required for release.
- Historical preview is disabled by default and provider contract unverified; no real-money endpoints are enabled.
