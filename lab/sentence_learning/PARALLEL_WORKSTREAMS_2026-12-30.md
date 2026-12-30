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


## Coordinator checkpoint — 30 December 2026, 20:42 UTC

This is a fresh coordinator verification. The workstream branches are independently pushed and remain isolated. No PR was merged. Production \`main\` is unchanged.

### Verified branch tips

| Branch | Latest verified HEAD |
|---|---|
| \`torah-ws1-training-corpus-20261230\` | \`0d323abfef4786c16b67143282b36a3d0f28b752\` |
| \`torah-ws2-blind-evaluation-20261230\` | \`a09604956616faeefca9623523bab62e3439e492\` |
| \`torah-ws3-gpu-runtime-20261230\` | \`33232409fca1144d7f5eb5a9327bc7d7fda3c590\` |
| \`torah-ws4-asr-editor-quality-20261230\` | \`0117b50b9b3ab977a0b53f9aa0ffe73fc508adb8\` |
| \`torah-ws2-clean-repartition-20261230\` | \`9441a7f73e71767486ed34a0cfb38dbdb41421bd\` |
| \`torah-lab-stage-c\` | \`5543b7e9f2c9eeeed194ad135ea2fd536735d243\` |
| \`main\` | \`87ade0f988e725881e3b2f0e16c33061d462707e\` |

Each of WS1–WS4 is ahead of its recorded base with zero commits behind: WS1 +25/0, WS2 +52/0, WS3 +40/0, WS4 +42/0. The clean-repartition candidate is a separate branch and is not merged into active WS2.

### WS1 — authorized Tanach training corpus

- Reproducible preparation remains PASS: 45,074 examples (38,444 Train, 6,630 Validation), sourced from 22,537 verses.
- Both deterministic corpus builds previously passed and reproduced matching inner data/provenance/manifest files.
- Exact Tanach.us UXLC 2.6 build 27.7 source scope only. The separate preparation approval does not authorize SFT/LoRA or weight changes.
- No Trainer/Optimizer/adapter/checkpoint was created; no training or weight changes.

### WS2 — clean repartition candidate and Stage C reservation plan

**Completed candidate-only rebuild:**
- Run [52834895439](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52834895439) — SUCCESS.
- Artifact [18275512040](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52834895439/artifacts/18275512040).
- The isolated candidate rebuilt Train/Validation from the historical allowed artifact and public questions only; it did not download/open the Blind answer key.
- 114,019 historical records reviewed; 1,736 rows reserved out (1,550 old Train + 186 old Validation); candidate split sizes 100,029 Train / 12,254 Validation.
- Zero raw exact or normalized Train/Validation collisions; zero remaining 24-character overlap with the 22 approved private source texts; zero remaining overlap with the eight legacy public excerpts.
- 20/22 source permissions are split-clean; 2 remain blocked due to public-question overlap. The fail-closed validator on this candidate-only manifest reports \`evaluation_gate_passed=true\`, \`packet_generation_authorized_sources=20\`, and \`additional_source_approvals_needed=0\`.
- Candidate branch and handoff: [WS2 clean repartition handoff](https://github.com/kerenliron123-collab/GemachStationBuild/blob/torah-ws2-clean-repartition-20261230/lab/sentence_learning/WS2_CLEAN_REPARTITION_HANDOFF_2026-12-30.md).
- **Not yet promoted:** this is a candidate in a separate, divergent research branch. The active WS2 authoritative manifest has not been replaced. Do not create a Blind packet based solely on the candidate result.

**Separate Stage C real-source reserved-holdout plan:**
- New code builds a hash-only manifest for 13 in-scope Stage C sources, preserving the private-only scope and keeping the seven out-of-scope Rambam sources separate. The workflow has \`plan-only\` safeguards and does not create public questions, answer key, packet, or train/validation data.
- The first actual plan workflow attempts failed in synthetic tests because the test manifest fixture omitted the required normalized 24-gram hash list. The fixture has been updated; the companion read-only test run [52835929216](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52835929216) passed.
- The real-source plan workflow [52835982821](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52835982821) was queued at this checkpoint after the workflow path filter was expanded to rerun when the manifest builder or tests change. Its actual source-plan result is still pending; no real-source plan is claimed passed yet.
- The active WS2 branch still has no newly promoted effective Stage C split manifest. Keep the 20/22 clean candidate and the 13-source Stage C plan as separate artifacts/scopes.

**PR #8:** remains Draft and unmerged. Its global normalized grouping patch does not itself reserve the 20 authorized private sources, and its modified full-build workflow can create public Blind questions and answer-key artifacts. Do not merge it or run the full-build workflow until reserved-holdout integration, plan-only gating, and explicit approval are complete.

### WS3 — DictaLM read-only T4x2 load

- Existing hardware preflight [52821161079](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52821161079) passed on two Tesla T4 GPUs; no repeat needed.
- Software/API and model metadata preflight runs succeeded.
- Diagnostic [52832771568](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52832771568) captured a report with \`status=passed\` for read-only loading of the pinned DictaLM 1.7B checkpoint on each T4, FP16, no missing/unexpected/mismatched checkpoint keys, with approximately 12.1 GB free VRAM after per-device load.
- All data/training/weights guards were false: no Train/Validation/Blind data loaded, no Trainer/Optimizer/adapter, no forward/train step and no weight changes.
- Main load workflow [52832050601](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52832050601) was still \`in_progress\` at this checkpoint while waiting to download/validate its final report artifact. The diagnostic report is a confirmed read-only load PASS; the full workflow is not yet marked completed. Do not start another GPU session or training.

### WS4 — ASR/editor quality and corpus access

- ASR Stage C validation [52835184633](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52835184633), sentence-learning validation [52835184320](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52835184320), and browser extension fixture smoke [52835184327](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52835184327) passed.
- The isolated browser test checks exact Public Domain copy and rejects missing sources. It does not prove installation or integration into the proprietary external editor.
- Authenticated and public Portal Gemara corpus probes [52834967997](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52834967997) and [52834968042](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52834968042) completed without obtaining access: all three relevant datasets are gated; zero rows were inspected; no audio or transcript content was saved. Use the dataset owner's access-request process; do not bypass gating.
- Fresh recording-disjoint test with genuinely human-approved labels remains pending. The old 73-clip set and pilot WER/CER remain exploratory, not confirmatory.

### Global orchestration decision

- **GO:** retain the reproducible WS1 prepared corpus; keep the WS2 candidate artifact for formal review; complete the Stage C plan-only run when its queued CI finishes; retain WS3's read-only T4x2 diagnostic as hardware/model-loading evidence; continue WS4 human-review protocol and authorized-source work.
- **PENDING:** active-branch adoption of WS2 candidate; real-source Stage C reserved-holdout plan result; final completion of load workflow 52832050601; fresh human-reviewed recording-disjoint ASR test; access approval to gated Portal datasets.
- **NO-GO:** merge PR #8; trigger Stage C full-build that emits Blind answer-key artifacts; open/download the Blind answer key; generate/score/infer on Blind packets; SFT/LoRA/weight changes; production/main merge/deployment.
- No change to \`main\`; no merge performed.


## Final coordinator update — 30 December 2026, 20:45 UTC

### Final synchronization check

Latest branch heads:
- WS1 \`0d323abfef4786c16b67143282b36a3d0f28b752\` — 25 ahead / 0 behind its recorded base.
- WS2 \`9e57af3e2b2f46fcc3c1b939fcda7e2a664c7477\` — 67 ahead / 0 behind.
- WS3 \`33232409fca1144d7f5eb5a9327bc7d7fda3c590\` — 41 ahead / 0 behind.
- WS4 \`0117b50b9b3ab977a0b53f9aa0ffe73fc508adb8\` — 42 ahead / 0 behind.
- Clean repartition candidate branch: \`9441a7f73e71767486ed34a0cfb38dbdb41421bd\`.
- Coordination branch before this update: \`3eb531208a234b042d749bd39886b6320d1293b7\`.
- \`main\`: \`87ade0f988e725881e3b2f0e16c33061d462707e\` — unchanged.

All four workstreams are pushed and zero commits behind their original bases. All five currently open PRs remain unmerged. PR #8 remains Draft.

### WS2 actual Stage C source plan — result verified from artifact

The actual licensed-source plan workflow [52836165039](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52836165039) completed **SUCCESS**. Artifact [18276635689](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52836165039/artifacts/18276635689) was downloaded and independently inspected; ZIP contains only \`reserved-holdout-plan.json\` (6,038 bytes).

Verified plan:
- 13 in-scope Stage C sources reserved; seven out-of-scope Rambam sources are not part of this Stage C plan.
- 32 reserved source components + 8 public-excerpt components = 40 reserved connected components / 1,144 records.
- Source corpus counts: Train 100,944; Validation 12,254; public Test 12,003; reserved_holdout 1,144; total deduplicated 126,345.
- All 13 sources matched by exact source SHA and/or normalized 24-gram hashes; one text variant was caught by normalized 24-grams only and all four linked source groups were reserved.
- Zero protected source hashes/components in Train, Validation, or public Test; zero legacy excerpt hashes in those splits; zero normalized text collisions between all pairs of public splits.
- Artifact stores IDs/hashes only, no source text.
- \`public_blind_questions_created=false\`, \`answer_key_created=false\`, \`answer_key_opened=false\`, \`packet_created=false\`, \`inference_run=false\`, \`scoring_run=false\`, \`training_started=false\`, \`model_weights_changed=false\`.

This closes the real-source **plan-only proof** for Stage C. It does not rebuild or replace the authoritative corpus and does not authorize Blind packet generation. The full-build integration gap remains open.

### Other remaining items

- **WS1:** 45,074 Tanach Train/Validation examples are reproducibly prepared. No SFT/LoRA or weight update has been run.
- **WS2 clean repartition candidate:** separate candidate passed with 20/22 globally approved sources split-clean, two still blocked by public-question overlap. It has not been promoted into active WS2; its candidate-only validator result does not supersede the active branch manifest.
- **WS3:** diagnostic [52832771568](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52832771568) confirmed read-only DictaLM checkpoint loading on both T4s. Main workflow [52832050601](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52832050601) remains \`in_progress\` at the report-download/validation step; no second Kaggle session was submitted. No training or weight change.
- **WS4:** automated ASR/editor/Chromium fixture checks passed. Public and authenticated portal probes found all three external datasets gated, with zero audio/transcript rows read. Fresh human-reviewed recording-disjoint test remains pending.
- **PR #8:** still Draft and unmerged; its current full-build trigger can emit Blind questions/answer-key artifacts and it must not merge before reserved-holdout integration and a safe build workflow are established.

### Coordinator decision

- **Completed:** four-way synchronization audit; independent WS2 clean repartition candidate; actual Stage C hash-only reserved-holdout plan; real-source leakage checks; documentation updates.
- **Still pending:** promote/review the WS2 candidate into the active branch; implement reserved-holdout in the authoritative Stage C builder while ensuring the full-build action cannot unintentionally generate Blind answer-key artifacts; complete the existing WS3 output-download workflow; obtain authorized fresh human-reviewed ASR test data.
- **No production changes, merges, answer-key access, Blind packet generation, model training, or weight updates were performed.**


## WS2 follow-up synchronization — 30 December 2026, 20:46 UTC

- Active WS2 branch advanced after the prior checkpoint to \`d89a61e1be543e462c5d265b36ade3095ac5cffc\`; it is now 69 commits ahead / 0 behind its recorded base. The latest WS2 private blind security-test run [52836546488](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52836546488) passed.
- WS2 now has a dedicated report \`STAGEC_REAL_SOURCE_HOLDOUT_PLAN_RESULT_2026-12-30.md\` and has superseded the earlier simulated split counts with the real Stage C plan-only results.
- Scope caveat made explicit: **13/13** private sources in scope for the Stage C builder were reserved. Seven additional Rambam sources are outside this builder's domain and have not yet been separately checked/reserved in an independent Rambam corpus. Thus 13/13 Stage-C scope is proven, but the full 20/20 clean-source gate is still not closed.
- The separately built 20/22 clean repartition candidate remains separate and unpromoted; its two public-overlap sources remain blocked.
- Stage C real-source plan artifact: [run 52836165039](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52836165039), [artifact 18276635689](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52836165039/artifacts/18276635689). It contains one hash-only JSON file and reports zero source/legacy-excerpt leakage into public Train/Validation/Test. No public question, answer key, packet, inference, scoring, training or weight change.
- The remaining work is to plan/check the seven Rambam sources in their own corpus/split scope, then build fresh Train/Validation/Test artifacts under the integrated reserved-holdout guard and independently validate the full 20/20 gate. Only after those steps should private Blind packet generation even be considered.
- WS3 read-only load diagnostic remains PASS, while the final report-download step in run [52832050601](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52832050601) is still in progress. No second GPU session was submitted.
- All previously recorded no-merge/no-production boundaries remain in force. \`main\` remains \`87ade0f988e725881e3b2f0e16c33061d462707e\`.


## Safe Stage-C integration checkpoint — 30 December 2026, 21:05 UTC

A new isolated research branch \`torah-stagec-reserved-safe-integration-20261230\` was created from the pinned Stage-C source commit \`c342e9101641d10d9a6bf12ee9db2c88f9a1eeb8\`. It combines the normalized-content split grouping patch and reserved-holdout plan patch without changing the source branch.

- Integration workflow [52839533125](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52839533125) completed **SUCCESS**.
- Artifact [18278520044](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52839533125/artifacts/18278520044) was downloaded and independently inspected. It contains only \`reserved-holdout-plan.json\` (8,990 bytes; SHA-256 \`eb9cfca890f2083e0a4440dc5665df42376c13da192377ec3e970c8fe6135085\`).
- Plan: 126,345 deduplicated records; Train 100,931; Validation 12,254; Test 12,003; reserved_holdout 1,157 / 41 components.
- All 20 protected source IDs are present in the Stage-C reservation plan (13 in-scope sources + 7 Rambam sources), alongside all eight legacy public excerpt reservations.
- One Rambam passage also has 3 normalized 24-gram hits in an included Stage-C component despite no exact raw SHA match; that component was reserved.
- Leakage counts: zero protected-source SHA/component leakage into all three public splits; zero legacy excerpt leakage; zero normalized-content collisions across Train/Validation, Train/Test and Validation/Test.
- The workflow used the pinned Stage-C builder/tests from commit \`c342e9101641d10d9a6bf12ee9db2c88f9a1eeb8\`, applied both patches in isolated copies, ran original tests and reservation tests, then ran only \`--plan-only\`. It uploaded a single hash-only plan.

**Boundary remains:** this is a passing integration plan-only result, not an authoritative corpus build. No Train/Validation/Test files were written; no Blind questions, answer key, packet, inference, scoring, training or weight changes occurred. The source branch and \`main\` were not modified. PR #8 and PR #9 remain Draft/unmerged.

**Next engineering step:** implement and test an isolated \`--public-splits-only\` build mode that writes only safe public Train/Validation data, with reserved_holdout applied before split assignment and all Blind/answer-key artifact creation disabled by construction. Then perform a deterministic rebuild and an independent audit before requesting approval for adoption. Do not use the default full-build workflow.


## Coordinator update — 30 December 2026, 21:16 UTC

### Safe integration and next public-data build

- Integrated plan-only branch: \`torah-stagec-reserved-safe-integration-20261230\`.
- Integrated plan-only run [52839533125](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52839533125) passed with both normalized grouping and reserved-holdout patches applied to an isolated copy of the pinned Stage-C builder.
- The artifact [18278520044](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52839533125/artifacts/18278520044) was independently inspected: exactly one file, \`reserved-holdout-plan.json\`; 20 sources, 1,157 reserved rows / 41 components; zero source/excerpt leakage; zero normalized Train/Validation/Test collisions.
- Added fail-closed \`public-splits-only\` mode. It is mutually exclusive with plan-only and cannot fall through to the original full-build path. Its output contract allows only \`train.jsonl.gz\`, \`validation.jsonl.gz\`, and \`public-splits-manifest.json\`; it writes no Test, Blind, answer key, packet or reserved text.
- Four synthetic tests passed for the new mode within run [52840917735](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52840917735); the same run reran 8 reservation tests and 8 public-only tests and completed the real-source plan-only path successfully.
- Added independent second-audit script \`verify_stagec_public_splits_only.py\`. It checks the actual gzip records against all 20 protected source SHA/24-grams and eight legacy excerpt hashes, train/validation normalized and ID collisions, exact row counts, and the forbidden-output flags.
- Full public Train/Validation-only build [run 52841478679](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52841478679) was in progress at this checkpoint. No artifact is considered approved until the second audit succeeds and the uploaded ZIP is independently inspected.

### Audit note — temporary accidental handoff commit to main

One research handoff file was briefly created on \`main\` because the create-file API call omitted its branch argument. The file was immediately copied to the safe research branch and deleted from \`main\` in a corrective commit. Current \`main\` HEAD is \`3fb4ccf98571e8b33f0138a6648f087b9d31caf1\`; comparing it to the prior reference \`87ade0f988e725881e3b2f0e16c33061d462707e\` reports **zero net changed files**. History contains the add and corrective-delete commits; the file is absent from the current \`main\` tree. No builder code, dataset, artifact, weights or deployment was changed on \`main\`. All future GitHub file writes must specify the target research branch explicitly.

### Current boundaries

- The public Train/Validation-only build is a research artifact. It is not a production change and it is not a Blind evaluation packet.
- No Test or Blind split files, answer keys, reviewer packets, inference, scoring, training or weight changes are authorized by this checkpoint.
- PR #8 and #9 remain Draft/unmerged. No PR or research branch has been merged into \`main\`.


## Public Train/Validation-only artifact — verified success, 30 December 2026, 21:17 UTC

- Safe isolated workflow [52841478679](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52841478679) completed SUCCESS on \`torah-stagec-reserved-safe-integration-20261230\`.
- Artifact [18278715782](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52841478679/artifacts/18278715782) contains exactly: \`train.jsonl.gz\`, \`validation.jsonl.gz\`, \`public-splits-manifest.json\`. ZIP SHA-256: \`9957f9429346d4ebdcbef20a5acc0206a6d98d84cc18209e392a0c3d42620866\`.
- Train: 100,931 records; Validation: 12,254 records. Independent archive check confirmed all rows parse, all IDs are unique, split labels match, no empty text, and no IDs overlap between splits.
- Independent validator in CI checked every public record against all 20 protected source hashes and normalized 24-gram hashes and all eight legacy excerpt hashes. It also checked zero normalized-content and record-ID collisions between Train and Validation. Both CI validation and the post-download archive inspection passed.
- Manifest records 20 protected sources and 1,157 reserved records / 41 components. No Test split, Blind questions, answer key, packet, reviewer bundle, reserved text, inference, scoring, training, Trainer/Optimizer, adapter, checkpoint or model-weight changes were created.
- This is an actual public Train/Validation artifact, not a plan. It remains on a separate research branch and is not yet an authoritative production corpus.

### Current integration and approval boundary

- The safe branch's complete change history is still separate from \`torah-lab-stage-c\` and \`main\`.
- The earlier Stage-C plan-only integration run 52839533125 and the four public-only synthetic tests plus 12-test reservation suite in run 52840917735 passed.
- The public-only builder mode is a new explicit opt-in and default/full-build path remains disabled in this research fork.
- Next safe review: repeat the deterministic build and independent post-download audit, inspect attribution/version metadata in the actual Train/Validation rows, then prepare a Draft review PR if needed. Do not merge or train without explicit authorization.

### Main-tree correction audit

One handoff note briefly landed on \`main\` because the branch argument was omitted from a file-create call. It was copied to the safe research branch and removed from \`main\` by a corrective commit. The current \`main\` tip is \`3fb4ccf98571e8b33f0138a6648f087b9d31caf1\`; comparison to the immediately prior reference \`87ade0f988e725881e3b2f0e16c33061d462707e\` reports zero net changed files. The add/delete commits remain visible in history; no production code or data changed.
