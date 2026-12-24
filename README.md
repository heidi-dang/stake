# Offline research edition

No real-money execution. Legacy routes, terminal, AI and external API disabled.
Run behind HTTPS on a private deployment. Set GORK_USERNAME and GORK_PASSWORD_HASH
(a Werkzeug scrypt hash generated locally), and GORK_SESSION_SECRET (random secret).
No external credentials accepted. Revoke old tokens and quarantine legacy databases.
Install requirements and run python -m unittest discover -s tests -v.
Historical verification is experimental until independent completed-record fixtures pass.
The fixed risk report is synthetic, not a live strategy benchmark.
Production acceptance remains blocked pending CI, security review, dependency lock,
session revocation design, deployment checks and independent fairness fixtures.
