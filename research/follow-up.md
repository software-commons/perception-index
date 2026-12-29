# Perception Index · Transfer and sensory tasks

This development operation review supplements [the original brief](brief.md), [follow-up scope](brief4.md) and [input contract](../README.md). The baseline and protected main were both [7c59a9c](https://github.com/software-commons/perception-index/tree/7c59a9c0125c320200a13889c5ef5b677b8b954d). Its study package SHA-256 was `9e71b7ffa8e3ce2786c8bbb6466262fb1ed905b77d4e2d57f85c6c1d91792e30`. Use that commit for historical replay. Both previous 16-case files are retained byte for byte.

## Reproduction and frozen expectations

Derive each proposal by taking the 19 named conditions from one record's facts, retaining its id. With letter-spacing, leave every other input unchanged and set lighting to the empty string, unknown or one space. The previous package and its single-object CLI returned missing, mismatch and mismatch respectively. The last two blocked transfer without a measured difference. [Independent expectations](expected-transfer.json) were frozen before implementation at 19:42:59 UTC on 29 December 2026. A preview included the old embedded declaration. The reviewer derived the expected outcomes from the facts and vocabulary without running the old code. SHA-256 `ad436e399cfca08f485a5ddfdb519ba83d98653626bbc16e2053065ce539e2f7`.

| Study substitution | Baseline uncertain | Baseline blocked | Corrected uncertain | Corrected blocked |
|---|---:|---:|---:|---:|
| Empty | 941 | 0 | 941 | 0 |
| unknown | 16 | 925 | 941 | 0 |
| One space | 16 | 925 | 941 | 0 |

Of 1,026 source cells, 85 already hold the generic unknown. The remaining 941 include 16 complete field-specific unknown descriptions, leaving 925 known inputs. With no changes, eight studies return same context and 46 return uncertainty. These counts describe queries. They do not count independent samples. The field vocabulary is checked against the schema, including the explicit distinction between a missing condition and an incomplete but meaningful description.

For each of the 925 known cells, the change to a new condition alongside another missing field must block and identify both reasons. Study coverage is 3,802 proposals through the raw reader and 4,743 through the separate CLI process, including 941 omissions. Synthetic coverage is 424 and 538 respectively, including both conflicting records. Extra controls check Unicode whitespace, reserved syntax, null and wrong types, literal n/a, unavailable outcomes and an isolated withdrawal. No trust decision is implied. The matrix, both case files and adverse controls are draft checks. None are release graded.

## Response versus construct

Classify the quantity estimated in the reported comparison. An integration assignment requires that the reported estimate address the relation or competition between sensory channels in the same trials. A response discriminating two choices is compatible with that construct. A judgment of order within one modality stays discrimination when another channel merely cues it. Inspect the response, alternatives, channel availability, criterion and exclusions before using the label.

| Report | Response and estimate | Assignment |
|---|---|---|
| [flashbeep-window](../sces/records/claim/flashbeep-window--2.json) | Button judgment of synchrony. Gaussian standard deviation of a fitted synchrony curve. See Zhou et al., pp. 670–673, equation 1 and Table 1. | Discrimination → integration |
| [flash-click-window](../sces/records/claim/flash-click-window--1.json) | Gamepad judgment of synchrony. Distance between two 50 percent simultaneous-response crossings. | Integration retained |
| speech-lead-window, synchrony-ratio, trained-hemifield | Direction-specific widths, response ratios or changes in window width across joint presentations. | Integration retained |
| competing-modalities, concussion-order | Cross-modal competition or a fitted cross-modal timing proxy, even with first-modality choices. | Integration retained |
| mirror-order, tone-order-noise | Order of two visual or two auditory signals. A preceding somatic cue in the former does not turn the reported visual order bias into a between-channel timing estimate. | Discrimination retained |

[Research inspections](methods4.json) preserve the original claim hashes and the pending status at the time of extraction. [Independent challenges](p5-review.json) cover all nine originals and the successor hash. See [the exact supersession](../sces/records/disposition/status-flashbeep-window--2.json) and [review](../sces/records/verification/review-flashbeep-window--2.json). The reported numeric width, population, response and limitations remain unchanged. Do not pool the widths, infer sensory fusion, or treat the two studies as showing equivalent outcomes. Trial-level refitting and a new external corrections search were outside this follow-up.

## Operation bindings and replay

The study document uses perception/reported 1.0.0 and rules 0.4.0-draft. The separate fictional document uses perception/scenario and rules 0.2.0-synthetic. [Handoff](../HANDOFF.md) pins policy, interpreter, artifact hashes and commands. Each study's inspected ledger binds it to the exact claim, source, passage, scope, rights and limits. The literal text comparison policy is an index convention with no preference weighting or ranking. The declarative guard uses NUL as a reserved boundary sentinel because Commons Engine 1.1.1 has no whitespace trimming operator. Leading or trailing whitespace makes the input unavailable. Checking whole values preserves interior whitespace and descriptions of partial information.

Find filters by the revised task, inspect returns the selected record, distinguish compares the recorded construct and transfer lists the field-level differences. The projection validates prior and successor hashes and the supersession chain. Only the predicate and revision can differ in this reclassification. No conversion, pooling, external bindings or recursive dependencies are enabled. Preserve the 2026-12-28 search cutoff and all 66 access limits. Reopen affected work on source correction, changed eligibility, rights, expiry, updated policy or rule changes. The protected development decision is recorded with the merge of this exact tree.

Run `python -B -m unittest discover -s tests -p test_transfer.py` for the two executable clients and the independent raw-reader matrix. The full suite and both fixture verifiers are listed in README.md.
