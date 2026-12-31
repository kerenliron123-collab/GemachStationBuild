# SFT preparation handoff — Tanach.us UXLC — 31 December 2026

## Status

**Train/Validation source corpus and a prior prompt/completion conversion audit exist. No SFT/LoRA training has run. The current canonical conversion artifact and trainer preflight are not yet closed.**

This workstream is separate from the 20-source baseline-vs-memory blind evaluation. The 20 blind-evaluation sources have read-only inference/private blind-review permissions only and are explicitly not eligible for SFT/LoRA.

## Authorized source and task

- Publisher: Tanach.us Inc.
- Exact source snapshot: UXLC 2.6, build 27.7.
- Source archive SHA-256: `423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3`.
- Index SHA-256: `572ebac6d0249fbabaf808bf32377cab1b7b43fbb7ab0e6a5b2856c019a2278e`.
- 39 unmarked book XML files included; five DH-marked files excluded.
- Publisher permission for SFT/LoRA and model-weight updates is recorded for this exact source snapshot. User authorization covers preparation and validation of the dataset only, not a project training run.
- Required attribution: `Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), Tanach.us Inc., West Redding, CT, USA, Oct 2026.`

The SFT task is **Hebrew/English reference → exact original XML verse fragment**. It is not an audio/transcript corpus and does not by itself prove ASR improvement.

## Source corpus and previously audited conversion

Source corpus artifact:
- Workflow [52825568839](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825568839), artifact 18271618763.
- Source rows: 38,444 Train and 6,630 Validation; 22,537 unique verses represented by English and Hebrew reference prompts.
- 24 blind-holdout chapter groups and 111 XML targets excluded; test text unopened; no public test file emitted.

Existing GitHub conversion audit in `TANACH_US_UXLC_SFT_PROMPT_COMPLETION_CANDIDATE_2026-12-31.md` and `tanach_sft_prompt_completion_conversion_audit_2026-12-31.json` reports:
- 38,444 Train; 6,630 Validation; 45,074 total examples.
- 22,537 unique source verses; 22,537 English and 22,537 Hebrew prompts.
- 45,074 provenance records; 0 bilingual pair failures; 0 row/provenance mismatches.
- 0 Train/Validation group, source-ID, or XML-target overlap.
- XML hash and parse checks PASS; 5 conversion unit tests PASS.
- Recorded output ZIP SHA-256: `4d4a45cfba91fcf9f6cda6311cbd9f3c323656fd196bdffb3f5ae5f6cd01b432`.
- Recorded Train file SHA-256: `f4b0f8f3cc50e92185fbb37256c966f9fb983fa5d6d13a75f5ef74b0a2293559`.
- Recorded Validation file SHA-256: `97116316fe8a507465463777f45f8160a2a04296215f8498979000443d70c`.

## Independent local rebuild and unresolved hash reconciliation

A separate local rebuild was made from source artifact 18271618763. It contains:
- `train.jsonl`: 38,444 prompt/completion rows.
- `validation.jsonl`: 6,630 prompt/completion rows.
- source provenance and required attribution.
- manifest, independent audit, and scope notes.
- no `test.jsonl`, no private holdout text, no source text from the 20 blind-evaluation sources.

The local rebuild passed its own checks: source archive/index pin, row XML hashes, XML well-formedness, bilingual pairing, provenance-to-prompt/target mapping, Train/Validation separation, and overlap checks against the reserved holdout.

**It is not yet the canonical artifact:** the local rebuild's Train and Validation hashes differ from the previously committed conversion audit. Its local archive is named `tanach-sft-candidate-rebuild-pending-reconciliation-20261231.zip`, SHA-256 `93de61302bdf5df5c3e56cb181b52f50ecc7d4460c77b082529174f4f9b9b165`. It is not committed to this public repository and must not be sent to the trainer as the canonical dataset until the original conversion recipe and recorded file hashes are reconciled.

## Trainer and execution gates

The current full trainer requires:
- separate Train, Validation, and private Test split files;
- source-group descriptors for all three splits;
- valid provenance and file hashes.

The existing 45,074-row conversion intentionally contains Train and Validation only, so its recorded audit says `full_trainer_preflight_compatible=false`. Do not create a fake test split, copy holdout text into a public artifact, or open the blind holdout to make the preflight green.

The following remain false:
- `project_training_run_authorized`
- `blind_quality_gate_passed`
- `training_started`
- `model_weights_changed`

No SFT/LoRA, optimizer, adapter, checkpoint, or weight update has occurred. The existing 20 baseline/memory sources must not be routed into SFT because their permissions are limited to read-only retrieval and private blind evaluation.

## Next work

1. Reconcile the independently rebuilt Train/Validation hashes with the existing conversion audit, or restore the exact original converter and artifact.
2. Keep the private blind partition closed and maintain three-way split/source-group separation.
3. Do not run training or alter main/production. Training execution remains blocked until the blind quality gate and separate project-run authorization are satisfied.
