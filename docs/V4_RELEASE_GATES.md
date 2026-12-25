# V4 release gates
Evidence at commit 69ef6444518f521a4edefe659e5791a01975ce99:
- Workflow 51614182350: 65 Python tests passed, dependency audit clean, 100000-event RNG benchmark passed.
- Desktop Chromium, Pixel 7 Chromium emulation and iPhone 13 WebKit emulation passed existing smoke tests.
- New V4 controls require dedicated browser scenarios.
- Coverage: branch-aware overall 90% gate added; core 95% target remains to be measured separately.
- Historical provider contract remains unverified; no authorized live fixture or authoritative schema has been established.
- Production security certification is not established by dependency scanning. Deployment review, threat model, independent assessment and remediation remain required.
- Advanced chart work remains outstanding.
- Do not merge under the full production release criteria until remaining gates are satisfied.

## Baseline failure and remediation cycle
Run [51614546017](https://github.com/heidi-dang/stake/actions/runs/51614546017), head 18c0542e33784c47fb8ec9af7214276790f10675:
65 tests passed in 3.892 seconds; overall combined branch-aware coverage was 69% (required 90%). The release is blocked. Core coverage is now enforced independently at 95% over all core modules, without exclusions.

Baseline defect: sparse 100-event checkpoints were accepted by Oracle despite unverified extrema. Remediation: retain each bounded event, independently recompute settlement counts, balance, peak and maximum drawdown, and verify safety at every stored event. Historical sparse V4 records now fail closed; keep backups and regenerate synthetic records rather than fabricate missing events. Retrieval revalidates records even if their stored content digest matches.

New regression results, browser matrix, provider contract, deployment and all remaining gates must be verified before merge. No production score or independent certification is claimed.

Run [51698840288](https://github.com/heidi-dang/stake/actions/runs/51698840288), head 5d11290b7c2178e7092c0217cbf28b21bac08ac0: 73 tests passed in 5.983 seconds. Coverage overall 71%, core 70%; both gates failed. Guardian and research_verify each reached 100% on this run. Dependency audit and existing 100000-event RNG benchmark passed. Browser run not yet verified at the time of this update.

Storage remediation: a dedicated transactional schema version marker, validated pagination, bounded 1 MB record and 64 MiB aggregate verified payload limits, and duplicate-safe concurrent writes. These logical limits do not cap total SQLite file size; deployment requires filesystem quotas.

Run 51699051268 (2b248722dbcaafe4fcab3981774ec9ba6913d795): 77 tests passed, 72% overall / 71% core. Run 51699213627 (fdfef9868f7997d5b20a130f74f989cf0898a52c): 80 tests passed, 73% overall / 73% core. Both gates failed on both runs. No merge.

Latest cycle adds strict historical parser tests and expanded browser matrix/screenshot artifact configuration. These changes require new CI verification. See V4_TEST_REPORT.md and V4_PERFORMANCE_REPORT.md.

Run 51699572689 (84988b19cb8c7c9f6d482dee6c4b26c44a0dc24d): 83 Python tests passed, 74% overall / 73% core. Both fail. Dormant live-interface code retirement is an explicit safety change, not a coverage exclusion; coverage source now also includes gork_state. Re-evaluate on next CI run.

Run 51699719117: 86 Python tests passed, 84% overall / 90% core; both fail. Five browser profiles passed, iPhone WebKit failed researchv3 horizontal overflow. Remediation pending CI. Chart data/interaction tests, strict application JSON parser and security API regressions added; final evidence still required.

Run 51700194704 on d5b42b2ead6cbf1fb8f5097a55b5d46cd8b5e9d7: 97 tests, 92% overall/95% core, six browser profiles and security-performance passed. These results are not approval for a later head. Current outstanding gates include durable job restart recovery, deployment/rollback operational exercise, accepted historical-provider limitation, full independent-style security and residual risk review.
