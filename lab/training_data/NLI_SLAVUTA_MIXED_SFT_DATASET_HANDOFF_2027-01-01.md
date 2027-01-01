# NLI Slavuta mixed SFT dataset — handoff (2027-01-01)

## Scope
- Research branch only: `torah-ws1-sft-format-20261231`.
- Approved added source: `nli-slavuta-bava-metzia-27a1-1808-1813`, National Library of Israel catalog item `NNL_ALEPH990012632140205171`, canvas `FL128443865`.
- Exactly one 125-character passage is prepared for the `train` split. No other Bavli/Slavuta source is included.
- The canonical Tanach.us artifact remains immutable; the new bundle has a distinct dataset mode and parent-artifact pin.

## Dataset construction controls
- Existing Tanach train rows are copied unchanged; one NLI row is appended.
- Validation is copied byte-for-byte.
- Public non-blind Test and its provenance are copied byte-for-byte and checked by raw SHA-256 only; the Test examples are not parsed.
- The existing Tanach train/validation provenance remains intact and is independently revalidated.
- The NLI example has a separate provenance record with catalog, canvas, image, transcription, comparison, rights and attribution hashes/fields.
- Attribution added: `מאוסף הספרייה הלאומית`.
- The separate blind holdout is not accessed.

## Execution state
- `project_training_run_authorized=false`
- `blind_quality_gate_passed=false`
- `training_execution_eligible_now=false`
- `training_started=false`
- `model_weights_changed=false`
- This is dataset preparation only; it does not authorize or launch SFT/LoRA.

## Code and CI
- Builder: `lab/training_data/build_nli_slavuta_mixed_sft_dataset.py`
- Tests: `lab/training_data/test_build_nli_slavuta_mixed_sft_dataset.py`
- Workflow: `.github/workflows/nli-slavuta-mixed-sft-dataset.yml`
- Initial workflow run `53130112242`: all 6 focused tests passed; cross-run canonical-artifact download failed because the workflow expressions contained an unnecessary escape. The workflow expressions were corrected in commit `92acad76c201837ef381d8de2651a35c85f09afa`. A fresh build/validation run is still required before claiming a dataset artifact was created.

## Non-authorized actions
No main-branch updates, production changes, merges, SFT/LoRA runs, or weight updates are authorized or performed.
