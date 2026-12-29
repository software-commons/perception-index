# Perception Index controls

The development gate follows Measurement Index's pull request model. License Index's dedicated review app, merge queue, policy exception and release history do not transfer here. Keep independent technical review on the exact candidate, especially changes to workflows, evidence declarations, source selection or publication paths. A successful job alone is insufficient. Preserve prior decisions, their trust context and all historical inputs.

[Ruleset 30757566](https://github.com/software-commons/perception-index/rules/30757566) covers the default branch. It requires a pull request, resolution of review threads, strict checks from GitHub Actions (app 15368), and rejects deletion and non-fast-forward updates without bypass. Required checks are `Evidence / SCES validation` and `Perception validation`. The ruleset does not require a native approving user count. Verify authorized review separately and confirm the Actions identity, workflow, PR head, base, tested tree and landed commit before accepting changes.

Run the audit from a trusted checkout with authenticated gh and administrative read access.

```sh
python -I -B tools/protection.py software-commons/perception-index "Perception validation"
```

For a new index, review the template and supply its full repository and unique job name with `--create-if-empty` only under that owner's authority. The tool refuses to replace existing controls. Verify actual authenticated check runs before integration. Never run with write authority from an untrusted candidate.

## Research and publication gates

Use the original SCIRS evidence baseline. Its published tag and protection were verified as recorded in HANDOFF.md. This decision takes effect upon protected integration and successful checks. Do not apply a compatibility exception for another index. Verify shared decisions against protected organization history, compare exact baseline and successor validator behavior on the same frozen registry and predecessor, preserve old bytes, and use a reviewed adoption PR for pin changes. Keep the pinned SCES validation and domain jobs independent. The domain job verifies package integrity, tests, replay, and action fixtures. It prohibits active selection while the interpretation check is fixture-only.

Before any canonical candidate require the protected SCIRS caller pinned to the approved standard, exact active report digest and independent interpretation review on the same immutable candidate. Confirm rights, scientific inspection, separate challenge and custodied authorization. No job here grants approval or publishes. The Measurement boundary remains in force.
