# Perception Index

This unqualified development draft lets a reader find studies, compare their reported conditions and check which sensory task they tested. Use [the research register](research/README.md) for coverage and [the handoff](HANDOFF.md) for the exact snapshot, checks and limits. [Governance](GOVERNANCE.md) and the [Measurement boundary](research/measurement.md) apply throughout.

## Reproduce offline

Use clean sibling exports of software-commons/.github named `base` and `standard` and software-commons/commons-engine named `reader`, at the three full commits in HANDOFF.md. Use Python 3.12 in a clean virtual environment. Supply wheels for the pinned dependencies in ../wheels or omit the first command if already installed.

```sh
python -I -m pip install --no-index --find-links ../wheels -r ../base/tools/sces/requirements.txt setuptools==80.9.0 wheel==0.45.1
python -I -m pip install --no-index --no-build-isolation --no-deps ../reader
python -B observations.py describe
python -B study_demo.py
python -B observations.py find '{"modality":"hearing","task":"detection","population":"*","setting":"*"}'
python -B observations.py inspect '{"id":"letter-spacing"}'
python -B observations.py distinguish '{"id":"letter-spacing","conclusion":"understood"}'
python -B observations.py transfer '{"id":"flash-click-window","channels":"visual"}'
```

All six research areas have access-limited comparisons. See [the follow-up](research/access-brief.md) and [decisions by PMID](research/access-review.json).

Use Python UTF-8 mode for terminals with limited native encoding. The study demo follows [the peripheral letter study](https://pmc.ncbi.nlm.nih.gov/articles/PMC13743824/) from exact study metadata through its original experiment and back to Figure 3A. It shows the two reported critical spacings, removes lighting, then checks comprehension. Changing the channels of a flash and click trial blocks context transfer even if other facts are absent.

### Synthetic checks

The following commands operate exclusively on fictional records.

```sh
python -B perception.py describe
python -B demo.py
python -B perception.py find '{"modality":"vision","task":"discrimination","population":"adults","setting":"lab"}'
python -B perception.py inspect '{"id":"detent"}'
python -B perception.py distinguish '{"id":"alerts","conclusion":"understood"}'
python -B perception.py transfer '{"id":"paired","channels":"visual"}'
```

The demo retrieves a red circle and blue triangle under bright lighting. It prints the original evidence locator, compares the full context, removes lighting and asks about understanding. Expected responses are **same context**, **uncertain** with lighting missing, and **out of scope**.

## Contract and review notes

Both clients accept `describe` with no input or an empty JSON object. Use `build` without positional input. An optional `--file PATH` selects the output file for a build or the checked projection for a query. Spell out each option and supply it only once. Invalid build arguments stop the command before it writes a file.

Use the engine's describe method for exact argument names and result types. The CLI verifies the projection against a fresh build. Consumers can open research/reports.json for studies or knowledge.json for synthetic examples directly with the pinned reader and a trusted document digest. Local discovery uses describe on this explicit file. Approval-based automatic selection is intentionally unavailable.

| Operation | Precondition and result | Limits and checks |
|---|---|---|
| find | Four case-sensitive strings. Study searches also accept `*` per field. Filter returns matched, excluded and unresolved IDs. CLI adds inspected records in details. | No matches imply no matching record in this file. Check both opposing rows even when metadata matches. |
| inspect | Supply an id. Returns original facts, typed links, revision evidence and unknown fields. | Missing thresholds stay null. A record's unresolved status can reflect a single missing field. |
| transfer | Supply id and proposed strings for the 19 fields in fixtures/profile.json. CLI maps omitted conditions to empty strings. Raw engine requires every input. | A known change blocks. Otherwise any missing condition makes transfer uncertain. See the input contract below. Exact matches only establish context equality. Literal n/a denotes an explicitly inapplicable condition. |
| distinguish | Supply id and conclusion. Reports same or different task for detection, discrimination, localization and integration. | Other questions are out of scope. Single-channel findings cannot establish a joint benefit. |

For transfer and task decisions an unavailable outcome propagates as null with unresolved or conflicting status. Always inspect status, trace, unknown fields and the value together. Unknown operations, wrong types and extra fields fail. No ranking or composition basis, numerical conversion, pooling, cross-device certification, decision UI or specialized algorithm is included.

## Transfer input contract

Both clients and the raw reader use the same declarative rule. The source exporter requires unpadded nonempty condition strings and rejects the reserved wildcard and NUL. Represent an unknown source value with `unknown` or a field-specific marker from fixtures/profile.json. The study schema must agree with this vocabulary. On either side the generic marker is case-insensitive. Field markers are whole strings with exact case in the named dimension. Embedded uncertainty in a longer known description remains visible for human review. A value of `n/a` is known, explicitly inapplicable and compares literally.

Raw calls require id and all 19 string conditions. The CLI alone fills omitted conditions with empty strings. Empty strings, whitespace-only strings and text with leading or trailing whitespace are treated as missing without trimming a known value into a match. The whitespace set is Python 3.12 str.isspace, encoded in the package. Interior spaces remain significant. A standalone star is a wildcard only in study find. A star as the entire transfer condition or any embedded NUL yields `invalid input` and the offending field names. Extra arguments, a missing id and non-string arguments are errors. No malformed condition supplies evidence of a factual difference.

Read status before value. Unavailable outcomes such as withdrawn and conflicting evidence prevent a context verdict. For valid available inputs, inspect all 19 reasons. A mismatch between two known values takes precedence over missing information elsewhere. An exact match says nothing about the equivalence of measurements or outcomes.

For many comparisons run `python -B observations.py transfer --jsonl < proposals.jsonl` in a shell supporting input redirection. Use one UTF-8 JSON object per line. Each answer is one JSON line in order. The first malformed request stops the stream with a line number. The regular single-object commands still work. [Regression evidence and task decisions](research/follow-up.md) explain the reviewed changes.

## Maintenance

The scientific registry uses SCES source, claim, dependency, verification and disposition revisions. The report list pins individual claims in registry/reports.json. For each one, observations.py checks the entity and disposition, follows the exact support edge, binds two separate inspection events and projects only the reviewed report. The report contract is schemas/domain/report-1.json. The shared operation inputs are in fixtures/profile.json. The exporter imports no synthetic findings. Study ids are claim ids. Source aliases use the recorded source id plus a revision suffix after the first. Use psyarxiv-h8dsg-v1 for the preprint. Its journal edition is unresolved. Scope values are local keys into the claim conditions. Stimulus expands to signal, alternative and baseline. Protocol includes exposure, apparatus, geometry, environment, timing, feedback, channels and response. The modality map retains the original label. A null threshold has no asserted value, even when the outcome includes a statistic. The missing list in report-1.json identifies fully unspecified values per condition in addition to the generic unknown marker. Review the list on every addition. For partial descriptions, matching means identical recorded text only. A known block location cue can match even when response feedback remains unspecified. Inspect that text before interpreting a context match.

For synthetic testing the source is fixtures/scenarios.json with profile.json and schemas/domain/scenario-1.json. The exporter binds their canonical digest to the common document and generates declarative rules. The reader evaluates them. The projection maps id to record identity, revision to ledger revision, opposes to reciprocal links and all other attributes to facts. The context ledger describes fixture metadata. The outcome ledger governs the outcome and threshold. Locators select the unique id in the input array. No synthetic locator is an inspection receipt.

Reserve `policy` for operation evidence. Require a definition for every reported threshold. Allocate unique durable lowercase IDs per scenario, never recycle them and use new IDs for changed identity. For compatible additions bump the edition, regenerate and update reviewed cases. Preserve old bytes in Git. Correct a fixture by incrementing its revision and recording the reason. Retain a withdrawn entry with withdrawn status, trace affected outputs and rerun checks. Future scientific corrections require append-only revisions, linked advisories and fresh approval. Only bibliographic metadata, analytical notes, locators and digests accompany reports. Source manuscripts stay outside the package. The initial repository has no license grant. Redistribution rights and evidence-specific permissions remain open.

## Verification

```sh
python -I -B ../base/tools/sces/validate.py --policy-only
python -I -B ../base/tools/sces/validate.py --repo . --repository software-commons/perception-index
python -B -m unittest discover -s tests
python -B observations.py build --file ../reports.json
python -I -B ../standard/tools/qualification/knowledge.py research/reports.json research/cases.json --fixture
python -B perception.py build --file ../rebuilt.json
python -I -B ../standard/tools/qualification/knowledge.py knowledge.json fixtures/cases.json --fixture
```

For a Git checkout also run the registry command with `--base 7c59a9c0125c320200a13889c5ef5b677b8b954d` at this checkpoint. Compare ../reports.json to research/reports.json and ../rebuilt.json byte for byte to knowledge.json. The unit suite also checks the committed projection and repeats the build. For intentional edits use `python -B perception.py build` to replace the projection after reviewing the source changes.
