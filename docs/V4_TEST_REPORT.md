# V4 test report — measured results

| PR run | Head | Passed tests | Overall branch-aware | Core branch-aware |
|---|---|---:|---:|---:|
| 51614546017 | 18c0542e33784c47fb8ec9af7214276790f10675 | 65 | 69% | not measured |
| 51698840288 | 5d11290b7c2178e7092c0217cbf28b21bac08ac0 | 73 | 71% | 70% |
| 51699051268 | 2b248722dbcaafe4fcab3981774ec9ba6913d795 | 77 | 72% | 71% |
| 51699213627 | fdfef9868f7997d5b20a130f74f989cf0898a52c | 80 | 73% | 73% |

Evidence: GitHub Actions coverage logs, not estimates. Latest measured test runtime 3.815 seconds; the dependency audit and fixed 100,000-event benchmark job passed. Guardian and research verifier reached 100%; storage 95%; worker 94%. Overall and core gates failed.

Targeted local subset (retrieved source files, not a full checkout): 29 tests passed. Browser matrix expanded to desktop Chromium/Firefox/WebKit, Android Chromium emulation, iPhone WebKit emulation and touch-enabled tablet viewport; screenshots are configured as CI artifacts. These matrix results are not yet verified. No physical device testing.

Missing evidence: complete browser matrix, advanced chart interactions, session expiry journey, restart recovery, full deployment, independent security assessment, branch thresholds, and comprehensive failure testing. Tests do not establish absence of all defects.

Run 51699572689, head 84988b19cb8c7c9f6d482dee6c4b26c44a0dc24d: 83 tests passed in 4.182s; overall 74%, core 73%, gates failed. Security-performance job passed. Tablet browser job succeeded, artifacts observed for tablet (17813633314) and Android (17814760665); the remaining browser jobs were not all complete when inspected.

Run [51699719117](https://github.com/heidi-dang/stake/actions/runs/51699719117), head 106f89c0f72b46c3e20d2637e5c4b02c556313bb: 86 tests passed in 4.251s; 84% overall / 90% core; both gates failed. Five browser profiles passed; iPhone WebKit emulation failed due to horizontal overflow on researchv3. Partial iPhone screenshot artifact 17814264565. Subsequent CSS remediation targets long content hashes and JSON; browser check now captures offending elements and failure screenshot. Verified chart Node integrity tests passed locally. New security/API tests require CI because Flask is absent in the local retrieved-subset environment.

Run 51700194704, head d5b42b2ead6cbf1fb8f5097a55b5d46cd8b5e9d7: 97 tests passed in 5.868s; 92% overall and 95% core, both CI gates passed. All six browser jobs passed. Screenshot artifact IDs: Android 17815245194, tablet 17815186341, iPhone 17814738315, desktop Chromium 17814274863, desktop Firefox 17814158302, desktop WebKit 17813719713. Scope: browser/device emulation, not physical devices. Later commits require their own CI evidence.

Run 51700517244, head 2ed173561e837834e54194bd635531dee9d9d50b: 98 tests, 92%/95%, all six browser profiles passed. Run 51700728917, head 6215680ab0a4fdabcf1d16b2371c30435cd5fafc: 102 tests, 92%/95%, all six browser profiles passed; job journal and atomic recovery exercised.

Run [51700994193](https://github.com/heidi-dang/stake/actions/runs/51700994193), head `7329bd48de69ea6f1d55412db532321bee430223`: 106 Python tests passed (4.259 s test job; 5.526 s coverage job); 93% overall and 95% core combined branch-aware coverage. All six Playwright profiles and security-performance succeeded. pip-audit reported no known vulnerabilities. Screenshot artifact IDs: Android 17815252556, desktop WebKit 17815191669, desktop Firefox 17814812755, desktop Chromium 17814757672, iPhone 17814592593, tablet 17814363645. These are browser emulations, not physical-device tests.

Later head must be independently rechecked. Full deployment, physical devices, comprehensive browser cancellation/session-expiry timing, and independent security assessment remain unverified.

Run 51702289794: 106 tests, 93%/95% coverage, operational-smoke and dependency/performance passed. New security scanner failed to produce Bandit JSON and browser revocation scenario failed because it attempted to click a disabled status button after discarding the job. Remediation: explicit temporary scan report, navigate to Simulation and initiate authenticated request after revocation. No security clearance or browser pass claimed for this run.

Run [51702697378](https://github.com/heidi-dang/stake/actions/runs/51702697378) on PR head fa83df1eaea84cac833e52f679b87febbf22e87d: all 11 jobs completed successfully. 107 tests; 93% overall and 95% core branch-aware coverage. Six browser profiles passed including real UI cancellation (test-only checkpoint gate) and server-side session expiry (injected test clock). Bandit scanned 73 files, 49 findings, zero HIGH and no unreviewed current-tree secret candidates. Runtime dependency audit, process-level rollback, and API/cancellation thresholds passed. Security evidence artifact 17815113650, operational probe artifact 17814793641, coverage artifact 17814814563. Not physical-device or production-host testing.

## Verified release-hardening checkpoint
Run [51703348369](https://github.com/heidi-dang/stake/actions/runs/51703348369) on PR head cc4f10e36bec92cb3a709c92d32e454658734d99: all twelve jobs succeeded. 107 Python tests; overall 93% and core 95% combined branch-aware coverage. Six browser emulations passed, including cooperative cancellation and simulated server-clock expiry. Static and dependency checks passed. Bandit: 75 Python files, 55 findings, zero HIGH; detect-secrets: seven individually source-fingerprint-reviewed fixtures, zero unreviewed. Gitleaks patch scan 80/82 reachable commits, zero findings; supplementary tree scan independently enumerated all 82 reachable commits and materialized 12,578 distinct tracked blob/path pairs (83,471,102 bytes), zero findings. This covers reachable tracked content subject to scanner rules, not GitHub server-side deleted refs or unknown secrets. Isolated process-level executable rollback and five accepted cancellations passed; terminal cancellation 13.189–13.406 ms. Artifacts: security-scan-evidence 17816545083; operational-probe-evidence 17816261955; browser-evidence-desktop-webkit 17816241129; browser-evidence-tablet 17816131276; browser-evidence-android 17815837082; history-security-evidence 17815512829; browser-evidence-iphone 17815388713; browser-evidence-desktop-chromium 17815179274; browser-evidence-desktop-firefox 17815069486; branch-coverage 17815053614; fixed-rng-benchmarks 17815038877.
