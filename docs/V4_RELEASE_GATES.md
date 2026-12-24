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
