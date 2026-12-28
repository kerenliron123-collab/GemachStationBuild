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
