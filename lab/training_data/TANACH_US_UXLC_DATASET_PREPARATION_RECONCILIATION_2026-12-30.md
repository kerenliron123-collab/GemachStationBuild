# Reconciliation: Tanach.us corpus-preparation eligibility — 30 December 2026

## Decision

The old `eligible_for_dataset_creation=false` field in the publisher rights summary is stale for the separately authorized preparation task. It was recorded on 28 December as part of a rights-only preflight, before the user issued the distinct instruction approving dataset preparation.

The later, explicit user approval is recorded in:

- `tanach_us_uxlc_sft_dataset_preparation_approval_2026-12-28.json`
- User instruction dated 28 December 2026: prepare and validate the first SFT dataset from the exact approved Tanach.us snapshot only.

The rights summary is therefore updated to distinguish:

| Scope | Effective value |
|---|---|
| Publisher permission for the exact UXLC 2.6 build 27.7 source | verified |
| User authorization to prepare and validate a dataset | true |
| Eligibility to create this dataset from the approved source | true |
| Authorization to start an SFT/LoRA training run | false |
| Blind quality gate passed | false |
| Model weights changed | false |
| Main/production modification or merge | not authorized |

## Why this is not a training authorization

Dataset preparation means parsing the authorized text, retaining exact XML and provenance, making train/validation partitions, and checking integrity and split separation. It does not run an optimizer, load training data into a model, update weights, or bypass the blind quality gate.

The old flag is superseded only as to dataset-preparation eligibility. The independent training-execution locks remain false.

## Source and exclusions

Only the official direct archive is in scope:

- Tanach.us UXLC 2.6, build 27.7.
- Archive SHA-256: `423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3`.
- 39 unmarked book XML files.
- Five DH-marked XML files excluded.
- Third-party fonts, website/site assets, and historical Sefaria snapshots excluded.
- Required attribution retained verbatim.

The authorized source's public technical page independently lists the same build, byte length, and SHA-256. Its license page states that biblical Hebrew text may be copied and gives the requested attribution. These permissions do not extend to fonts or other site files.

## Blind separation

The builder reads permission metadata only, not blind-test text. It reserves every approved private blind-holdout Tanakh chapter group from both train and validation, then verifies zero source-ID, reference, and chapter-group overlap. No test partition is emitted or included in the artifact.

## Execution boundary

This workstream may build, test, hash, and package the dataset. It must not invoke SFT/LoRA, any model trainer or trainer preflight, alter model weights, change main, or deploy to production.
