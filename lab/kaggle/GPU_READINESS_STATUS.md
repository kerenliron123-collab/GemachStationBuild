# GPU readiness — branch report

Date: 29 December 2026

## Scope and safety

This branch is isolated from `main` and `torah-lab-stage-c`. The work here is limited to checking external accelerator access and a hardware-only smoke test. No model, model weights, Torah training corpus, blind-evaluation set, SFT job, or LoRA job is used or started.

## Base

- Base branch: `torah-lab-stage-c`
- Base commit at branch creation: `1fabcfad056058cccf3d2219d74f1be2ad487608`
- Work branch: `torah-gpu-readiness`

## Original blocker confirmed from GitHub Actions logs

Prior run: [Kaggle GPU preflight run 4](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52399346620), 28 December 2026.

The run failed before preparing or submitting a Kaggle kernel. The log establishes:

1. The GitHub secret `KAGGLE_API_TOKEN` was present.
2. Its value was JSON credentials content, not a raw `KGAT_` personal access token.
3. The old workflow tried to authenticate by treating that JSON as a token.
4. The diagnostic step had a malformed here-document and literal escaped `${RUNNER_TEMP}` path expressions; it therefore failed to capture the underlying Kaggle CLI diagnostic.

No Kaggle kernel was created, no GPU was allocated, and no GPU quota was consumed in that run. This was an authentication/runner configuration failure, not evidence of GPU scarcity or a Kaggle queue shortage.

## Corrections made on this branch

- The workflow now parses a JSON credential object only inside the ephemeral GitHub runner, writes it to a temporary `KAGGLE_CONFIG_DIR/kaggle.json` with mode `0600`, and suppresses credential values. A raw `KGAT_` token remains supported.
- The workflow confirms authentication with a read-only `kaggle kernels list` request before attempting any kernel creation.
- The queue guard now inspects only existing project GPU-preflight kernels. It no longer invents a status lookup for a kernel that has never been created, and unrelated notebooks owned by the same account do not block this probe.
- The notebook now records actual CUDA allocation and reservation in addition to the device name, CUDA availability, VRAM, and a small CUDA matrix multiplication result.
- The runner checks quota before submission, uses a private Kaggle notebook with `NvidiaTeslaT4` / GPU T4 ×2, has a 600-second kernel timeout, and uploads only the hardware report.

## Current verification status

- YAML/configuration patch: committed on this branch.
- Notebook memory-allocation smoke-test patch: committed on this branch.
- Kaggle authentication after correction: pending execution.
- GPU reservation and runtime visibility: not yet proven.
- CUDA execution and VRAM allocation: not yet proven.
- Hardware type and exact available memory: pending the GPU report artifact.

Do not describe GPU readiness as passed until the report shows `gpu_preflight_passed`, CUDA is available, at least one device is detected, a non-zero CUDA memory allocation is recorded, and the matrix operation succeeds.

## What remains before controlled model training

1. Complete this hardware-only preflight and preserve its report.
2. Complete the separate DictaLM software/API environment preflight.
3. Keep source/training permissions and the blind-quality gate independent; GPU access does not approve any source, unlock the blind set, or authorize training.
4. Only after all independent gates are passed may a separately authorized controlled training run be considered.

## Changes

- Notebook memory allocation report and assertions: commit `754fa0da9e01ec6ee38eba1f927b663573d0b674`.
- Authentication path, queue guard, and GPU-branch workflow trigger: commit `40c94ff0eb46874da50257e767615dc904d19812`.
