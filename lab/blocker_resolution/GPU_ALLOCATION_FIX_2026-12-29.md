# GPU allocation fix — 29 December 2026

## Previous diagnosis

The read-only Kaggle inspection established that API authentication succeeds, but the existing saved probe kernel `kerenavigdor/torah-lab-gpu-preflight-gpu-image` was bound to a CPU Docker image even though its saved metadata requested `enable_gpu=true` and `machine_shape=NvidiaTeslaT4`. Its prior execution was not proof of GPU allocation.

## Engineering correction on this branch

The new branch `torah-lab-gpu-allocation-20261229` isolates a fresh Kaggle kernel slug so the old saved CPU-image association cannot be reused:

- New private kernel: `torah-lab-gpu-preflight-clean-runtime-20261229`.
- Use only the supported accelerator metadata `enable_gpu=true` and `machine_shape=NvidiaTeslaT4`.
- Do not send `docker_image`, `docker_image_pinning_type`, or an old notebook `dockerImageVersionId`.
- Submit with the explicit CLI flag `--accelerator NvidiaTeslaT4`.
- The notebook must prove CUDA is available, `nvidia-smi` sees a device, device 0 has at least 8 GiB free VRAM, and CUDA matrix multiplication succeeds.
- The notebook loads no DictaLM weights, dataset, user corpus, or training material.

This follows Kaggle's current CLI metadata reference and its explicit `--accelerator` option. The current CLI documentation lists `NvidiaTeslaT4` for GPU T4 ×2 and warns that a successful push alone does not prove which runtime was actually provisioned.

## Execution gates

A successful GitHub Actions run alone is insufficient. The uploaded hardware report must have `status=gpu_preflight_passed`, CUDA available, a positive GPU count, an NVIDIA device report, at least 8 GiB free on device 0, and a successful CUDA matrix operation.

Even after this hardware gate passes, project SFT/LoRA remains blocked until the separate blind-quality gate and all source/authorization requirements pass. This probe is not an instruction to start training.

## State at branch creation

- Kaggle API authentication: verified previously.
- Old probe kernel: CPU image / ERROR; superseded, not reused.
- Fresh-runtime GPU probe: pending Actions execution.
- CUDA allocation: not yet verified.
- SFT/LoRA training: not started.
- Base-model and adapter weights: unchanged.
- `main`, production, and deployment: untouched.

## First clean-runtime CI attempt

GitHub Actions run [#52615786977](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52615786977) stopped safely in the local kernel-preparation step. Kaggle authentication succeeded; the local validator still contained an outdated assertion requiring `docker_image_pinning_type=latest`, which contradicted the new no-pin strategy. The run did not submit a kernel, allocate/consume GPU quota, or load model/data. The stale assertion has been corrected to reject the presence of that field.

## Second clean-runtime attempt — kernel slug mismatch

Run [#52615965106](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52615965106) passed credential setup, local metadata validation, GPU quota verification, and the read-only checks of existing Kaggle sessions. Kaggle accepted the push and returned a notebook URL whose slug was generated from the title, but the workflow queried a different slug because the date format differed (`2026-12-29` versus `20261229`). The status request was denied for that mismatched reference, so no CUDA report was produced and GPU allocation remains unverified.

The preparation script now derives/validates that the kernel ID exactly matches Kaggle's title-derived slug and uses `torah-lab-gpu-preflight-clean-runtime-2026-12-29`, the same slug returned by Kaggle's push response. The next run first checks the already-created private notebook through the owned-kernel list before any new submission.

## Fresh notebook isolation — avoid persisted CPU image

The latest completed probe [#52616106997](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52616106997) resolved the title/slug issue and ran on Kaggle, but its runtime report still identified `gcr.io/kaggle-images/python@sha256:...` and PyTorch `2.11.0+cpu`, with no NVIDIA device nodes, no `nvidia-smi`, `torch.cuda.is_available()=false`, and zero CUDA devices. Thus the existing kernel's saved runtime association remained CPU even after removing Docker image fields from the pushed metadata.

To avoid reusing that saved association, the next preflight creates an entirely new private Kaggle kernel slug, `torah-lab-gpu-provisioning-probe-2026-12-29`, under a title that resolves to the same slug. The report gate now explicitly requires Kaggle's GPU Docker image in addition to visible NVIDIA hardware, CUDA, >=8 GiB free VRAM and a working CUDA operation. This is still a hardware-only probe; no model/data are loaded and no training starts.

## Kaggle backend metadata readback — latest-image setting required

Read-only workflow [#52616756934](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52616756934) successfully pulled the first version of the new kernel. The saved server metadata confirms `enable_gpu=true` and `machine_shape=NvidiaTeslaT4`, but Kaggle populated `docker_image` with the CPU image `gcr.io/kaggle-images/python@sha256:7de5...` and returned `docker_image_pinning_type=null`. The notebook metadata itself had no `dockerImageVersionId`.

The correction now follows Kaggle Kernels team guidance: omit `docker_image`, but set `docker_image_pinning_type="latest"` so the platform selects the latest runtime compatible with the requested accelerator. The prior change had removed both fields, leaving the backend to persist its default CPU image. The workflow's local and remote checks now require the `latest` setting, while the runtime report separately requires the actual GPU image, CUDA, visible NVIDIA devices, at least 8 GiB free VRAM and a successful CUDA operation.

The hardware request still has not been proven: the previous fresh-kernel run used CPU PyTorch 2.11.0+cpu, had no `/dev/nvidia*` devices, `nvidia-smi` was absent, and CUDA device count was zero. No model/data were loaded and training remains stopped.

## Local validator contradiction corrected

Run [#52617055524](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52617055524) stopped safely during local preparation, before submitting to Kaggle. A leftover guard still rejected the presence of `docker_image_pinning_type` even when set to `latest`. That contradictory guard has been removed; the positive requirement for `docker_image_pinning_type=latest` and the prohibition on an explicit `docker_image` remain.

## Final verification and handoff — 29 December 2026

### Confirmed
- The research branch is `torah-lab-gpu-allocation-20261229`; production and `main` were not changed.
- The Kaggle CLI push path authenticates and accepts the private kernel version, and its request is submitted with `--accelerator NvidiaTeslaT4`.
- The preflight also supplies `enable_gpu=true`, `machine_shape=NvidiaTeslaT4`, no explicit `docker_image`, and `docker_image_pinning_type=latest`.
- Read-only Kaggle metadata pull after the latest version still returns `enable_gpu=true` and `machine_shape=NvidiaTeslaT4`, but `docker_image` is the CPU image `gcr.io/kaggle-images/python@sha256:7de5...` and `docker_image_pinning_type=null`.
- The executed notebook consequently reports no `/dev/nvidia*` device, `nvidia-smi` missing, PyTorch `2.11.0+cpu`, `cuda_available=false`, and zero CUDA devices. The GPU smoke operation did not pass.
- The last read-only quota check showed 30.00 GPU hours remaining and 0.00 hours used. The runs fell back to CPU, so this was not quota depletion.

### Key runs
- GPU preflight v3: [#52617210637](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52617210637) — push accepted, execution failed the real hardware gate because Kaggle provisioned CPU.
- Read-only metadata readback after v3: [#52617523498](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52617523498) — completed successfully and confirmed the server-side metadata above.
- The CLI implementation was inspected in Kaggle/kaggle-cli: `kernels_push` assigns `docker_image_pinning_type` and `machine_shape` to the save request. Therefore this branch's local preparation is not silently omitting the requested accelerator fields; the discrepancy occurs after the request reaches Kaggle.

### Current disposition
**GPU allocation is not verified and must remain an open blocker.** Do not start SFT/LoRA training or load the model/dataset on this path. The hardware probe deliberately did not load weights or user data and did not alter any model weights.

### Required next action
The remaining supported diagnostic is to open the private notebook in Kaggle's web editor, explicitly select **Settings → Accelerator → GPU T4 ×2**, then use **Save Version / Save & Run All** so the interactive session applies the accelerator. Kaggle's CLI maintainers note that changing the accelerator in the editor only updates the draft until a version is saved. In that session, run the existing hardware preflight and require all of the following before considering the blocker closed: GPU image `kaggle-gpu-images/python`, `nvidia-smi` sees the T4 devices, `torch.cuda.is_available()` is true, at least 8 GiB free VRAM on device 0, and a successful CUDA matrix multiplication. If the interactive UI also provisions CPU, the account/session allocation needs Kaggle-side support; the repeated CLI push path should not be retried blindly.

Notebook: https://www.kaggle.com/code/kerenavigdor/torah-lab-gpu-provisioning-probe-2026-12-29
