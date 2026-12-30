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


## WS4 follow-up — ASR/editor checks completed, benchmark gate still open — 30 December 2026

- ASR Stage-C CI on WS4 [run 52831914345](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52831914345) passed: 55 tests (up from the prior 47) and compileall.
- Approved-source Chromium smoke [run 52831769611](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52831769611) passed with explicit exact Public Domain copy, missing-source rejection and unchanged editor assertions. This remains a fixture test, not installation inside the proprietary external editor.
- Sentence-learning/read-only source permission CI [run 52831769447](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52831769447) passed.
- The existing CTC pilot's best canonical-text decoder remains validation-selected at beam width 16, token top-k 24, character-LM order 4 and LM weight 0.4. Old test: WER 47.4754%, CER 18.7622%; it is not confirmatory because the 73 clips were previously inspected and labels were not fully human-re-audited.
- Latest canonical CTC + Gimmel run 51331513253 failed the dual-metric validation gate: margin 4.0 lowered WER but raised CER. Gimmel was safely bypassed; CTC output was preserved.
- New files: lab/asr_stage_c/verify_human_reviewed_test.py, test_verify_human_reviewed_test.py, HUMAN_REVIEW_TEST_PROTOCOL_2026-12-30.md, and WS4_ASR_EDITOR_QUALITY_STATUS_2026-12-30.md.
- The new validator passed CI unit tests. It requires human review evidence, exact hashes, rights confirmation and recording-disjoint partitions, and creates distinct audio-only inference and reference-only scoring files. No fresh audio labels have yet been human-reviewed; therefore the new confirmatory benchmark remains BLOCKED.
- No model selection was reopened, no weights changed, no production/editor proprietary files were modified, and no merge/main update was made. The remaining WS4 blocker is acquisition and human audit of a fresh, independent test set, followed by a paired evaluation with per-domain metrics and latency.


## WS4 follow-up — reference-free test pipeline validated — 30 December 2026

- WS4 branch: torah-ws4-asr-editor-quality-20261230; at the start of this checkpoint its code head was 41e88997f505ff67f2c0767e15b676989a9211f9. Read the live branch head on GitHub after this documentation update.
- ASR Stage-C [run 52833658059](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52833658059) passed 64/64 tests and compileall.
- Browser extension smoke [run 52832374445](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52832374445) passed; prior exact-copy/missing-source assertions remain successful.
- Added a reference-free inference runner for original GigaAM greedy, adapted GigaAM greedy and Validation-locked adapted CTC Beam. It accepts only the human-review gate's audio-only manifest and emits hashed predictions without references.
- Added a separate post-inference scorer. It verifies the audio manifest, prediction hash and exact IDs before reading the scoring-only reference file, then reports WER/CER globally, by domain and recording, with p50/p95 latency.
- Quality blocker unchanged: no fresh audio has passed genuine human review, so no confirmatory ASR result exists. Do not reuse the old 73-clip set as a fresh test.
- Gimmel remains bypassed pending a non-regressing Validation result on both WER and CER. No training or weight change was performed. No production/main update or merge was made.


## WS4 follow-up — fresh Portal audio candidate located — 30 December 2026

- Preferred new candidate: \`portal-daf-yomi/portal-daf-yomi-parakeet-talmud-dataset\`, observed revision \`e3cfb824f4fee0640a87465d1b88955449553e28\`, CC-BY-4.0, manual access gate. Created 21 Dec and last updated 29 Dec 2026.
- Its audio samples are slices of Daf Yomi lessons with source_id/entry metadata, but its README warns that neighboring slices of the same lesson can be assigned to different splits. The supplied split label is not sufficient; future selection must group by source_id across all splits.
- The connected Hugging Face account currently lacks access. No gated audio or transcripts were downloaded.
- Candidate sets \`portal-daf-yomi/portal-daf-yomi-evaluation\` and \`portal-daf-yomi/portal-daf-yomi-evaluation-il\` are also listed as CC-BY-4.0 but access-gated; their source overlap is unknown.
- Remaining blocker: obtain authorized access, compare source/lesson IDs and audio hashes against the entire old Stage-C import (train, validation and test), then create a pending human-review queue.
- No candidate was marked approved; no new ASR quality claim exists. WS4 remains research-only; do not update main or production.


## WS4 follow-up — Portal dataset access is gated — 30 December 2026

- The initial probes used obsolete dataset aliases and returned DatasetNotFoundError; those results were discarded.
- Corrected authenticated probes [52834962311](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52834962311) and [52834967997](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52834967997) used the current Portal Parakeet, Evaluation and Evaluation-IL IDs. All were gated; the GitHub Actions token had no permission and zero rows were read.
- Corrected anonymous probe [52834968042](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52834968042) confirmed authentication is required; zero rows read.
- The probe retained no audio or transcript text. Its workflows are now manual-dispatch-only.
- Next action is external: obtain dataset-owner approval for the Hugging Face account and separately authorize the account/token used by GitHub Actions. Until then, no data import or review queue is possible.
- No new audio labels were reviewed; no quality claim; no model weight changes; no main/production updates.


## WS4 follow-up — approval re-check and overlap audit ready — 30 December 2026

- User confirmed that access approval exists. Rechecked the actual credentials: the connected HF account and GitHub Actions \`HF_TOKEN\` both identify as \`keren123mor\`.
- The Hub still denies actual row access to the three Portal candidates as gated/not granted. [Authenticated probe 52836993268](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52836993268) read zero rows and saved no audio or transcript. Re-test only when the approval is active for this exact account.
- Added the fail-closed source overlap auditor \`lab/asr_stage_c/audit_portal_source_overlap.py\` and eight tests. It requires every old split and a new Portal metadata export, checks source/recording/entry/audio hashes, groups candidate slices by \`source_id\`, and keeps every unmatched candidate pending until an authoritative crosswalk proves independence.
- [ASR CI 52837489002](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52837489002) passed 72/72 tests and compileall.
- Fresh benchmark remains blocked on actual Portal row access, complete old split manifests, a verified crosswalk and human review.
- Main is currently at \`87ade0f988e725881e3b2f0e16c33061d462707e\`; no production/model changes.


## WS4 follow-up — original Stage-C source identity recovered — 30 December 2026

- Recovered old artifact \`portal-gemara-stage-c-data\` from workflow run \`51290229063\`, artifact ID \`17642664600\`.
- Old Stage-C inventory: Train 549 clips / 348 recordings; Validation 72 / 43; Test 73 / 43; full import 694 segments / 434 unique recordings, source-entry IDs and original source-audio hashes.
- Exact split source/recording overlap is zero.
- Updated \`audit_portal_source_overlap.py\` to consume the full \`portal_gemara.jsonl\` via \`--old-import\`; this lets it compare source_entry_id, source_audio_sha256, recording_id, source, recording hashes and available chunk hashes.
- [CI 52838380677](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52838380677) passed 75/75 tests and compileall.
- Actual Portal Parakeet row access remains denied for account \`keren123mor\` despite user-reported approval; no fresh audio or transcript imported.
- Next: once access actually returns rows, run overlap against all original split manifests plus complete import before human review. Unmatched identity remains pending pending authoritative crosswalk.


## WS4 update — baseline integrity preflight complete — 30 December 2026

- Added a dedicated integrity preflight for the recovered Stage-C baseline and seven regression tests.
- Reconciled every old import row with exactly one Train / Validation / Test manifest row: 694/694; split counts 549 / 72 / 73.
- Verified exact SHA-256 for all 694 recovered WAVs; all are unique. Source-level identities are complete for 434 recordings and are disjoint across the three splits.
- No cross-split collisions, missing/extra chunks or identity mismatches.
- Speaker independence remains unknown because the full old import has no speaker IDs.
- Evidence: `lab/asr_stage_c/recovered_stagec_integrity_report_2026-12-30.json`.
- New Portal data remains blocked: no row-level access was observed, so no new import, overlap report or review queue was generated.



## WS4 source discovery — 30 December 2026

- Added `lab/asr_stage_c/AUDIO_SOURCE_ALTERNATIVES_2026-12-30.md`.
- Open fallback candidate: Google FLEURS Hebrew `he_il`, pinned to `70bb2e84b976b7e960aa89f1c648e09c59f894dd`, declared CC-BY-4.0; 3,242 train / 328 validation / 792 test. Published split is speaker-disjoint, but it is prompted read speech, not Gemara/shiur. Viewer row access was rejected; no audio/text was imported. Use only as a separate diagnostic after overlap and human-review gates.
- Campus IL / KAN / Coursera remain pending because rights are not explicit. YodaLingua is CC-BY-4.0 but manual-gated. HebDB and ivrit.ai are disclosed GigaAM-He training sources and cannot serve as an independent holdout.
- Portal Parakeet remains the primary Torah-domain candidate; actual row access is still blocked. Do not bypass.



## WS4 update — FLEURS rights refinement and Portal retry — 30 December 2026

- FLEURS dataset card declares CC-BY-4.0 for the dataset but says the underlying sentences come from FLoRes dev/devtest. Upstream FLoRes-101 is identified as CC-BY-SA-4.0. Separate audio vs reference-text licensing; keep the paired candidate `pending_rights_review`, not approved for training/publication.
- FLEURS remains general read speech, not Torah-domain. No data rows or audio have been imported, and GigaAM-He source-overlap checks remain incomplete.
- Direct row-read retry on Portal Parakeet, Evaluation and Evaluation-IL for `keren123mor`: all gated/not-granted; zero rows. Wait for real grant propagation or credential update before the next probe.



## WS4 source discovery — exact-domain shiur lead — 30 December 2026

- `yaacovgg/shiur-clips-flac` (revision `0fe106fc0a9dc776c4def06b72f958a2a160d311`) is the most domain-relevant new lead: ~99.9 GB and many FLAC folders. But no license tag, README/LICENSE or clear text/audio mapping is present. **Do not use** pending explicit uploader rights, provenance and a recording manifest.
- Knesset panel-hq: CC-BY-SA-4.0, general Hebrew parliamentary speech, session-disjoint by date (not speaker-disjoint); 2,463 metadata rows qualify for hq test / 0.5–20 s. Not Torah domain; human review and overlap with GigaAM training sources pending.
- YodaLingua-preview: 100 Hebrew audio rows, 63 speaker IDs; transcripts are ASR-generated and attribution wording conflicts with its CC-BY-4.0 tag. Keep pending rights; no gold labels.
- FLEURS audio and FLoRes-derived transcript rights remain separate and pending.
- Portal direct row access is still denied for the connected account. No audio/transcripts imported or weights modified.



## WS4 source-review correction — 30 December 2026

The `yaacovgg/shiur-clips-flac` lead now has a confirmed path/text manifest (`shiurid,wav_path,text`) and a 50-ID `test_shiurim.txt`; the earlier statement that no mapping existed is superseded. The mapping is not fully audited, the WAV-to-FLAC identity is not verified, and the sampled transcript is English-led with Hebrew insertions. No license/source permission was found. Keep it `pending_rights_and_provenance`; no import, training or evaluation. See WS4 audit report for evidence. No main/production change.
## WS4 update — adjacent source-memory corpora — 30 December 2026

- Identified gated `thechanster/yeshivish-ai-bavli-source-library` as a possible source-memory/retrieval resource (README: 899,656 reference-addressed Hebrew/Aramaic/English segments and 1,750 editions). The connected account has no access; aggregate license absent. Hold pending legitimate access and per-source license validation.
- Identified public `NHLOCAL/otzar-hatorah` (9,306 rows; dataset tag CC-BY-4.0) but its card describes a large multi-author community archive, without per-document rights evidence. Keep pending; mirror `TheRabbiGaon/otzar-hatorah` is not an independent source.
- Torah-reading alignment repo is a code pipeline only, no released audio dataset/root license; its YouTube collection flow does not itself grant rights.
- English Yeshivish `whisper-torah` model is not Hebrew-script ASR; references are not fully human-checked and training data are not disclosed.

Detailed decision matrix: `lab/asr_stage_c/TORAH_TEXT_CORPUS_CANDIDATES_2026-12-30.md`. No data import, labels, weight changes or production/main writes.
## WS4 rights clarification — Otzar HaTorah — 30 December 2026

Upstream `NHLOCAL/The-Digital-Genizah` README says Apache-2.0 applies only to its code/scripts; each external text item retains its own rights and must be verified. It identifies Gmach Otzar HaTorah as a source. Its Gmach pipeline expects a separate source archive, and the inspected repository subtree has no original files or per-document permission ledger. The dataset card's CC-BY-4.0 tag does not prove rights for every work. Keep `NHLOCAL/otzar-hatorah` and its mirror `blocked_pending_original_rights`; no data use until rights evidence is supplied. Details in `lab/asr_stage_c/TORAH_TEXT_CORPUS_CANDIDATES_2026-12-30.md`.
## WS4 update — downloadable Daf Yomi archive lead

Dafyomi.org FAQ states the English Rav Dovid Grossman Daf Yomi audio archive (1985–1992) may be downloaded and shared without charge with source acknowledgement; downloads are divided one amud per file. This is not an explicit ML-training grant and no machine-readable human transcripts were found. Keep `pending_training_permission_and_transcripts`; do not download/train yet. English only, so it cannot replace the Hebrew Gemara benchmark.
## WS4 quality gate update — minimum independent recording groups

Fixed a sample-size gap in the fresh human-reviewed test validator: the CLI now defaults to at least 20 distinct `recording_hash` groups in Test through `--min-test-recordings 20`, in addition to a minimum 20 test clips. Extra chunks from the same recording cannot inflate the number of independent test sources. Added a regression unit test; Stage-C validation workflow should run on the research-branch push. No media or labels were added.
## WS4 source discovery — Tanakh cantillation lane

Found a source-indexed Wikimedia Commons collection: `Torah and Haftarah cantillation by Asael` (1,124 file entries; partial category listing). The `Vayavinu Bamikra` index supplies reader, melody, pronunciation and exact verse ranges for listed files, and sample pages include multiple readers. Sample file licenses vary (CC BY-SA 3.0, CC BY 2.5 option, public-domain dedication); the index page itself is CC BY-SA 4.0. Keep `pending_per_file_rights_and_model_derivative_review`; file-by-file license ledger, exact text reconciliation and model-weight/share-alike review are required before importing. This is cantillation, not Gemara shiur speech.

HUJI Corpus of Spoken Hebrew: 30 conversations, ~12h audio, ~230m transcripts; primary website says academic-research consent while a third-party resource list calls it CC BY 4.0. Keep `pending_scope_clarification`. Detailed evidence: `lab/asr_stage_c/WIKIMEDIA_TORAH_CANTILLATION_AUDIO_REVIEW_2026-12-30.md`.
## WS4 update — source-indexed Tanakh cantillation inventory

Metadata-only inventory [52849733739](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849733739) succeeded and parsed 96 Vayavinu child pages, yielding 2,051 audio mappings / 1,867 unique mapped file titles / 2,000 Commons/category assets. Page coverage: weekly parashot 54; calendar readings 11; Ketuvim 11; Neviim 8; Torah-book index 5; Torah text selections 2; combined parashot 1; other 4.

1,913 rows have no exact verse-range field; 52 mapped files lack Commons metadata; 133/1,124 Asael category files lack direct Vayavinu mapping. Duplicate audit: 84 SHA-1 groups, 108 excess filenames among 1,948 hashed assets. Rights metadata distribution (not approval): CC BY-SA 3.0 1,473; CC BY-SA 4.0 395; CC BY 2.5 67; CC0 7; Public Domain 6; missing 52.

13 individual CC0/PD file pages were inspected; they form a candidate queue only (7 sequential Lech Lecha aliyot by one reader, 5 variants of Chukat first aliyah, 1 Bereshit first aliyah). Only the Bereshit file has an exact verse range in the index; all others remain pending. Keep repeated same-passage variants together in one split; no rights-approved or training-approved rows.

Full evidence: `lab/asr_stage_c/WIKIMEDIA_TORAH_CANTILLATION_INVENTORY_RESULTS_2026-12-30.md` and `lab/asr_stage_c/WIKIMEDIA_TORAH_CANTILLATION_PERMISSIVE_CANDIDATES_2026-12-30.md`.
## WS4 correction — verse-reference classification

The first inventory treated any nonempty fifth template field as an exact verse range. This was too broad. Corrected classification: of 2,051 mapping rows, 1,913 have no detail, 138 have detail; 34 rows contain explicit verse spans (43 spans total: 24 standalone rows, 5 embedded single spans, 5 multi-span rows), 51 are chapter labels, 11 boundary descriptions, 42 other notes. Keep chapter labels and explanatory notes out of exact-reference counts; no inference from aliyah names. Corrected metadata run [52851005819](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52851005819) passed 9 parser tests.
## Further audio candidates — CC BY 2.5 and Dovi Samuel

- 67 CC BY 2.5 Commons assets (67 unique SHA-1s; 69 index mappings; 13 pages). Most uploaded by Nevuchadnezzar (65), with 2 Berlowitz; do not equate uploader with reader. Seven mappings include explicit ranges and are all Bereshit sequential aliyot under the Nahum label. Keep pending file-level rights and author review.
- Dovi Samuel daily readings: 10 mapped recordings, CC BY-SA 4.0 metadata, explicit one-/multi-span index detail; same reader/book sequence, not 20 independent blind sources. Keep share-alike/model-derivative review pending.

No import or training approval.
