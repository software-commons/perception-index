# Perception Index development checkpoint · 2026-12-29 UTC

Unqualified, no active publication. [Offline instructions](README.md) and [research decisions](research/README.md) accompany this checkpoint in software-commons/perception-index.

Snapshot SHA-256 `b0d2e4ba7141c37efbb5e078b0354e06865b8c3525614417cece1c789aecfdbd`. Compute it over the LF bytes of SHA256SUMS with the HANDOFF.md line removed. The complete manifest also covers this handoff. Run `sha256sum -c SHA256SUMS` at the checkpoint. Use `git rev-parse HEAD` for the containing revision in a checkout.

## Adoption record

* SCIRS 2.0, protocol and action validator from protected software-commons/.github main at 2db0a594e7dbc50c62659c9e306e9c2e3c48a0da. First implementation uses the current 1.0 interpretation profile, with no migration or prior readers.
* SCIRS evidence baseline sces-v1.0 resolves through tag object 64d1827dc4c6ac5205e914b72e6eb8f02b283fbc to ab26f278422772f2d9e5d4dd016407d14372a710. Verified policy bundle 14da3f31f697ab828d4a4560f060dbe511861020db54bea7bc531e20ea0855ce. Validator SHA-256 d9cc54c045722a9449f9dcdecfa0c1a73f15e7cf14a27e8b79b56cce6157822f. GitHub tag ruleset 30757536 protects refs/tags/sces-v1.0 against update and deletion without bypass. The [publication run](https://github.com/software-commons/.github/actions/runs/45108031099) succeeded on the tagged commit. Its adoption guide identifies this published tag. No policy migration, reassessment of prior releases or compatibility exception applies. Do not substitute the newer bundle without applicable compatibility authorization.
* Engine 1.1.1 at a86b40ced8a6c064b47033a14bcfcbd16f16a35f matches the standard workflow. No trust receipt. No other reader tested.
* Protected [adoption PR 1](https://github.com/software-commons/perception-index/pull/1) landed at ae9786132d2fa48be0e3917e1d6c3e5adadad06b after separate technical review. Verified strict ruleset 30757566 and both GitHub Actions checks from app 15368 on the PR and main. [SCES](https://github.com/software-commons/perception-index/actions/runs/52434468771) and [domain validation](https://github.com/software-commons/perception-index/actions/runs/52434468307) succeeded on main before research. See GOVERNANCE.md for automation and remaining gates.

* Protected [adoption PR 1](https://github.com/software-commons/perception-index/pull/1) landed at ae9786132d2fa48be0e3917e1d6c3e5adadad06b after separate technical review. Verified strict ruleset 30757566 and both GitHub Actions checks from app 15368 on the PR and main. [SCES](https://github.com/software-commons/perception-index/actions/runs/52434468771) and [domain validation](https://github.com/software-commons/perception-index/actions/runs/52434468307) succeeded on main before research. See GOVERNANCE.md for automation and remaining gates.

* Protected [adoption PR 1](https://github.com/software-commons/perception-index/pull/1) landed at ae9786132d2fa48be0e3917e1d6c3e5adadad06b after separate technical review. Verified strict ruleset 30757566 and both GitHub Actions checks from app 15368 on the PR and main. [SCES](https://github.com/software-commons/perception-index/actions/runs/52434468771) and [domain validation](https://github.com/software-commons/perception-index/actions/runs/52434468307) succeeded on main before research. See GOVERNANCE.md for automation and remaining gates.

## Reconciliation

All six areas searched and independently challenged. All six remain open for access. Of 385 distinct candidates from 489 slots, 48 papers contribute 50 reviewed reports, 219 were excluded, 49 insufficient, two context only and 67 full protocols pending. Amendment A adds 11 distinct candidates from 17 slots, seven excluded, two insufficient and two awaiting access. See research/access-needed.csv for the 69 primary leads. Separately, the original method letter at https://www.nature.com/articles/226177a0 has only a subscription preview available here. No population-level absence claim. Resolve conflicting reuse notices and repository licensing before redistribution.

All included claims carry separate research and independent challenge records. Three initial revisions failed review. The revised reports retain the narrower conclusions. The wearable percentage remains disputed. The scope review predates the final repository manuscript checks. Use registry/coverage/current.json for the updated screen. Six synthetic scenarios remain isolated.

## Checks and hashes

Run README verification commands in order under Python 3.12. The pinned SCES validator accepts the registry with no active publication. The 28 project tests cover deterministic rebuilds, discovery, additions without consumer changes, condition changes, missing and conflicting inputs, altered evidence and unqualified dependencies. All three requested operations plus inspection have four cases each per package, 32 fixture checks total. Technical review caught an unknown background being treated as a known value. The rule now recognizes complete unknowns per field and regression tests cover original and changed inputs. No independent release grading. The real query in study_demo.py returns matched context, then uncertainty without lighting and an out-of-scope comprehension decision.

| File | SHA-256 |
|---|---|
| knowledge.json | `3a139722b90776bb025c0da122ece1752bfa6e7966e10e33b7fa8473679388e1` |
| fixtures/cases.json | `b75a132aa56c0ebd26b338c6e3cf2392bd28d76c02646261234b247a0cf56278` |
| research/reports.json | `d44d9dac7fa7d5c9169e144558f888b30b0f031b48e9b87c6ef51ccac479bc8e` |
| research/cases.json | `17b06fba8a30e21e2ca4edfb08b66bb3fccc2ff70a0abb01fc39a4a03bdaa81b` |
| registry/candidates/pi-01.jsonl | `2840d29921d29f8798cbebad7785270242e98be17e501299f9fe377f143b77f4` |
| registry/coverage/current.json | `12b1355fba9dd8bd9e3a04e7c8afe242290cf5bf559c0f89727197dbd4afb2cc` |

## Future assignment only

1. Obtain rights-cleared access for outstanding leads and reinspect affected passages, eligibility, rights and independent challenges. Keep unresolved evidence provisional. Recheck corrections and expiry before use.
2. Follow [the eight deferred tests and first command](research/measurement.md). Verify independent qualification of the completed Measurement edition and pin the exact release and digest before reassessment. Preserve current refusals until then.
3. Rebuild and review all affected evidence and operations on the next protected candidate. No automatic resumption, final integration, qualification, tag or publication is authorized by this checkpoint.
