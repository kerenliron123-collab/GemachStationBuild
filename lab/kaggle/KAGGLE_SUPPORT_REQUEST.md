# Kaggle Support Request — GPU T4x2 request receives CPU runtime

**Suggested category:** Kaggle Contact → Notebooks → “I’m having notebook connection issues” (or “I found an issue with the website” if the notebook category does not provide a usable contact form).

**Subject:** GPU T4x2 selected and requested through the API, but Kaggle repeatedly provisions a CPU-only runtime

Hello Kaggle Support,

I need help diagnosing a Kaggle Notebook accelerator allocation problem on my account.

**Notebook:** https://www.kaggle.com/code/kerenavigdor/torah-lab-gpu-preflight-fresh

The notebook editor shows **GPU T4 x2** selected. The saved notebook metadata and the Kaggle API request both specify:
- `enable_gpu=true`
- `machine_shape=NvidiaTeslaT4` (the Kaggle CLI accelerator identifier used for T4 x2)
- The request was also tested with the official GPU image `gcr.io/kaggle-gpu-images/python` and `docker_image_pinning_type=latest`.

Before the previous test, a read-only quota check on 29 December 2026 reported 30.00 GPU hours remaining out of 30.00 and 0.00 hours used. The account owner has since confirmed that Kaggle phone/SMS verification was completed on 30 December 2026.

**Account verification:** The account owner has now confirmed that Kaggle phone/SMS verification is complete. Please do not treat missing phone verification as the outstanding cause.

**Reproducible result:** GitHub Actions run 52624749481 submitted Kaggle kernel version 14 successfully. Kaggle accepted the request and the session transitioned from QUEUED to RUNNING, but the runtime then failed the hardware preflight. The runtime reported:
- `KAGGLE_DOCKER_IMAGE=gcr.io/kaggle-images/python@sha256:7de5e1496c568335455c8bb1f86f5c36f0591e87e92e9aa9f0eefcd07f227c66` (CPU image)
- PyTorch `2.11.0+cpu`
- `torch.version.cuda=null`
- `torch.cuda.is_available()=false`
- No NVIDIA device nodes; `nvidia-smi` was not found; GPU device count was 0.

A read-only pull after the run again showed the CPU image in the persisted metadata, even though the push request explicitly supplied the GPU image. The same notebook and accelerator identifier were used throughout. No model weights or datasets were loaded, and no training was started.

**Could you please investigate:**
1. Is this account currently eligible and enabled for GPU accelerators, including T4 x2?
2. Why does a request for `NvidiaTeslaT4` transition to RUNNING but provision the CPU image and no NVIDIA devices?
3. Given that the account owner has completed Kaggle phone/SMS verification, is there any remaining account-side accelerator restriction or backend provisioning issue that would explain this CPU fallback?

I am not asking to bypass Kaggle's eligibility requirements. I would appreciate confirmation of the account's actual GPU eligibility and the supported steps to resolve the mismatch.

Thank you.

---

**Evidence**
- Kaggle notebook: https://www.kaggle.com/code/kerenavigdor/torah-lab-gpu-preflight-fresh
- GitHub Actions result: https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52624749481
- Research branch report: https://github.com/kerenliron123-collab/GemachStationBuild/blob/torah-gpu-readiness/lab/kaggle/GPU_READINESS_STATUS.md

**Privacy note:** Do not include Kaggle API keys, tokens, passwords, phone numbers, or private account credentials in the request. The notebook URL and public run log are sufficient starting evidence.
