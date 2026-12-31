# Tanach.us UXLC — official SFT artifact reconciliation

Date: 31 December 2026  
Research branch: `torah-ws1-sft-format-20261231`

## Result

**PASS — the official GitHub Actions Train/Validation artifact is identified and independently reconciled against the approved source corpus.** The local rebuild is not canonical and must not be used by the trainer.

- Workflow: [52955284437](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52955284437)
- Artifact: `18325952133` (`tanach-us-uxlc-dictalm-sft-prompt-completion-train-validation-only`)
- Downloaded ZIP SHA-256: `6be00bf7937cdc1a44d34db8d0c9f207906ebfa4e50bbcbb76bdbc55b4c4b069`
- Source corpus artifact `18271618763`, ZIP SHA-256: `9ef8f602e496361fcf955df17d32ef84ac3d7921bb01cdf3d948d24a6df3205a`
- Source archive SHA-256: `423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3`
- Source index SHA-256: `572ebac6d0249fbabaf808bf32377cab1b7b43fbb7ab0e6a5b2856c019a2278e`

## Independent reconciliation

| Check | Result |
|---|---:|
| Train examples | 38,444 |
| Validation examples | 6,630 |
| Total prompt/completion rows | 45,074 |
| Unique source verses | 22,537 |
| English / Hebrew prompts | 22,537 / 22,537 |
| Provenance records | 45,074 |
| Exact completion-to-source matches | 45,074 / 45,074 |
| Unmatched rows | 0 |
| Source/provenance hash or citation mismatches | 0 |
| Train / Validation chapter groups | 770 / 135 |
| Train–Validation group overlap | 0 |

Every completion matches the original source XML exactly and its recorded `verse_xml_sha256`. Every provenance record maps to the correct source reference and source-book hash.

## Canonical hashes

| File | SHA-256 |
|---|---|
| `train.jsonl` | `f4b0f8f3cc50e92185fbb37256c966f9fb983fa5d6d13a75f5ef74b0a2293559` |
| `validation.jsonl` | `97116316fe8a507465463777f45f8160a2a04296215f8498979000443d70c` |
| `provenance/train_validation_provenance.jsonl.gz` | `7ebb145b916ad507cbdad7744d69c8cc2d10105bf394e3aee04ce27dd39c3622` |
| `ATTRIBUTION.txt` | `f68c7d18faab15494537e2dceb31c18605a6adbfadbd1d2c6b0992e55ed8801e` |

The downloaded artifact's manifest and its internal conversion audit agree with these hashes. An earlier sidecar audit recorded provenance gzip SHA `36ae8bbc12aaac62623c4d0630bea57c7ca074849a63c2fde8846a16dddea99a`, which differs from the current downloaded artifact. The old gzip bytes were not available for byte comparison. This is retained as a historical metadata discrepancy; all 45,074 provenance rows were independently matched to the original source with zero content/hash/citation mismatches.

## Local rebuild decision

The independent local rebuild ZIP (`93de61302bdf5df5c3e56cb181b52f50ecc7d4460c77b082529174f4f9b9b165`) used a newly authored system prompt and a different bilingual prompt wrapper. Its prompt bytes differ from the audited canonical conversion; its XML targets passed source verification. **Do not use it as canonical.** Use artifact `18325952133` only.

## Holdout and execution status

- 24 source-chapter groups and 111 XML targets remain reserved for private evaluation.
- Blind holdout text was not opened; no Test file was emitted, loaded, or read.
- The artifact remains Train/Validation only; full trainer compatibility is false.
- The 20-source exact-source evaluation improved read-only memory/retrieval from 60% to 85%, with paired 95% bootstrap CI [0.10, 0.45]. This is not evidence of SFT-after-weight-update improvement.
- The artifact still records `project_training_run_authorized=false` and `blind_quality_gate_passed=false`. No SFT/LoRA, optimizer, adapter, checkpoint, or model-weight update occurred.

## Next action

Resolve the private test-partition/full trainer-preflight requirement in a separate private process. Keep holdout text out of the public repository and do not inspect, fabricate, or mix it into Train/Validation. Before any execution, write a separate current authorization/gate record reconciling the later user approval with the historical source-preparation manifest. Research branch only; no merge or main/production changes.


## Full provenance and permissions audit — 31 December 2026

A second, record-level audit compared every official provenance record to the source corpus artifact, including 15 fields/checks. **All 15 checks passed on all 45,074 records; zero errors.**

Verified per row: prompt/example ID, deterministic record ID, source ID, both reference citations, exact archive SHA, source-book path and SHA, exact XML SHA, required publisher attribution, publisher training permission, user dataset-preparation authorization, training execution still false, split identity, and Ketiv/Qere variant status.

Counts: 22,537 Hebrew-reference rows; 22,537 English-reference rows; exactly 39 source-book XML files. 2,126 examples preserve Ketiv/Qere-marked verses; 42,948 contain no Ketiv/Qere elements.

Permission interpretation: the source-specific publisher permission and the user's 28 December dataset-preparation approval are confirmed for every row. Every row correctly retains `training_execution_authorized=false`. The later, separate user approval for weight training must be represented by its own current execution-gate record; do not alter the original approval or provenance flags.

Detailed report: `TANACH_SFT_PROVENANCE_DEEP_AUDIT_2026-12-31.md`.
