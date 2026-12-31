# Perception Index development checkpoint · 2026-12-29 UTC

Unqualified, no active publication. [Offline instructions](README.md) and [research decisions](research/README.md) accompany this checkpoint in software-commons/perception-index.

Snapshot SHA-256 `d3985de9696dfef7333f64be5bdd3815d0bae2df61a80ce456d52b8634defc92`. Compute it over the LF bytes of SHA256SUMS with the HANDOFF.md line removed. The complete manifest also covers this handoff. Run `sha256sum -c SHA256SUMS` at the checkpoint. Use `git rev-parse HEAD` for the containing revision in a checkout.

## CLI maintenance

The [original checkpoint](https://github.com/software-commons/perception-index/tree/7cb936a1b8dc8c2511812733606803650e62ee63) preserves the previous snapshot `2f47dcd7fe29472a33eafe68a3ae88e747ee014efaeafda56962f4f038ac0d93`. Both clients now reject extra build inputs before writing and reject malformed or nonempty discovery inputs. Four additional tests exercise CLI and wrapper boundaries. The 34 checks below describe the original run. Neither projection, their case files nor the eight deferred tests changed. Licensing statements from the checkpoint are historical. See [NOTICE](NOTICE).

## Adoption record

* SCIRS 2.0, protocol and action validator from protected software-commons/.github main at 2db0a594e7dbc50c62659c9e306e9c2e3c48a0da. First implementation uses the current 1.0 interpretation profile, with no migration or prior readers.
* SCIRS evidence baseline sces-v1.0 resolves through tag object 64d1827dc4c6ac5205e914b72e6eb8f02b283fbc to ab26f278422772f2d9e5d4dd016407d14372a710. Verified policy bundle 14da3f31f697ab828d4a4560f060dbe511861020db54bea7bc531e20ea0855ce. Validator SHA-256 d9cc54c045722a9449f9dcdecfa0c1a73f15e7cf14a27e8b79b56cce6157822f. GitHub tag ruleset 30757536 protects refs/tags/sces-v1.0 against update and deletion without bypass. The [publication run](https://github.com/software-commons/.github/actions/runs/45108031099) succeeded on the tagged commit. Its adoption guide identifies this published tag. No policy migration, reassessment of prior releases or compatibility exception applies. Do not substitute the newer bundle without applicable compatibility authorization.
* Engine 1.1.1 at a86b40ced8a6c064b47033a14bcfcbd16f16a35f matches the standard workflow. No trust receipt. No other reader tested.
* Protected [adoption PR 1](https://github.com/software-commons/perception-index/pull/1) landed at ae9786132d2fa48be0e3917e1d6c3e5adadad06b after separate technical review. Verified strict ruleset 30757566 and both GitHub Actions checks from app 15368 on the PR and main. [SCES](https://github.com/software-commons/perception-index/actions/runs/52434468771) and [domain validation](https://github.com/software-commons/perception-index/actions/runs/52434468307) succeeded on main before research. See GOVERNANCE.md for automation and remaining gates.
* Protected [development PR 2](https://github.com/software-commons/perception-index/pull/2) landed at 3c63b52f99ad53a987c6df1e1be239b91ba6495d after independent approval of 19b3960833562f41290591e9a1d00a98d69ba576. Both [SCES](https://github.com/software-commons/perception-index/actions/runs/52443273941) and [domain](https://github.com/software-commons/perception-index/actions/runs/52443273371) passed on the landed tree. The 0.3.0-draft extended that development snapshot.

* Protected [PR 3](https://github.com/software-commons/perception-index/pull/3) landed at 7c59a9c0125c320200a13889c5ef5b677b8b954d. Use it for prior behavior, including the original discrimination assignment for flashbeep-window. The successor study edition is 0.4.0-draft and its synthetic companion is 0.2.0-synthetic.

## Transfer follow-up

[Review and replay](research/follow-up.md) cover both interfaces. Before correction the unknown and space probes each yielded 925 false blocks in 941 substitutions. After correction each yielded zero. Empty strings stayed uncertain in all 941. The former error involved caller inputs, distinct from the earlier missing-source fix. The raw reader still requires complete typed argument objects. Both editions reject reserved transfer syntax and retain conflicting or withdrawn evidence.

Separate executions inspected nine timing studies. Only flashbeep-window changed, from discrimination to integration. The historical supported claim has a supersession event. Four earlier failed revisions remain withheld. No scientific equivalence, sensory benefit or release authorization follows.

## Reconciliation

All six areas searched and independently challenged. All six have access-limited scientific questions. The development search is complete. The 385 distinct candidates from 489 slots comprise 51 included, 219 excluded, 49 insufficient, two context only and 64 awaiting full protocols. Including the separately identified preprint, the draft contains 54 reviewed reports. Amendment A adds 11 distinct candidates from 17 slots, seven excluded, two insufficient and two awaiting access. See research/access-needed.csv for the 66 primary leads. Separately, the original method letter at https://www.nature.com/articles/226177a0 has only a subscription preview available here. No population-level absence claim. Resolve conflicting reuse notices and repository licensing before redistribution.

All included claims carry separate research and independent challenge records. Four initial revisions failed review, including the missing trial block selection criterion for finger-pulse. The revised reports retain the narrower conclusions. The wearable percentage remains disputed. See research/access-review.json and research/comparator-review.json for follow-up inspections. The 69 original leads yielded three primary protocols. One further preprint was assessed independently of the unavailable journal edition. Use registry/coverage/current.json for the updated screen. Six synthetic scenarios remain isolated.

## Checks and hashes

Run README verification commands in order under Python 3.12. The pinned SCES validator accepts the registry with no active publication. The 34 project tests cover deterministic rebuilds, discovery, additions without consumer changes, condition changes, missing and conflicting inputs, altered evidence and unqualified dependencies. All three requested operations plus inspection have four cases each per package, 32 fixture checks total. Technical review caught an unknown background being treated as a known value. The rule now recognizes complete unknowns per field and regression tests cover original and changed inputs. No independent release grading. The real query in study_demo.py returns matched context, then uncertainty without lighting and an out-of-scope comprehension decision.

| File | SHA-256 |
|---|---|
| knowledge.json | `d548083791a0a264e91e55ae5341cba9653449724edf53a54710205b5655279a` |
| fixtures/cases.json | `b75a132aa56c0ebd26b338c6e3cf2392bd28d76c02646261234b247a0cf56278` |
| research/reports.json | `b76b4f91b9f841f2d4dc825f2994b6b6b300a3957010d39c71d8abc6f042e95a` |
| research/cases.json | `10d7bcc7ca5b2f431d780b38daf0b2d1abdc1fe8c28b928cfaaf43453ae08bb3` |
| registry/candidates/pi-01.jsonl | `a0e9a7387392826a2f1d72441328582132e38118059740525300c7da27c24d16` |
| registry/coverage/current.json | `b6d305bafcc1691e334fcbc48e101e570d196d0829c56b561b83cd40dc42292d` |

## Future assignment only

1. If rights-cleared materials become available, reinspect affected passages, eligibility, rights and independent challenges. Keep unresolved evidence provisional. Recheck corrections and expiry before use.
2. Follow [the eight deferred tests and first command](research/measurement.md). Verify independent qualification of the completed Measurement edition and pin the exact release and digest before reassessment. Preserve current refusals until then.
3. Rebuild and review all affected evidence and operations on the next protected candidate. Measurement-dependent integration, scientific qualification, tagging and publication remain deferred.
