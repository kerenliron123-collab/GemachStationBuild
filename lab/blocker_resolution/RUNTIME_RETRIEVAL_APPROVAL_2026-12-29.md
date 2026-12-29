# Explicit runtime retrieval approval — 29 December 2026

## Decision recorded
The user explicitly approved all 19 source-specific requests in artifact `torah-runtime-retrieval-permission-request-packet` from workflow run [#52584395171](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52584395171).

Approved scope: `read_only_exact_source_retrieval` only. Each exact, already-verified source may be retrieved unchanged as context for source-memory comparison.

This approval does **not** authorize:
- paraphrase, editorial rewriting, or generated-source approval;
- SFT, LoRA, training, or model-weight updates;
- use of public-test-overlapping material as a private blind holdout.

All permission records keep `sft_eligible`, `lora_eligible`, `model_rewrite_allowed`, and `model_weights_update_allowed` set to `false`.

## Approved packet
19 unique approval IDs were matched against the CI-generated request packet and the underlying exact-source-preservation approvals. The source IDs and SHA-256 values were carried over unchanged. No text was added to or altered in the source approvals.

Domain distribution:
- Tanakh: 5
- Babylonian Talmud: 4
- Jerusalem Talmud: 4
- Rambam: 4
- Shulchan Aruch: 1
- Additional Tanakh Genesis records included in the packet count above.

The packet includes Genesis 1:3, which overlaps a public test source. Runtime retrieval is approved, but `private_blind_holdout_eligible` remains false; this source cannot count toward the private blind holdout.

## Registry changes
- Added 19 exact-source records to `lab/sentence_learning/approved_pd_source_memory_data.js`.
- Added 19 source-specific permission records to `lab/sentence_learning/runtime_memory_permissions.jsonl`.
- Preserved the pre-existing permission; total runtime permissions and registry entries are now 20.
- All 20 permission records point to the exact current JS registry Git blob SHA.
- The 19 new registry records preserve source text, source hash, reference, edition, license, source URL, attribution URL, and source-check metadata from the verified approvals.

## Safety state
```
runtime_retrieval_authorized_sources = 20
new_runtime_retrieval_authorizations = 19
training_authorized_sources          = 0
project_training_run_authorized      = false
blind_quality_gate_passed            = false
gpu_training_ready                   = false
training_started                     = false
model_weights_changed                = false
```

## Validation still required
The permission registry has been structurally updated on the isolated branch. The repository validator and test suite must pass against this exact branch before the permissions are treated as operationally active. No inference, SFT/LoRA, training, or model-weight changes were run.
