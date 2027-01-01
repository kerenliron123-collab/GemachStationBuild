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


## Completed artifact build and trainer preflight (2027-01-01)

### Immutable mixed dataset artifact
- Build workflow run: `53130275781` — success.
- Artifact ID: `18398241759`.
- Artifact name: `tanach-plus-nli-slavuta-bm27a1-sft-preflight-20270101`.
- Artifact ZIP SHA-256: `9cd7123ddb13632066eb1e5bca434a25a16e1e8946da2f4e23060a8351b8ceab`.
- Artifact size: 9,856,511 bytes.
- Manifest SHA-256: `4d4ac55ad7ea6659e5f6494cb4d53ff600916f1f10b835555d59a0166aeaf46f`.
- The artifact was downloaded independently and inspected. The first 33,144 Tanach Train rows are byte-for-byte identical to the canonical Train file; exactly one 125-character NLI row is appended.
- Final split counts: Train 33,145; Validation 6,630; public non-blind Test 5,300.
- Validation raw SHA-256 remains the canonical value `97116316fe8a507465463777f45f8160a2a04296215f8498979209000443d70c`.
- Test raw SHA-256 remains the canonical value `d4509df8bd777c7c40a43de17a7222cfa7f42908123ca7ac3d08a732ad1bb4ed`. Test text and provenance content were not parsed; only raw hashes were checked.
- Tanach train/validation provenance and the additional NLI provenance were both verified. Attribution includes `מאוסף הספרייה הלאומית`.
- Artifact registration: `NLI_MIXED_SFT_DATASET_ARTIFACT_REGISTRATION_2027-01-01.json`.

### DictaLM trainer preflight integration
- Added exact, pinned mixed-dataset validation to `lab/sentence_learning/train_dictalm_lora.py`.
- The new preflight verifies the artifact registration, manifest hash, all split/provenance file hashes, source-group separation, split-domain allocation, exact NLI transcription/prompt, approval record and attribution.
- The preflight accepts this mixed dataset for integrity checking only. The existing training execution authorization remains pinned to the canonical Tanach-only artifact. `run_lora_training` continues to reject a mixed dataset under the current Tanach-only execution authorization.
- Unit test added proving the mixed dataset cannot be promoted to execution by the existing Tanach-only authorization record.

### Final CI evidence
- Mixed artifact build and validation: run `53130275781` — success.
- Mixed dataset DictaLM preflight: run `53130707722` — success.
- SFT trainer authorization and canonical artifact regression validation: run `53130667034` — success.
- Full sentence-learning lab validation: run `53130667106` — success.
- The latest research branch head at handoff was `7996f4841ef966a07ee759689dc0255c60ec991d`.
- Main remained unchanged at `923a3c9cbe4977592d7e7a2c5764beaf4c69b002`.

### Remaining blocker
- The independent blind quality gate is still false. The prior scorecard lower 95% confidence bound was negative (`-0.05`), so it does not meet the required positive lower bound.
- No SFT/LoRA run was launched; `training_started=false`; `model_weights_changed=false`.
- The new NLI item is one exact passage for source-memory/fidelity validation, not a broad Gemara training corpus. No further Bavli/Slavuta source is authorized.
