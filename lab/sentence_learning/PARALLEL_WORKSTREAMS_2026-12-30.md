# Parallel workstreams and verified status — 30 December 2026

Repository: `kerenliron123-collab/GemachStationBuild`
Scope: research branches only. No merge to main and no production-code change authorized by this coordination note.

## Verified snapshot

- `torah-lab-stage-c`: `1195a3085685682f894152191ca2d813678689ff`.
- Private blind evaluation branch: 8 split-clean, separately permissioned sources out of 20 required; 12 more needed. Fourteen older approvals are blocked by split overlap. Thirteen candidate sources remain pending. Private blind CI Run #88 (52821758359) passed 40/40 tests; `evaluation_gate_passed=false`.
- Training-rights branch: 15 active source decisions, 15 pending, 0 training-authorized (CI Run #14, 52817433236). Exact-source preservation permission is not training permission.
- Tanach.us UXLC 2.6 build 27.7: publisher's written confirmation covers SFT, LoRA, model-weight updates and model/weight distribution (including commercial use) subject to attribution, for the exact direct archive SHA-256 `423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3` only. The indexed snapshot contains 39 unmarked book XML files, 929 chapters and 23,213 verses; five DH-marked files are excluded. Historical Sefaria snapshots, fonts and website files are out of scope.
- A separate user instruction authorizes preparing and validating an SFT dataset from that exact Tanach.us snapshot only; it does not authorize a training run, LoRA run, or model-weight update. Reconcile any stale/conflicting status flags so dataset-preparation permission and training-execution permission remain separate. The blind quality gate remains mandatory before training.
- Kaggle hardware preflight passed on the exact existing Fresh notebook in Run #12 (52821161079): two NVIDIA Tesla T4 devices, PyTorch 2.11.0+cu130 / CUDA 13.0, memory allocation and compute verified, `gpu_preflight_passed`. Hardware report artifact: 18270023088. This is a hardware-only test, not a DictaLM environment preflight or training run.
- ASR pilot: 8,286 source rows scanned; 434 accepted; 694 audio chunks (2.2526 h). The 80-step CPU fine-tuning pilot reported WER/CER improvement from 79.6721%/32.7237% to 58.2295%/21.5056% on the same 73 clips, but that test set had already been inspected and transcript labels were not fully human-re-audited. Do not present it as confirmatory. Validation-locked Gimmel alone improved WER 79.6721% to 75.8033% while CER worsened 32.7237% to 33.0666%; not approved for production.
- Editor retrieval integration is partial. The UI panels and selected exact retrieval path were checked, but full end-to-end proof for both Tanach and the additional approved-source panel (including exact copy and no document mutation) remains open.

## Parallel branches created

| Workstream | Branch | Exact starting commit | Base |
|---|---|---|---|
| 1 — authorized Tanach corpus | `torah-ws1-training-corpus-20261230` | `aeda83a684ae3ad5071d18e423a598c6ace165ed` | `torah-training-rights` |
| 2 — blind evaluation | `torah-ws2-blind-evaluation-20261230` | `4b1f20749fa7626a7de9070e3a9e21636bf51d8c` | `torah-blind-evaluation` |
| 3 — GPU / runtime preflight | `torah-ws3-gpu-runtime-20261230` | `140d3e9259974162be5d73a4fdc2a0be151faa52` | `torah-gpu-readiness` |
| 4 — ASR / editor quality | `torah-ws4-asr-editor-quality-20261230` | `1195a3085685682f894152191ca2d813678689ff` | `torah-lab-stage-c` |

Each branch is isolated. Workstreams must not merge one another or update `main`. Cherry-pick only reviewed commits after the relevant gate passes; do not merge entire divergent branches.

## Workstream boundaries and exit criteria

### 1. Authorized Tanach training-corpus preparation
- Work only from the exact direct Tanach.us UXLC 2.6 build 27.7 snapshot/hash above.
- Resolve the dataset-preparation status-flag discrepancy without broadening permission.
- Build and validate a dataset from the 39 unmarked book XML files only; exclude five DH files, fonts, site assets, and historic Sefaria versions.
- Preserve exact Hebrew/XML, Ketiv/Keri distinctions, source IDs, verse hashes, attribution and provenance. Create explicit train/validation splits and prove no overlap with the blind holdout.
- Produce a reproducible dataset manifest, quality report and artifact. Do not run SFT/LoRA, change weights, or authorize training.

### 2. Blind evaluation source closure
- Start from 8/20 split-clean permitted sources; target 20/20.
- Audit the 13 pending candidates for exact source, edition, source authority, scan/page alignment, text hash and independent split status.
- Keep source preservation, private blind permission, runtime retrieval and training permission as separate scopes.
- Do not open/download the answer key, generate a new packet, run inference or score until the 20-source gate and its exact permission/split checks pass.
- Leave unresolved candidates pending; do not infer approval from scan evidence or another permission type.

### 3. GPU / DictaLM runtime readiness
- Treat Kaggle Fresh T4 x2 hardware as verified by Run #12. Do not repeat the GPU smoke test.
- Run only a software/environment preflight for the pinned DictaLM/LoRA toolchain, package compatibility, model loading feasibility and disk/VRAM sizing, without loading training data or starting optimization.
- Record a reproducible environment manifest and an explicit go/no-go for a later authorized run.
- No training, dataset access, weight update, purchase, account creation or extra paid compute.

### 4. ASR and editor quality
- Audit current GigaAM-He + CTC + Gimmel pipeline and baseline; use the selected `hebrew-gimmel-model`, do not reopen model selection.
- Select decoder thresholds/configuration on validation only. Build a fresh recording-disjoint, independently human-checked audio test before confirmatory claims.
- Compare identical audio IDs, WER and CER, subgroup results and latency. No test-set tuning.
- Run end-to-end editor checks for source search, exact display/copy, missing-source behavior and no unintended document changes.
- No production activation, model-weight update or use of blind text answer material.

## Coordination rule

Each workstream reports: files/commits changed, tests and artifacts, verified results, unresolved blockers, and exact next step. Any change affecting another workstream must be documented and reviewed before cherry-picking. Main/production remains untouched unless the user separately authorizes a specific change.


## Live orchestration checkpoint — 30 December 2026, 20:20 UTC

This is the current coordinator snapshot; each workstream remains on its own research branch. The branch heads below are the latest heads verified while preparing this update. `main` remains unchanged.

### Current branch heads

| Workstream | Branch | HEAD |
|---|---|---|
| WS1 — Tanach authorized corpus | `torah-ws1-training-corpus-20261230` | `0d323abfef4786c16b67143282b36a3d0f28b752` |
| WS2 — blind evaluation | `torah-ws2-blind-evaluation-20261230` | `c00f18c05d79ce8807bb562d2ed428f4e242f482` |
| WS3 — GPU/runtime | `torah-ws3-gpu-runtime-20261230` | `24e4d380e3f06eee4dc655136e0d0e042199da49` |
| WS4 — ASR/editor | `torah-ws4-asr-editor-quality-20261230` | `2325443dcd4a7ce8a1a4a9899d2de6ed2520d763` |
| Coordination source | `torah-lab-stage-c` | `86aff0a17ea8ab5d71e2fdf972f0c7988d481906` |
| Production reference only | `main` | `87ade0f988e725881e3b2f0e16c33061d462707e` |

### WS1 — corpus preparation: PASS, reproducible twice

- Runs [52825229528](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825229528) and [52825568839](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825568839) both succeeded.
- 45,074 examples: 38,444 Train and 6,630 Validation, from 22,537 verses. Both builds reproduced identical inner data/provenance/manifest/audit/attribution files.
- Four separately authorized blind references were reserved; 24 chapter groups, 111 XML target hashes and 676 source verses were excluded from Train/Validation. No Test partition was created and no blind content was opened.
- Scope is exact Tanach.us UXLC 2.6 build 27.7 archive SHA-256 `423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3` only; 39 unmarked XML book files included; five DH files excluded.
- Preparation is authorized; SFT/LoRA execution, Trainer/optimizer, adapter, checkpoint and weight changes remain disabled. The blind quality gate is not passed.

### WS2 — blind evaluation and split integrity: CI PASS, quality gate BLOCKED

- [Security CI run 52829490782](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52829490782) passed; [read-only Stage-C builder compatibility run 52831812500](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52831812500) passed.
- Compatibility artifact [18273894108](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52831812500/artifacts/18273894108) inspected the source branch only: decompressed builder 682 lines / 19 functions, source SHA-256 `8c959cd77896065bed16a17e001cb0c1f90b59a37d1bc177259d2498a894d0f7`. Its unit tests and 10 prototype tests passed.
- The Stage-C builder already has NFC+whitespace normalization, exact duplicate removal within each top-level domain, and union-find to keep linked source groups in one split. The WS2 prototype is more aggressive (NFKC, stripping Mark characters and punctuation/symbols, cross-domain grouping). Do not integrate it until false-positive/over-grouping risks are checked against representative authorized records.
- Gate remains `evaluation_gate_passed=false`: 8/20 separately authorized split-clean sources; 12 more required. Fourteen older permissions are blocked by split overlap; 13 candidates remain pending source/page/authority review. No answer key, packet, inference or scoring was accessed or produced.
- Global normalized audit still reports 18 collision pairs (10 Train/Validation, 7 Train/Blind, 1 Validation/Blind); eight excerpt IDs remain excluded from independent held-out excerpt metrics via sidecar.

### WS3 — hardware/API PASS; latest isolated T4x2 load run pending

- Hardware preflight [52821161079](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52821161079) passed on the exact existing private Kaggle notebook: two Tesla T4 devices, CUDA 13.0, memory allocation and compute verified. Do not repeat hardware preflight.
- DictaLM software/API/metadata preflight runs [52824771862](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52824771862) and [52825812142](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825812142) passed.
- Kaggle global `ListKernels` returns 403 to the project token; the workflow was corrected to check the exact previously verified kernel directly. Latest load-only workflow [52832050601](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52832050601) successfully passed access, quota, notebook preparation and submission; it was still waiting for Kaggle completion/report validation at this checkpoint. Do not mark model-load readiness PASS until the report confirms both cards, exact locked packages and all no-training guards.
- A prior kernel log check reported a successful two-T4 read-only load, with no datasets/blind data/training/weight changes; however the stop workflow failed on a Kaggle cancellation API 403 and the uploaded artifact did not contain the JSON model-load report. Treat that evidence as provisional until the current run's artifact passes.
- No project train/validation/blind data, answer key, Trainer, optimizer, adapter, forward/train step, checkpoint write or weight change is allowed.

### WS4 — automated quality gates PASS; confirmatory audio test still BLOCKED

- [ASR validation run 52832105074](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52832105074) passed with 55 tests and compileall.
- [Sentence-learning/permission checks 52831769447](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52831769447) passed.
- [Chromium extension smoke 52831769611](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52831769611) passed exact Public Domain copy, missing-source rejection and `editorUnchanged=true`, in an isolated fixture. This does not prove installation or integration in the proprietary external editor.
- A fail-closed human-review manifest validator and protocol were added and tested. They require per-clip full-audio review, hidden ASR suggestions, exact audio/reference hashes, source rights and recording-disjoint splits; they separate audio-only inference input from post-inference references.
- No fresh test manifest with actual human-approved labels exists yet. The old 73-clip test remains previously inspected and not fully re-audited; the prior WER/CER pilot is not confirmatory. No fresh test scoring, ASR training or weight changes.

### Global coordinator decision

- **GO:** reproducible Tanach Train/Validation preparation; WS2 security/unit/compatibility CI; WS4 automated/Chromium fixture tests; WS3 hardware and CPU software preflight.
- **PENDING:** WS3 current read-only T4x2 load report; WS4 fresh independently recorded and genuinely human-reviewed audio test; WS2 12 further separately permitted, split-clean blind sources.
- **NO-GO:** blind packet/inference/scoring before 20/20; SFT/LoRA/weight updates before all existing project gates and explicit run approval; proprietary editor installation; merge to `main` or production deployment.
- No workstream may merge another branch. Do not cherry-pick the WS2 grouping prototype into Stage C before the normalization risk review. Keep all research branches isolated.
- `main` still points to `87ade0f988e725881e3b2f0e16c33061d462707e`; no merge or production modification was made.
