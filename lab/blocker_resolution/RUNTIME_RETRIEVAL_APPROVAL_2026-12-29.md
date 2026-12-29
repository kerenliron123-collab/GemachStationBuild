# Explicit runtime retrieval approval — 29 December 2026

## Decision recorded
The user explicitly approved all 19 source-specific requests in artifact `torah-runtime-retrieval-permission-request-packet` from workflow run [#52584395171](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52584395171).

Approved scope: `read_only_exact_source_retrieval` only. The approval was recorded for every request, but later independent rights review takes precedence where a source's use status is unresolved.

This approval does **not** authorize:
- paraphrase, editorial rewriting, or generated-source approval;
- SFT, LoRA, training, or model-weight updates;
- use of public-test-overlapping material as a private blind holdout.

All active permission records keep `sft_eligible`, `lora_eligible`, `model_rewrite_allowed`, and `model_weights_update_allowed` set to `false`.

## Approved packet and subsequent rights exclusion
19 unique approval IDs were matched against the CI-generated request packet and underlying exact-source-preservation approvals. The exact source texts and SHA-256 values were carried forward unchanged.

After the user's approval, a separate edition-specific rights review identified a conflict for **Shulchan Arukh, Choshen Mishpat 388:3**, Lemberg 1898:
- Sefaria exact-version metadata labels the version Public Domain.
- The exact National Library of Israel catalogue record `NNL_ALEPH990020977730205171` marks it copyright-restricted with no use license.
- The exact scan, base-text layer, and separation from additional commentary have not been verified.

That source is therefore **blocked from runtime retrieval**, despite having been part of the approved request packet. It remains in the underlying approval history, but was removed from the active runtime registry and permission list. The exclusion is recorded in `runtime_retrieval_permission_exclusions.jsonl` and must not be bypassed until the rights conflict is resolved.

## Active registry state
- 18 of the 19 packet sources remain active for exact-source read-only retrieval.
- The pre-existing separately approved Orach Chayim 117:4 source remains active.
- Total active runtime retrieval sources: **19**.
- The blocked Choshen Mishpat source is not in the active registry or permissions.
- All active permission rows point to the current JS registry Git blob SHA.
- The Genesis 1:3 public-test overlap remains ineligible for private blind holdout.

Active domain distribution:
- Tanakh: 6
- Babylonian Talmud: 4
- Jerusalem Talmud: 4
- Rambam: 4
- Shulchan Aruch: 1 (the previously approved Orach Chayim source)

## Safety state
```
runtime_retrieval_authorized_sources = 19
packet_sources_approved_by_user      = 19
packet_sources_blocked_after_rights_review = 1
new_runtime_retrieval_authorizations = 18
blocked_rights_conflict_sources      = 1
training_authorized_sources          = 0
project_training_run_authorized      = false
blind_quality_gate_passed            = false
gpu_training_ready                   = false
training_started                     = false
model_weights_changed                = false
```

## Validation
The validation chain now includes the rights-exclusion registry and fails if an excluded source appears in either the active permission file or JS registry. It also validates exact source SHA-256, user approval provenance, source checks, and the active registry Git blob SHA.

No inference, SFT/LoRA, training, or model-weight changes were run.


### CI validation confirmation
GitHub Actions [#52595933708](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52595933708) passed on 29 December 2026. All 8 permission tests passed and the repository validator confirmed 19 active permission records, 19 matching source-registry records, and 1 blocked rights-conflict exclusion. The blocked Choshen Mishpat source is absent from both active runtime files. The active permission rows all reference registry blob `12cdc767106b35a16bf5aa92e34afe96bb4acf69`.
