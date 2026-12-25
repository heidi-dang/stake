# V4 release gates — HOLD

The baseline run 51614546017 at 18c0542e33784c47fb8ec9af7214276790f10675 failed at 69% overall branch-aware coverage (65 tests). See V4_TEST_REPORT.md for all observed remediation runs.

Run [51700994193](https://github.com/heidi-dang/stake/actions/runs/51700994193), head `7329bd48de69ea6f1d55412db532321bee430223`: 106 Python tests passed (4.259 s test job; 5.526 s coverage job); 93% overall and 95% core combined branch-aware coverage. All six Playwright profiles and security-performance succeeded. pip-audit reported no known vulnerabilities. Screenshot artifact IDs: Android 17815252556, desktop WebKit 17815191669, desktop Firefox 17814812755, desktop Chromium 17814757672, iPhone 17814592593, tablet 17814363645. These are browser emulations, not physical-device tests.

| Gate | Status |
|---|---|
| Automated regression, 90% overall and 95% core | PASS at measured head; recheck final head |
| Six-profile browser smoke and chart integrity | PASS at measured head; not exhaustive and not physical-device testing |
| Accounting/safety verified in tested bounded model | PASS in tests; not proof over every untested state |
| Persistent experiment retrieval and job lifecycle | PASS in tested scenarios; restart explicitly fails interrupted jobs rather than resuming |
| Database backup/restore | PASS in tested same-version application recovery; production exercise pending |
| Critical/high security findings | NOT CLEARED: independent-style complete source and deployment review incomplete |
| Performance | PARTIAL: fixed RNG 10k/100k/1m and bounded storage trial; API/cancellation latency and production criteria not established |
| Historical contract | Hard-disabled; provider compatibility unverified; owner acceptance required |
| Deployment and rollback | NOT CLEARED: no authorized production-equivalent environment/previous executable rollback exercise |
| Material residual-risk acceptance | NOT OBTAINED |

Do not merge or mark ready until the remaining gates are satisfied or explicitly resolved under the stated release policy. No silent waivers. Main untouched.

## Process-level loopback exercise
CI [51702289794](https://github.com/heidi-dang/stake/actions/runs/51702289794), PR head c47b0e720752915aac01d1f2df278add6f1e29cf, actual PR merge checkout 5238c517680927fb035338658eb692c290deaadc. Runtime dependency scan passed. The operational-smoke job launched candidate and previous known-good executable (9a6ef11963c01c22a9b8d7e6d94e54be7f4a68a9) as separate Waitress processes, isolated temporary copies, authenticated HTTP on 127.0.0.1. Backup integrity check and exact record retrieval through previous executable succeeded. Five accepted cancellation requests all reached cancelled terminal state without result. This is a CI loopback exercise, not actual private TLS reverse-proxy or production host certification.

Still HOLD: production controls, full scanner results/review, revised browser tests, risk acceptance. Coverage and operational smoke passed in run 51702289794; security and browser jobs did not. Recheck exact current head.

Run [51702697378](https://github.com/heidi-dang/stake/actions/runs/51702697378) on PR head fa83df1eaea84cac833e52f679b87febbf22e87d: all 11 jobs completed successfully. 107 tests; 93% overall and 95% core branch-aware coverage. Six browser profiles passed including real UI cancellation (test-only checkpoint gate) and server-side session expiry (injected test clock). Bandit scanned 73 files, 49 findings, zero HIGH and no unreviewed current-tree secret candidates. Runtime dependency audit, process-level rollback, and API/cancellation thresholds passed. Security evidence artifact 17815113650, operational probe artifact 17814793641, coverage artifact 17814814563. Not physical-device or production-host testing.

Current-tree scan and loopback executable rollback now pass. Full-reachable-history scan and production-grade private host TLS, operational controls and residual-risk acceptance remain mandatory HOLD. First history scan reported 72/79 commits; gate correctly rejected incomplete coverage.

## Verified release-hardening checkpoint
Run [51703348369](https://github.com/heidi-dang/stake/actions/runs/51703348369) on PR head cc4f10e36bec92cb3a709c92d32e454658734d99: all twelve jobs succeeded. 107 Python tests; overall 93% and core 95% combined branch-aware coverage. Six browser emulations passed, including cooperative cancellation and simulated server-clock expiry. Static and dependency checks passed. Bandit: 75 Python files, 55 findings, zero HIGH; detect-secrets: seven individually source-fingerprint-reviewed fixtures, zero unreviewed. Gitleaks patch scan 80/82 reachable commits, zero findings; supplementary tree scan independently enumerated all 82 reachable commits and materialized 12,578 distinct tracked blob/path pairs (83,471,102 bytes), zero findings. This covers reachable tracked content subject to scanner rules, not GitHub server-side deleted refs or unknown secrets. Isolated process-level executable rollback and five accepted cancellations passed; terminal cancellation 13.189–13.406 ms. Artifacts: security-scan-evidence 17816545083; operational-probe-evidence 17816261955; browser-evidence-desktop-webkit 17816241129; browser-evidence-tablet 17816131276; browser-evidence-android 17815837082; history-security-evidence 17815512829; browser-evidence-iphone 17815388713; browser-evidence-desktop-chromium 17815179274; browser-evidence-desktop-firefox 17815069486; branch-coverage 17815053614; fixed-rng-benchmarks 17815038877.

HOLD remains: no authorized production-equivalent host exercise / TLS and service-manager configuration; full format and accessibility audit incomplete; production load targets and material residual risks require owner acceptance. Historical upstream provider remains hard-disabled pending explicit owner acceptance. Automated scans do not constitute complete ASVS assessment or independent certification. No merge.
