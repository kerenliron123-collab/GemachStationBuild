# Kaggle free GPU bridge — Torah Lab

Date: 29 December 2026

## Purpose

Use the user's Kaggle free notebook GPU quota for a short hardware preflight without a ChatGPT plan upgrade, a custom MCP connector, or paid Hugging Face Jobs.

## Authentication

GitHub Actions receives the Kaggle personal API token only as the repository secret KAGGLE_API_TOKEN. The workflow exports it as an environment variable for the Kaggle CLI. The secret is never printed, written into the repository, embedded in the notebook, or uploaded as an artifact.

Kaggle CLI 2.2.6 supports KAGGLE_API_TOKEN as a non-interactive authentication source. The CLI resolves the account name and caches it in ~/.kaggle/access_token_cache.json; the preparation script reads only the username field and never prints or copies the credential.

## GPU probe

A private Kaggle Notebook is created as torah-lab-gpu-preflight with:
- enable_gpu=true
- machine_shape=NvidiaTeslaT4 (Kaggle's T4x2 backend identifier)
- private visibility
- 600-second kernel timeout

The notebook checks CUDA, GPU count and identity, compute capability, free/total VRAM, and a tiny matrix multiplication. It does not download DictaLM or load any model weights, training data, or user corpus.

The workflow downloads gpu-preflight.json and uploads only that non-sensitive report as a 14-day GitHub Actions artifact.

## Safety boundaries

- This is a short free-tier GPU probe, not LoRA/SFT training.
- It consumes a small amount of the user's Kaggle free GPU quota, but does not intentionally request paid compute or an external paid service.
- A successful probe does not open project_training_run_authorized or blind_quality_gate_passed.
- Do not start training until the blind quality gate and separate project authorization pass.
- No changes to main, production, or base model weights.

## Current status

The workflow is committed to torah-lab-stage-c. Credential and physical GPU checks are pending the Actions run triggered by the commit. A KAGGLE_API_TOKEN GitHub Secret was reported by the user as configured, but secret values cannot be inspected through the repository connector.


## First authentication attempt

GitHub confirmed the KAGGLE_API_TOKEN secret was present, but Kaggle CLI authentication command returned exit code 1. The first run did not create or submit a kernel and did not allocate a GPU. The workflow now reports token type (not value) and a redacted CLI diagnostic for the next attempt.


## Result of Kaggle authentication diagnostic — 29 December 2026

Workflow run 52399120100 failed before creating or submitting a Kaggle kernel. GitHub Actions confirmed the KAGGLE_API_TOKEN secret exists and is masked. The format probe identified its value as JSON credentials content (a kaggle.json document), not a raw KGAT_... personal access token.

This does not prove the username/key inside the JSON are invalid. The CLI auth probe exited non-zero, but the redacted diagnostic step itself failed because the shell here-document was indented incorrectly and RUNNER_TEMP interpolations were escaped literally. No usable Kaggle API error message was captured.

Next: parse the existing JSON only on the runner, use Kaggle CLI's supported credential file mechanism with restrictive permissions, remove the temporary file after use, correct shell interpolation, and rerun only the read-only kaggle kernels list authentication test before creating or running a private kernel.

No kernel was created, no GPU was allocated, no free GPU quota was consumed, no DictaLM weights were loaded, no training was started, and no model weights changed.


## Latest Kaggle preflight attempt — run 4

Run 52399346620 failed at Kaggle authentication before kernel creation. The GitHub Actions secret was present and masked; its format probe again identified JSON credentials content, not a raw KGAT_ token. No evidence yet establishes whether the username/key inside the JSON are valid, because diagnostic output itself did not complete.

The failure still points to two workflow implementation defects: the Python here-document terminator is not aligned correctly, and RUNNER_TEMP references in the authentication step contain literal escaping. The next safe attempt should parse the JSON only inside the runner, write a temporary $HOME/.kaggle/kaggle.json with mode 600, run the read-only kaggle kernels list, and remove the credential file in an always() cleanup step.

No private kernel was created, no GPU was allocated, no Kaggle GPU quota was consumed, no DictaLM model/data were loaded, and no training or weight changes occurred.
