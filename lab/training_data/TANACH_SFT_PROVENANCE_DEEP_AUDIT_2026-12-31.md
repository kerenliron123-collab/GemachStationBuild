# Tanach.us UXLC — full provenance/permissions audit

Date: 31 December 2026  
Canonical artifact: GitHub Actions artifact `18325952133`  
Status: **PASS — 45,074/45,074 provenance records passed 15 field-level checks.**

## Audit scope

The official Train/Validation artifact was checked against the source corpus artifact `18271618763`. The audit did not read, export, or materialize private holdout text. It checked only records present in Train/Validation and their permission/provenance metadata.

## Results

| Check | Passed |
|---|---:|
| Provenance rows | 45,074 / 45,074 |
| `prompt_id` equals `example_id` | 45,074 / 45,074 |
| Deterministic `record_id` formula | 45,074 / 45,074 |
| `source_id` matches source corpus | 45,074 / 45,074 |
| Hebrew/English references match source citation | 45,074 / 45,074 |
| Source archive SHA matches approved snapshot | 45,074 / 45,074 |
| Source book path matches | 45,074 / 45,074 |
| Source book SHA matches | 45,074 / 45,074 |
| Exact XML SHA matches original source fragment | 45,074 / 45,074 |
| Required publisher attribution matches | 45,074 / 45,074 |
| Publisher training permission is true | 45,074 / 45,074 |
| User dataset-preparation authorization is true | 45,074 / 45,074 |
| Training-execution authorization remains false | 45,074 / 45,074 |
| Split identity matches source | 45,074 / 45,074 |
| Ketiv/Qere variant metadata matches | 45,074 / 45,074 |

Additional counts: 22,537 Hebrew-reference rows, 22,537 English-reference rows; 38,444 Train rows, 6,630 Validation rows; exactly 39 source-book XML files. 2,126 examples preserve Ketiv/Qere-marked verses; 42,948 have no Ketiv/Qere elements.

**Errors: 0.** No provenance record was unmatched to its exact source row.

## Permission interpretation

Publisher training permission and user authorization for dataset preparation are true for every row in this exact Tanach.us snapshot. The dataset correctly carries `training_execution_authorized=false` for every row. A later, separate user approval to run training in the isolated research branch must be recorded in its own execution-gate/authorization file, not written backward into the original source-preparation approval or individual provenance records.

## Remaining gates

This audit does not certify a full trainer preflight, nor prove that an SFT weight update improves the editor. The official package remains Train/Validation only. Private holdout text was not opened or emitted; 24 chapter groups and 111 XML target hashes remain reserved. The completed 20-source exact-source comparison supports a positive result for read-only memory/retrieval (60% baseline vs 85% memory; paired 95% CI [0.10, 0.45]); it is not a post-SFT weight evaluation.

No model training, optimizer step, adapter/checkpoint creation, weight change, merge, or production modification occurred.
