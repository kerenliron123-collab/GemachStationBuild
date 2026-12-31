# SFT preparation handoff — Tanach.us UXLC — 31 December 2026

## Current status

**The canonical Train/Validation package has now been found and independently reconciled. Dataset preparation is complete for this source snapshot. Full trainer preflight and SFT execution remain blocked.**

Canonical artifact:
- Workflow [52955284437](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52955284437), research branch `torah-ws1-sft-format-20261231`.
- Artifact ID: `18325952133`, `tanach-us-uxlc-dictalm-sft-prompt-completion-train-validation-only`.
- Downloaded artifact ZIP SHA-256: `6be00bf7937cdc1a44d34db8d0c9f207906ebfa4e50bbcbb76bdbc55b4c4b069`.
- Local file: `official-tanach-uxlc-sft-train-validation.zip`.
- Full independent reconciliation: `TANACH_SFT_OFFICIAL_ARTIFACT_RECONCILIATION_2026-12-31.md`.

## Source and rights

- Publisher: Tanach.us Inc.; exact snapshot UXLC 2.6, build 27.7.
- Source archive SHA-256: `423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3`.
- Source index SHA-256: `572ebac6d0249fbabaf808bf32377cab1b7b43fbb7ab0e6a5b2856c019a2278e`.
- 39 unmarked book XML files included; five DH-marked files excluded.
- Publisher SFT/LoRA/model-weight update permission is verified for this exact source snapshot. Required attribution is preserved: `Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), Tanach.us Inc., West Redding, CT, USA, Oct 2026.`
- The 28 Dec source-specific approval remains a dataset-preparation approval only. A later separate user approval for weight training was recorded for the isolated research branch; it must be represented by a current, separate execution-gate record and must not be retroactively written into the 28 Dec approval or silently substituted for the artifact's false execution flags.

## Canonical dataset and reconciliation

The source corpus is artifact `18271618763`, from workflow `52825568839`, ZIP SHA-256 `9ef8f602e496361fcf955df17d32ef84ac3d7921bb01cdf3d948d24a6df3205a`.

The official SFT artifact contains:
- Train: 38,444 prompt/completion rows.
- Validation: 6,630 rows.
- Total: 45,074 rows; 22,537 unique source verses.
- English and Hebrew reference prompts: 22,537 each.
- Provenance: 45,074 records.
- Chapter groups: 770 Train / 135 Validation; zero Train/Validation group overlap.

Independent row-level reconciliation passed: **45,074/45,074** completion rows match the source XML exactly; zero unmatched rows and zero source/provenance hash or citation mismatches. The official manifest group counts agree with the source corpus.

Canonical hashes:
- `train.jsonl`: `f4b0f8f3cc50e92185fbb37256c966f9fb983fa5d6d13a75f5ef74b0a2293559`.
- `validation.jsonl`: `97116316fe8a507465463777f45f8160a2a04296215f8498979000443d70c`.
- `provenance/train_validation_provenance.jsonl.gz`: `7ebb145b916ad507cbdad7744d69c8cc2d10105bf394e3aee04ce27dd39c3622`.
- `ATTRIBUTION.txt`: `f68c7d18faab15494537e2dceb31c18605a6adbfadbd1d2c6b0992e55ed8801e`.

Historical hash note: an earlier sidecar audit recorded provenance gzip SHA `36ae8bbc12aaac62623c4d0630bea57c7ca074849a63c2fde8846a16dddea99a`, different from the downloaded artifact's actual SHA `7ebb145b...`. The current artifact's own manifest and conversion audit agree with `7ebb145b...`; all 45,074 provenance records independently map to the source with zero row-level mismatches. The previous gzip bytes are unavailable for byte-level comparison, so retain this as an explicit historical metadata discrepancy.

The local independent rebuild (`tanach-sft-candidate-rebuild-pending-reconciliation-20261231.zip`, SHA `93de61302bdf5df5c3e56cb181b52f50ecc7d4460c77b082529174f4f9b9b165`) is **not canonical**: it authored a different system prompt and bilingual reference wrapper. Its XML targets were verified, but its prompt bytes differ. Do not send it to the trainer.

## Holdout, quality, and training gates

- 24 source-chapter groups and 111 XML targets remain reserved for private evaluation.
- Blind holdout text was not opened; no `test.jsonl` was emitted, loaded, or read for training.
- The official artifact is Train/Validation only. Its `trainer_preflight_compatible`, `blind_quality_gate_passed`, and `project_training_run_authorized` fields remain false.
- The completed 20-source exact-copy evaluation showed 60% baseline versus 85% memory, paired 95% bootstrap CI [0.10, 0.45]. This supports the read-only memory/retrieval exact-source task. It is not evidence of SFT-after-weight-update improvement and must not be relabelled as such.
- No SFT/LoRA, optimizer, adapter, checkpoint, or model-weight update has occurred.


## Full provenance and permissions audit — 31 December 2026

A second, record-level audit compared every official provenance record to the source corpus artifact, including 15 fields/checks. **All 15 checks passed on all 45,074 records; zero errors.**

Verified per row: prompt/example ID, deterministic record ID, source ID, both reference citations, exact archive SHA, source-book path and SHA, exact XML SHA, required publisher attribution, publisher training permission, user dataset-preparation authorization, training execution still false, split identity, and Ketiv/Qere variant status.

Counts: 22,537 Hebrew-reference rows; 22,537 English-reference rows; exactly 39 source-book XML files. 2,126 examples preserve Ketiv/Qere-marked verses; 42,948 contain no Ketiv/Qere elements.

Permission interpretation: the source-specific publisher permission and the user's 28 December dataset-preparation approval are confirmed for every row. Every row correctly retains `training_execution_authorized=false`. The later, separate user approval for weight training must be represented by its own current execution-gate record; do not alter the original approval or provenance flags.

Detailed report: `TANACH_SFT_PROVENANCE_DEEP_AUDIT_2026-12-31.md`.

## Next action

Use only artifact `18325952133` as the canonical Train/Validation package. Next, resolve the private test-partition and full trainer-preflight requirement in a separate private process, preserving the 24 held-out chapter groups and 111 reserved XML targets. Do not publish or inspect holdout text, invent a Test split, or change the canonical data hashes. Before any execution, write a separate current authorization/gate record that reconciles the later user approval with the artifact's immutable false execution flags. Keep all work on the isolated research branch; no main/production changes and no merge.
