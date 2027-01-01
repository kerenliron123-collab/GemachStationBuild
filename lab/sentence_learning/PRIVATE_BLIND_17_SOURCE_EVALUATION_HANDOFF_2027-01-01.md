# Private blind-evaluation preparation — 17 approved source pairs (2027-01-01)

## Current state
- Research branch only: `torah-ws1-sft-format-20261231`.
- Private inference workflow run: `53131907188`.
- Run URL: https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53131907188
- Last observed state at handoff: `in_progress`, compiling the pinned CPU `llama-server`. The 17 source pairs have not yet been reported as complete.
- All permission validation stages passed before the CPU build began.

## Strict source scope
- Exactly 17 records are selected from `blind_evaluation_source_permissions.json`.
- Every selected source also has an independent `read_only_exact_source_retrieval` permission and exact source-hash match in `runtime_memory_permissions.jsonl`.
- The three runtime-only records without blind permission are excluded.
- The NLI Slavuta Bavli 27a:1 source is not part of these 17; it remains training-only and is not blind-evaluation-authorized.
- Source passage lengths: 65–468 characters.

## Model/runtime pins
- DictaLM GGUF repository: `Aminadaven/DictaLM-3.0-1.7B-Instruct-GGUF`.
- GGUF revision: `4ca7bec6f23931e1eb739d972ececb73439182b6`.
- File: `dictalm-1.7b-q4km.gguf`, expected size 1,107,405,376 bytes.
- llama.cpp revision: `70138320ccbce7c21f6a59cb34c2d01f786dbbbe`.
- Local CPU endpoint only; no external inference endpoint, no GPU claim.

## Confidentiality controls
- Added `encrypt_blind_run_report.py` and tests. The raw paired report is encrypted with the owner-only `TORAH_BLIND_MAPPING_PASSPHRASE`, then authenticated by round-trip decryption and SHA-256.
- The workflow is designed to upload only the encrypted run report and non-sensitive aggregate counts.
- It removes plaintext report, progress report, local memory databases and server log before artifact upload.
- The reviewer page and owner mapping will not be generated until at least 20 complete, uniquely authorized source pairs are available.
- Reviewer page and owner mapping must use separate passphrases and remain separately encrypted.
- Secret-presence preflight passed in run `53131352975`: both secrets were present, distinct and at least 20 characters; values were not logged.

## Quality / execution boundaries
- These are inference-only paired outputs, not human ratings and not a quality result.
- Minimum quality-gate sample remains 20 complete paired sources; the 95% confidence lower bound must be strictly positive.
- Independent human reviewer process still needs to be completed and documented.
- No SFT/LoRA run launched; no model weights changed.
- No source outside the 17 separately approved entries is included.
- No changes to `main`, production or merge.

## Relevant code
- `.github/workflows/private-blind-17-pairs.yml`
- `lab/sentence_learning/encrypt_blind_run_report.py`
- `lab/sentence_learning/test_encrypt_blind_run_report.py`
- `lab/sentence_learning/run_multi_source_memory_experiment.py`
- `lab/sentence_learning/prepare_blind_review.py`
- `lab/sentence_learning/prepare_private_blind_page.py`

## Next verified step
Wait only for the current Actions run result. If all 17 pairs complete, retain the owner-encrypted artifact and add only separately verified and separately authorized sources to reach 20. Do not create the reviewer-facing packet before the minimum 20-source gate is met.
