# V3 release review

Targeted source review: authenticated research endpoint, SQLite store, Guardian, Decimal settlement and browser smoke suite. Added a 10,000-record logical storage ceiling, explicit Decimal context for Guardian checks, and browser coverage for fixed research and export.

Remaining gates: latest Python and browser CI must pass; physical devices, actual deployment throughput, database backups and historical API live authentication remain unverified. Record count is not a disk quota. SHA-256 is not authenticated storage. The RNG study is not a betting strategy or live prediction. No production certification or merge until checks pass.
