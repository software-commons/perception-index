# Perception Index

An offline **synthetic development draft** for asking how a sensory signal was tested. No scientific findings, release authorization or human performance estimates. See [governance](GOVERNANCE.md), [handoff](HANDOFF.md), [scope](research/scope.md) and [deferred tests](research/measurement.md).

## Reproduce offline

Use clean sibling exports of software-commons/.github named `base` and `standard` and software-commons/commons-engine named `reader`, at the three full commits in HANDOFF.md. Use Python 3.12 in a clean virtual environment. Supply wheels for the pinned dependencies in ../wheels or omit the first command if already installed.

```sh
python -I -m pip install --no-index --find-links ../wheels -r ../base/tools/sces/requirements.txt setuptools==80.9.0 wheel==0.45.1
python -I -m pip install --no-index --no-build-isolation --no-deps ../reader
python -B perception.py describe
python -B demo.py
python -B perception.py find '{"modality":"vision","task":"discrimination","population":"adults","setting":"lab"}'
python -B perception.py inspect '{"id":"detent"}'
python -B perception.py distinguish '{"id":"alerts","conclusion":"understood"}'
python -B perception.py transfer '{"id":"paired","channels":"visual"}'
```

The demo retrieves a red circle and blue triangle under bright lighting. It prints the original evidence locator, compares the full context, removes lighting and asks about understanding. Expected responses are **same context**, **uncertain** with lighting missing, and **out of scope**.

## Contract and review notes

Use the engine's describe method for exact argument names and result types. The CLI verifies the projection against a fresh build. Consumers can open knowledge.json directly with the pinned reader and a trusted document digest. Local discovery uses describe on this explicit file. Approval-based automatic selection is intentionally unavailable.

| Operation | Precondition and result | Limits and checks |
|---|---|---|
| find | Four exact case-sensitive strings. Filter returns matched, excluded and unresolved IDs. CLI adds inspected records in details. | No matches imply no matching fixture. Check both opposing rows even when metadata matches. |
| inspect | Supply an id. Returns original facts, typed links, revision evidence and unknown fields. | Missing thresholds stay null. A record's unresolved status can reflect a single missing field. |
| transfer | Supply id and proposed strings for the 19 fields in fixtures/profile.json. CLI maps omitted conditions to empty strings. Raw engine requires every input. | Any changed condition blocks. Otherwise any blank makes transfer uncertain. Exact matches only establish context equality. Literal n/a denotes an explicitly inapplicable condition. |
| distinguish | Supply id and conclusion. Reports same or different task for detection, discrimination, localization and integration. | Other questions are out of scope. Single-channel findings cannot establish a joint benefit. |

For transfer and task decisions an unavailable outcome propagates as null with unresolved or conflicting status. Always inspect status, trace, unknown fields and the value together. Unknown operations, wrong types and extra fields fail. No ranking or composition basis, numerical conversion, pooling, cross-device certification, decision UI or specialized algorithm is included.

## Maintenance

The source is fixtures/scenarios.json with profile.json and schemas/domain/scenario-1.json. The exporter binds their canonical digest to the common document and generates declarative rules. The reader evaluates them. The projection maps id to record identity, revision to ledger revision, opposes to reciprocal links and all other attributes to facts. The context ledger describes fixture metadata. The outcome ledger governs the outcome and threshold. Locators select the unique id in the input array. No synthetic locator is an inspection receipt.

Reserve `policy` for operation evidence. Require a definition for every reported threshold. Allocate unique durable lowercase IDs per scenario, never recycle them and use new IDs for changed identity. For compatible additions bump the edition, regenerate and update reviewed cases. Preserve old bytes in Git. Correct a fixture by incrementing its revision and recording the reason. Retain a withdrawn entry with withdrawn status, trace affected outputs and rerun checks. Future scientific corrections require append-only revisions, linked advisories and fresh approval. No third-party scientific text is included. The initial repository has no license grant. Redistribution rights and evidence-specific permissions remain open.

## Verification

```sh
python -I -B ../base/tools/sces/validate.py --policy-only
python -I -B ../base/tools/sces/validate.py --repo . --repository software-commons/perception-index --base 3e7b7d9ba6f4b5398ca3ac0aa1a58c06e1c69900
python -B -m unittest discover -s tests
python -B perception.py build --file ../rebuilt.json
python -I -B ../standard/tools/qualification/knowledge.py knowledge.json fixtures/cases.json --fixture
```

Compare ../rebuilt.json byte for byte to knowledge.json. The unit suite also checks the committed projection and repeats the build. For intentional edits use `python -B perception.py build` to replace the projection after reviewing the source changes.
