# Historical API contract — UNVERIFIED, disabled by default

Do not enable GORK_HISTORY_ENABLED. No authoritative provider schema or user-authorized completed-record fixture has been established, and no live verification is claimed. The current candidate client expects a completed nested bet/game object with literal active=false, a bounded alphanumeric currency, numeric amount/payout/payoutMultiplier (nonnegative, max 1e18 and at most 18 decimal places). This is an internal fixture contract only, not confirmed provider behavior.

The client enforces a UUID-shaped request ID, HTTPS and default certificate validation, no redirects, bounded body (64 KiB), JSON media type, bounded timeouts, cooldown, and subprocess credential separation. Strict JSON parser rejects duplicate keys, nonfinite tokens, malformed UTF-8 and malformed responses. Offline tests cover parser and exact decimal arithmetic. Returned record identity and complete provider response schema are still unverified; do not accept provider responses as verified records. No provider compatibility or successful live access is implied.

Release requires either authorized verification plus identity/schema validation, or explicit documented acceptance of disabled integration. No real-money execution or wagering functionality.
