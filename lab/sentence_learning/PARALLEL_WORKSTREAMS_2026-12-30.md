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
- Run a software/environment preflight for the pinned DictaLM/LoRA toolchain, package compatibility and disk/VRAM sizing, without loading project datasets or starting optimization.
- A single read-only base-checkpoint load on each T4 separately is permitted to prove model-loading feasibility; it may download/load the pinned public pretrained base checkpoint, but must not instantiate Trainer/optimizer/adapter, run forward/train, write checkpoints or change weights.
- Record a reproducible environment manifest and an explicit go/no-go for a later separately authorized run.
- No project train/validation/blind data, no answer key, no training, no weight update, purchase, account creation or extra paid compute.

### 4. ASR and editor quality
- Audit current GigaAM-He + CTC + Gimmel pipeline and baseline; use the selected `hebrew-gimmel-model`, do not reopen model selection.
- Select decoder thresholds/configuration on validation only. Build a fresh recording-disjoint, independently human-checked audio test before confirmatory claims.
- Compare identical audio IDs, WER and CER, subgroup results and latency. No test-set tuning.
- Run end-to-end editor checks for source search, exact display/copy, missing-source behavior and no unintended document changes.
- No production activation, model-weight update or use of blind text answer material.

## Coordination rule

Each workstream reports: files/commits changed, tests and artifacts, verified results, unresolved blockers, and exact next step. Any change affecting another workstream must be documented and reviewed before cherry-picking. Main/production remains untouched unless the user separately authorizes a specific change.


## Live orchestration checkpoint — 30 December 2026, 19:45 UTC

This checkpoint supersedes the earlier initial-snapshot figures above. Branches remain isolated research branches.

### Current branch heads

| Workstream | Current branch | HEAD |
|---|---|---|
| WS1 — Tanach corpus | `torah-ws1-training-corpus-20261230` | `f9a768f99dd34d3ce8df7ccd11cec09aa704a7d5` |
| WS2 — blind evaluation | `torah-ws2-blind-evaluation-20261230` | `85f831cb0d0fb639019cd1da07029a91b04de1fa` |
| WS3 — GPU/runtime | `torah-ws3-gpu-runtime-20261230` | `421786a0113d92242a95739865b2f9445ed2d016` |
| WS4 — ASR/editor | `torah-ws4-asr-editor-quality-20261230` | `4a27e338038d29446549c09b0ffc320d36551b1a` |
| Main (read-only reference) | `main` | `87ade0f988e725881e3b2f0e16c33061d462707e` |

### WS1 — corpus preparation: PASS, twice reproducible

- Canonical no-training corpus workflow: [run 52825229528](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825229528) and [run 52825568839](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825568839) both succeeded.
- Exact dataset: 45,074 examples (38,444 train; 6,630 validation), sourced from 22,537 verses. Train/validation contain 770/135 whole book-chapter groups.
- Four separately authorized Tanakh blind references were fully reserved, with duplicate XML target expansion: 24 chapter groups and 111 XML target hashes excluded; 676 source verses excluded. No test partition was created and no blind text was opened.
- Both runs produced identical inner data/provenance/manifest/audit/attribution files. The outer ZIP digest differs only due to repackaging.
- Artifacts: [run #9 artifact 18271418983](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825229528/artifacts/18271418983), [run #10 artifact 18271618763](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825568839/artifacts/18271618763).
- No training, SFT/LoRA, optimizer step, adapter, checkpoint or weight update. User authorization remains preparation-only; project training execution remains locked.

### WS2 — blind evaluation: CI PASS, quality gate BLOCKED

- Latest work-branch CI [run 52824728021](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52824728021) succeeded (40/40 tests).
- 8/20 sources are split-clean and separately authorized; 12 more are required. Of 22 registered permissions, 14 are blocked by split overlap.
- Thirteen additional candidate excerpts are individually split-clean in the current snapshot, but all remain pending source-page/authority review and separate explicit blind permission. Their scan/transcription issues are not resolved by text fingerprints alone.
- Global normalized audit still reports 18 collision pairs (10 Train/Validation, 7 Train/Blind, 1 Validation/Blind); eight excerpt question IDs are excluded from independent held-out excerpt metrics using the versioned sidecar. Original artifacts remain unchanged.
- `evaluation_gate_passed=false`. No answer key opened/downloaded, no new packet, inference or scoring, no training. Do not promote candidates without source review and separate permission.

### WS3 — hardware/API PASS; base-checkpoint load still pending

- Real Kaggle hardware preflight [run 52821161079](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52821161079) passed: two NVIDIA Tesla T4 devices, CUDA 13.0, memory allocation and compute verified. Do not repeat this hardware probe.
- DictaLM software/API/metadata preflight passed on [run 52824771862](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52824771862); it was rerun successfully on [run 52825812142](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825812142).
- One guarded read-only base-checkpoint load was submitted to the exact existing private Kaggle kernel by [run 52825701632](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825701632). At this checkpoint it is still waiting for Kaggle completion/report validation. Do not mark model-load readiness PASS until the report verifies both T4s and all no-training guards.
- This run uses the public pinned DictaLM base checkpoint only; no project train/validation/blind data, answer key, Trainer, optimizer, adapter, forward/train step or weight change.

### WS4 — automated validation PASS; confirmatory quality proof still open

- ASR Stage-C tests/compile: [run 52824826413](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52824826413) succeeded.
- Torah sentence-learning Python/Node lab: [run 52824836264](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52824836264) succeeded.
- Approved-source browser extension/Chromium smoke: [run 52824843590](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52824843590) succeeded.
- The prior 73-clip test set was already inspected and labels were not fully human-re-audited; prior WER/CER pilot gains are not confirmatory. A fresh recording-disjoint human-verified test and validation-only decoder tuning are still required.
- Browser smoke validates the isolated extension only, not installation in the proprietary external editor. Exact copy/missing-source/no-document-mutation end-to-end checks remain open. No production activation or model-weight update.

### Global stop/go

- GO: source/corpus reproducibility, source-rights CI, blind security CI, CPU DictaLM API checks, ASR/editor automated code checks.
- PENDING: read-only DictaLM base-checkpoint loading on both T4s; WS2 source authority and 12 additional private blind permissions; WS4 fresh audio test and full editor E2E.
- NO-GO: blind packet/inference/scoring before 20/20; all SFT/LoRA training and weight changes; production deployment; merge to main.
- Main remained at `87ade0f988e725881e3b2f0e16c33061d462707e`; no merge or production change was made.


## Live orchestration checkpoint — 30 December 2026, 20:25 UTC

This checkpoint supersedes the WS3 “base-checkpoint load still pending” line in the 19:45 snapshot above. All work remains on isolated research branches; `main` remains unchanged.

### Current branch heads

- WS3 GPU/runtime: `torah-ws3-gpu-runtime-20261230` — `fa407e0f6fdbb5b82fbe264f35b90aa783df1345`.
- `main` read-only reference remains `87ade0f988e725881e3b2f0e16c33061d462707e`.

### WS3 — read-only DictaLM load: PASS

- Kaggle diagnostic [run 52832771568](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52832771568) captured the complete report emitted by the exact existing private kernel. The report says `status=passed`, checked at `2026-12-30T20:21:40Z`.
- Evidence file committed on WS3: `lab/sentence_learning/evidence/dictalm-t4x2-readonly-load-2026-12-30.json`.
- Exact model: `dicta-il/DictaLM-3.0-1.7B-Instruct`, revision `5add44d6941d6ffb9eb6cc6b516f9fb4fd472494`, Qwen3 / Qwen3ForCausalLM; chat-template SHA-256 matches the locked value.
- Two `Tesla T4` devices, CC 7.5. Each loaded 1,720,574,976 parameters in `torch.float16`; native BF16 is false (PyTorch's emulation probe was true, but was explicitly ignored by the fixed policy).
- Per GPU: peak allocated VRAM 3,441,689,600 bytes; free VRAM after load 12,074,156,032 bytes; zero missing, unexpected, mismatched keys or loader errors; all parameters on the target GPU and frozen.
- Three native-BF16 policy unit tests passed in software preflight [run 52830921536](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52830921536). Kaggle virtualenv `pip check` reported no broken requirements. A non-fatal Kaggle `sitecustomize/wrapt` warning was observed.
- No project Train/Validation/Test or Blind dataset was loaded; no Trainer, optimizer, adapter, forward pass or training step was created; no weights changed.
- Main orchestration run [52832050601](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52832050601) had submitted successfully and was still waiting for Kaggle to transition from `RUNNING` to `COMPLETE`, so its final output-download/artifact-validation step had not yet completed. The diagnostic report itself is already verified PASS; do not launch another GPU session while this run/kernel remains active.

### Current cross-workstream blockers — do not infer permission

- Blind evaluation remains `8/20` split-clean and separately permitted sources; 12 more are required. `evaluation_gate_passed=false`. Do not open answer keys, create a new blind packet, run inference or score until the 20-source gate and separate permissions pass.
- Training-rights branch snapshot: 15 active source decisions, 15 pending, **0 training-authorized**. Exact-source preservation, runtime retrieval, blind permission, and training permission are separate scopes.
- WS1's reproducible Tanach.us dataset preparation is authorized only for the exact UXLC 2.6 build 27.7 snapshot and its recorded hash. Dataset preparation permission is not training-execution permission; no SFT/LoRA run or weight update is authorized by that workstream status.
- The GPU/runtime gate is no longer the bottleneck. The next project-critical work is source-specific training-rights closure and blind split/permission closure, while preserving WS1's exact-source constraints. No training until all required gates pass and the separately required training execution authorization is present.

### Global status

- PASS: Kaggle hardware preflight (previous run; not repeated), DictaLM software/API preflight, native precision-policy tests, read-only FP16 base-checkpoint load on both T4s.
- PENDING: final terminal status/artifact completion of run 52832050601; 12 additional split-clean blind sources; source-specific training approvals.
- NO-GO: SFT/LoRA training, model-weight changes, blind packet/inference/scoring before the 20/20 gate, production deployment, and merge to `main`.
