# Kaggle GPU blocker diagnosis — 29 December 2026

## Executive finding

The Kaggle authentication problem is resolved. The remaining failure is not a local CLI flag typo: Kaggle accepts and stores the requested accelerator metadata, but the saved kernel version is associated with a CPU Docker image and its run ends in ERROR. No GPU device or CUDA runtime has been verified.

Do not submit another GPU run until the notebook UI has been checked and the provider-side configuration mismatch is resolved.

## Evidence checked

### Read-only session inspection

GitHub Actions run [52472866255](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52472866255) completed successfully. Its logs establish:

- Kaggle JSON credentials were loaded from a temporary directory with restrictive permissions.
- `kaggle kernels list --mine` succeeded, confirming API authentication.
- Both known probe kernels returned `KernelWorkerStatus.ERROR`; neither was RUNNING or QUEUED at inspection time.
- `kaggle kernels pull --metadata` retrieved the saved kernel metadata for `kerenavigdor/torah-lab-gpu-preflight-gpu-image`.
- Saved metadata reports `enable_gpu=true` and `machine_shape=NvidiaTeslaT4`, but `docker_image` is `gcr.io/kaggle-images/python@sha256:7de5...` (CPU image), not the GPU image.
- The pulled notebook contains no explicit accelerator metadata fields (`accelerator`, `isGpuEnabled`, `gpuType`, `machineShape`).
- The read-only workflow made no push, run, stop, or edit request.

Earlier hardware probes (#28–#31) independently reported CPU-only PyTorch, CUDA unavailable, zero GPU devices, and no `nvidia-smi`. The evidence is consistent: the API metadata says GPU requested, but the execution image is CPU.

### What is ruled out

- **Credential failure:** ruled out by successful read-only API authentication.
- **Wrong accelerator identifier:** not supported by the evidence. Kaggle's current CLI reference identifies `NvidiaTeslaT4` as the T4 ×2 accelerator.
- **A still-running previous session:** ruled out at the time of run #52472866255; both known kernels were ERROR.
- **A proven GPU allocation:** not present. `enable_gpu=true` and `machine_shape=NvidiaTeslaT4` are request/configuration metadata, not proof of a physical GPU.

## Current best diagnosis

The remaining issue is on the Kaggle notebook configuration/provisioning side, or in the difference between the notebook's saved version and the interactive UI draft. Kaggle's CLI reference explicitly warns that a push can be accepted while the server determines which session actually runs. A Kaggle CLI maintainer discussion further explains that selecting an accelerator in the notebook editor changes the interactive draft until a new version is committed.

Sources:
- Kaggle CLI kernels reference: https://github.com/Kaggle/kaggle-cli/blob/main/skills/references/kernels.md
- Kaggle CLI kernels documentation: https://github.com/Kaggle/kaggle-cli/blob/main/docs/kernels.md
- Kaggle CLI issue #1196 (Kaggle Kernels team confirmation of T4 ×2 identifier and Save Version behavior): https://github.com/Kaggle/kaggle-cli/issues/1196

## Required manual check — before any new GPU submission

Open the private notebook `torah-lab-gpu-preflight-gpu-image` in Kaggle's Notebook Editor and inspect:

1. Notebook settings / Accelerator: verify that **GPU T4 ×2** is selected (not None/CPU).
2. Environment: verify the current/latest environment is selected; do not pin an old CPU image.
3. Save a new version through the UI so the accelerator selection is committed, without running it if the UI offers a save-only option.
4. Re-open the saved notebook settings and confirm the GPU selection persisted.

If the UI does not offer GPU T4 ×2, or it reverts to CPU after saving, stop and contact Kaggle support with the evidence above. Do not try repeated API pushes.

If the UI shows GPU T4 ×2 saved, only then perform one short GPU-only preflight. The pass criteria are: CUDA available, at least one NVIDIA device, device identity reported, VRAM reported, and a tiny CUDA matrix operation succeeds. Do not load DictaLM, training data, or user corpus.

## Safety and project gates

- No model weights loaded or changed.
- No training started.
- No user corpus or training data loaded.
- No further GPU quota consumed by this read-only inspection.
- `gpu_training_ready=false` remains unchanged.
- `project_training_run_authorized=false` remains unchanged.
- `blind_quality_gate_passed=false` remains unchanged.

This is a blocker-resolution diagnostic only. It does not grant source permissions or authorize SFT/LoRA.

## Follow-up correction — fresh runtime path (29 December 2026)

The prior saved kernel is not reused. A separate research branch creates a fresh kernel slug, strips explicit Docker-image override/pinning fields, and uses the documented `--accelerator NvidiaTeslaT4` flag. The GPU preflight now also requires ≥8 GiB free on device 0 and a successful `nvidia-smi` check. See `lab/blocker_resolution/GPU_ALLOCATION_FIX_2026-12-29.md`. Hardware confirmation remains pending until the new run produces the machine-readable CUDA report.
