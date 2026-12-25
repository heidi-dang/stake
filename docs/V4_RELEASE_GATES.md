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
