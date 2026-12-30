# WS4 — ASR/editor quality status
Date: 30 December 2026
Repository: kerenliron123-collab/GemachStationBuild
Branch: torah-ws4-asr-editor-quality-20261230
Scope: research branch only. No production activation, main update, model selection change, or weight update.

## Executive status

- Existing CTC and Gimmel experiments have been inspected from GitHub Actions logs and retained research reports.
- CTC Beam has a validation-selected configuration and a measured improvement on the old, previously inspected 73-clip test.
- Gimmel is correctly fail-closed: the latest canonical-text validation run found no score margin that is non-regressing on both WER and CER, so Gimmel was bypassed and CTC output preserved.
- The old audio test is not confirmatory: the 73 clips were previously inspected and their labels were not fully re-audited by a human.
- A new fail-closed human-review manifest validator and tests have been added. It separates an audio-only inference manifest from a reference file reserved for post-inference scoring. It does not create human approvals or invent reviewed labels.
- The Chromium smoke test has been strengthened to verify exact copy and missing-source behavior for the approved Public Domain source as well as the Tanach XML path. Runs 52831769611 and 52832374445 both succeeded.
- External proprietary editor installation remains unverified and unauthorized. CI uses a controlled editor fixture.

## 1. Existing experiment results

All figures below are from the existing Stage-C pilot and its Actions logs, primarily runs 51314317007, 51326550071 and 51331513253. They are not results from a new test.

| System | Test WER | Test CER (no spaces) | Notes |
|---|---:|---:|---|
| Original GigaAM-He acoustic checkpoint | 79.6721% | 32.7237% | Baseline on the existing 73 clips |
| Adapted GigaAM-He, greedy | 58.2295% | 21.5056% | 80-step acoustic pilot; no new weight change in WS4 |
| Adapted GigaAM-He + transcript-only CTC Beam | 49.1148% | 19.6604% | Decoder-only; same 73 clips |
| Adapted GigaAM-He + expanded canonical-text CTC Beam | 47.4754% | 18.7622% | Decoder-only; same 73 clips; selected LM weight 0.4 |

The expanded canonical text corpus contained 145,588 Hebrew text segments from 207 selected works. Its exact text-file SHA-256 was 66cb2cba10cc3363aba6d3c6257f24b20c3593a10a84f3ad5392a8c49a555d11; attribution and license-filter reports are retained in the experiment artifact. This remains a decoder/language-model result, not a new acoustic-weight result.

### CTC configuration

The selected canonical-text decoder used:
- beam_width=16
- token_topk=24
- lm_order=4
- lm_alpha=0.1
- validation-selected lm_weight=0.4
- word_boundary_bonus=0.0

decode_gigaam_ctc.py locks the configuration from Validation and checks that the exact train manifest and optional canonical-text corpus hashes match before test decoding. The 0.4 weight is not selected from test results.

### Gimmel result and decision

In the latest canonical CTC + Gimmel workflow (run 51331513253):
- Validation CTC baseline: WER 49.75%, CER 19.0425%.
- At Gimmel score margin 4.0: WER 48.875%, CER 20.3842%.
- All other tested margins regressed both metrics.
- No margin passed the dual-metric rule, so gimmel_enabled=false, no correction was applied on test, and the original CTC Beam text was preserved.

This is the intended safe behavior. The earlier Gimmel experiment on transcript-only CTC also selected margin 4.0 by WER but increased CER; on its old test it worsened both WER and CER. Gimmel is not approved for automatic correction.

### Runtime and domain reporting

Approximate GitHub Actions wall time from logged step timestamps:
- Earlier CTC validation search: about 151 seconds; locked test decode: about 58 seconds.
- Expanded-corpus CTC validation: about 232 seconds; locked test decode: about 107 seconds.
- Latest Gimmel validation scoring and margin decision: about 63 seconds.

These are runner wall-clock step intervals, not isolated decoder latency or client-side editor latency. The historical CTC reports provide aggregate WER/CER but not per-clip p50/p95 latency. A new reference-free inference runner and post-inference scorer now record WER/CER globally, by domain and recording, plus per-system p50/p95 inference latency. No fresh human-reviewed test has yet been scored through them.

The existing CTC comparisons use the same old 73 audio IDs. The latest Gimmel run did not apply Gimmel to the test set because the Validation gate failed.

## 2. Fresh human-reviewed test — current blocker

The existing import examined 8,286 Portal source rows, accepted 434 recordings and produced 694 timestamp-aligned chunks totaling 2.2526 hours. The resulting split had 549 train chunks, 72 validation clips and 73 test clips. The importer report explicitly recorded labels_verified_by_operator=false. In addition, the 73-clip test was already inspected during earlier experiments.

Therefore, the existing set cannot satisfy the new-test requirement.

### New fail-closed gate added

Files:
- lab/asr_stage_c/verify_human_reviewed_test.py
- lab/asr_stage_c/test_verify_human_reviewed_test.py

The validator requires:
- Explicit train, validation and test partitions.
- Unique audio IDs and audio contents.
- Recording-disjoint partitions; optional speaker-disjoint enforcement.
- Explicit dataset/source/license and rights_confirmed=true.
- Real audio files whose SHA-256 matches the manifest.
- For every test label: non-empty reference, matching reference SHA-256, human_review.status=approved, reviewer ID, timezone-aware review timestamp and an allowed human-review method.
- Explicit confirmation that the reviewer listened to the complete clip, checked the transcript against the audio, and did not see the ASR suggestion.
- The review record must bind to the exact audio and reference hashes.

On success, the tool writes:
1. test_audio_only.jsonl — contains IDs, paths, durations, domains and hashes, but no reference text; use this for inference.
2. test_references_for_scoring_only.jsonl — contains the human-approved reference and audit evidence; use only after predictions are frozen.
3. human_review_gate_report.json — records split counts, domain counts, recording-disjoint status and hash-verification status.

The validator is a gate, not a human reviewer. No fresh audio has yet been submitted through this gate, and no label is being claimed as human-reviewed until the required evidence exists. The actual confirmatory test is therefore BLOCKED pending audio selection and a human audit.

## 3. Editor source retrieval and preservation

Existing source retrieval code and tests provide:
- Exact-reference lookup with no guessing of near matches.
- Rejection of ambiguous reference aliases.
- SHA-256 validation and immutable verified source records.
- Read-only display of exact source text, edition and license.
- Exact-copy action.
- A missing-source message, with the copy button disabled and source output hidden.
- No mutation of the document during source lookup/copy.
- A source-integrity policy that blocks text-changing operations on a verified exact source.

The existing browser-extension Chromium run 52824843590 passed on a controlled fixture. Its prior browser test checked real clipboard copy for the Tanach XML path and verified that the editor fixture remained unchanged, but it did not yet exercise Public Domain panel clipboard copy and missing-source behavior in Chromium.

The smoke test has now been extended to:
- Copy the exact approved Public Domain source and compare the real clipboard bytes with the source text.
- Search an unavailable Public Domain reference and verify that the output is hidden and copy is disabled.
- Verify the editor text remains unchanged through both operations.

The strengthened Chromium run 52831769611 passed. Its output explicitly recorded pdExactSourceCopy=true, pdMissingSourceRejected=true and editorUnchanged=true. It also re-verified the Tanach XML copy path and the isolated extension package. This demonstrates the isolated extension on its fixture, not installation inside the proprietary external editor. No external editor file is modified.

## 4. Changes made in this WS4 branch

- Strengthened browser_extension/browser_extension_smoke_test.cjs for exact PD source copy and missing-source behavior.
- Added verify_human_reviewed_test.py and its eight focused unit tests.
- Added infer_human_reviewed_audio_only.py: accepts only the gate's audio-only manifest, verifies each audio SHA-256, runs base GigaAM, adapted greedy and validation-locked adapted CTC Beam, and writes per-clip latency plus a hash-bound inference report. It never reads test references.
- Added score_human_reviewed_predictions.py: verifies the frozen prediction hash and exact audio IDs before opening the separate references file; reports WER/CER globally, by domain and recording, plus p50/p95 latency.
- Added test_human_reviewed_inference_scoring.py with nine focused tests for reference separation, audio integrity, prediction hashing, paired scoring and latency.
- ASR validation run 52833658059 passed: 64 tests total (up from 55) and compileall succeeded.
- Browser extension run 52831769611 passed, including exact Public Domain copy, missing-source rejection and editor-unchanged assertions.
- Torah sentence-learning / read-only permission CI run 52831769447 also passed.
- No model selection changes.
- No training, LoRA, optimizer, acoustic checkpoint, Gimmel weight, or model-weight changes.
- No production editor or main change.

## 5. Reference-free inference and post-inference scoring

The technical path from the reviewed manifest to paired scoring is now implemented and CI-verified:

1. Run verify_human_reviewed_test.py on a new recording-disjoint test with at least 20 human-reviewed clips. Do not proceed unless the gate passes.
2. Run reference-free inference using only test_audio_only.jsonl:

   python lab/asr_stage_c/infer_human_reviewed_audio_only.py --manifest fresh_test_gate/test_audio_only.jsonl --base-checkpoint BASE.ckpt --adapted-checkpoint ADAPTED.ckpt --train-manifest TRAIN.tsv --locked-config VALIDATION_SELECTED.json --output-predictions fresh_test_gate/predictions.jsonl --output-report fresh_test_gate/inference_report.json --device cuda

   Add --extra-text RIGHTS_CLEARED_TEXT.txt only when that exact corpus was part of Validation selection. The script compares base greedy, adapted greedy and adapted CTC Beam using Validation-locked settings. Gimmel remains bypassed.
3. After the inference file is written, retain it unchanged. Then score against the separate reference file:

   python lab/asr_stage_c/score_human_reviewed_predictions.py --audio-manifest fresh_test_gate/test_audio_only.jsonl --references fresh_test_gate/test_references_for_scoring_only.jsonl --predictions fresh_test_gate/predictions.jsonl --inference-report fresh_test_gate/inference_report.json --output fresh_test_gate/score_report.json

   The scorer checks the audio-manifest hash, prediction-file hash, exact IDs, audio hashes and reference hashes before producing WER/CER, S/D/I, domain, recording and p50/p95 latency reports.
4. Do not tune any parameter on this test. Gimmel remains disabled unless it passes both WER and CER on Validation.
5. Keep the external editor unmodified and uninstalled until its owner grants permission for that specific integration.

## 6. Remaining blocker

A fresh audio set and genuine human review are still required. The new tools and CI tests do not create human review or prove model quality. The old 73-clip results remain non-confirmatory.

## Final status

- CTC research: measured pilot improvement on old test; not confirmatory.
- Gimmel: safely bypassed by current dual-metric Validation gate.
- Fresh human-reviewed audio benchmark: blocked; validator, reference-free inference, post-inference scorer and CI tests are ready, but no new audio set has passed human review.
- Read-only source retrieval: automated Node/Chromium fixture checks passed, including PD exact-copy and missing-source behavior; actual proprietary-editor E2E remains unverified.
- Proprietary editor E2E: not verified and not authorized.
- Production/main: untouched; main was checked at 87ade0f988e725881e3b2f0e16c33061d462707e.
- Model weights: unchanged by this WS4 work. No model inference on the fresh benchmark has been run.


## 7. Fresh audio source investigation — 30 December 2026

A new Portal dataset candidate was found in the Hugging Face dataset catalog:

- Dataset: \`portal-daf-yomi/portal-daf-yomi-parakeet-talmud-dataset\`
- Dataset revision observed: \`e3cfb824f4fee0640a87465d1b88955449553e28\`
- Created: 21 December 2026; last modified: 29 December 2026.
- Declared license: CC-BY-4.0.
- Data: Hebrew Talmud lesson audio slices (maximum 30 seconds), plain text and metadata fields including \`source\`, \`source_id\`, \`entry_id\`, \`seek\`, \`duration\`, and quality alignment information.
- Access: manual gating. The connected Hugging Face account used for this investigation was denied Dataset Viewer access and was instructed to request access from the dataset page.

Important split warning from the dataset card: slices are independent samples, so neighboring slices from the same lesson may land in different splits. Its supplied split names therefore do NOT establish recording-disjoint separation. Any candidate test must regroup all rows by \`source_id\` (and preserve \`source\`/entry identifiers) across all available splits before selecting new recordings.

Before this source can become a confirmatory test:
1. Obtain owner-approved access to the exact dataset revision above.
2. Inspect all available split metadata and enumerate every \`source_id\` before selecting candidate rows.
3. Cross-check all candidate \`source_id\`, \`source\`, \`entry_id\` and audio hashes against the complete old Stage-C import, including train, validation and old test—not only the old 73 test clips.
4. Exclude any lesson/source with ambiguous identity or any overlap. Do not rely on the provided test split alone.
5. Retain only decodable 0.5–20 second chunks for the selected GigaAM recipe, or implement and validate a separate silence-aware chunker.
6. Create a pending human-review queue. Keep the original transcript as an unapproved draft; do not put it in the inference manifest. No row may receive \`approved\` until a reviewer listens to the entire clip with ASR suggestions hidden and confirms/corrects every word.
7. Pin the exact dataset revision, preserve CC-BY attribution and source provenance, and verify the underlying source rights before setting \`rights_confirmed=true\`.

Additional Portal evaluation candidates:
- \`portal-daf-yomi/portal-daf-yomi-evaluation\`: created 16 May 2026; CC-BY-4.0; auto-gated; complete lesson audio with transcript and VTT timestamps, metadata includes lesson ID, teacher/speaker identifier and daf.
- \`portal-daf-yomi/portal-daf-yomi-evaluation-il\`: created 3 June 2026; CC-BY-4.0; auto-gated; complete lesson audio with transcript and Israeli accent.

Both evaluation sets are also access-gated for the connected Hugging Face account. Their source identities and overlap with the existing Stage-C import have not been checked; they remain secondary candidates, not approved test material.

No audio or references were downloaded from these gated datasets in this investigation. No candidate was marked reviewed or approved. This source discovery does not change the benchmark status: the fresh confirmatory set remains BLOCKED pending authorized access, overlap audit and human review.


### Actual access-probe results (corrected dataset IDs)

The initial bounded probes used two obsolete Portal dataset aliases (\`portal-daf-yomi-whisper-training\` and \`portal-daf-yomi-whisper-dataset\`); those returned \`DatasetNotFoundError\` and are not evidence about the current repositories.

The probe scripts were corrected to inspect the three current candidates:
- \`portal-daf-yomi/portal-daf-yomi-parakeet-talmud-dataset\`
- \`portal-daf-yomi/portal-daf-yomi-evaluation\`
- \`portal-daf-yomi/portal-daf-yomi-evaluation-il\`

Verified runs:
- Authenticated probe [52834962311](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52834962311) and its rerun [52834967997](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52834967997): all three repositories were identified as gated; the existing GitHub Actions \`HF_TOKEN\` credential was not authorized. \`rows_checked=0\` for every candidate.
- Anonymous probe [52834968042](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52834968042): all three repositories require authentication; \`rows_checked=0\`.
- The probe code inspected at most three examples per available split and wrote neither audio bytes nor transcript content. No source data was downloaded.

The probe scripts now use the actual current repository IDs and inspect available split names/metadata without retaining content. The probe workflows have been returned to manual dispatch only after this bounded investigation.

**Current blocker is explicit:** the connected Hugging Face account and the separate GitHub Actions token both lack access. Access must be requested/approved by the dataset owner, and the GitHub Actions token must be authorized too. Until then, the new Portal data remains an identified but inaccessible candidate; no review queue can be built from it.


## 8. User-reported Portal approval — access verification and overlap audit preparation — 30 December 2026

The user confirmed that approval has been granted. The runtime was checked immediately rather than assuming that the approval had propagated:

- Connected Hugging Face account: \`keren123mor\`.
- GitHub Actions \`HF_TOKEN\` identity was checked through Hugging Face \`whoami-v2\` without logging the token; it also resolves to \`keren123mor\`.
- Authenticated verification run [52836993268](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52836993268) completed successfully as a probe, but the actual dataset reads were denied for all three repositories as still gated. \`rows_checked=0\` for each candidate.
- The connected Hugging Face integration can read public repository metadata and the root file listing, but \`hf_dataset_structure\` / row access still returns “this account has not been granted access.”
- No audio, transcript rows or training data were downloaded.

Thus the user's reported approval and the current Hub authorization response do not yet agree. The next access check must confirm that the owner approval is active for \`keren123mor\` specifically and that the grant has propagated to the token. The importer must not run until a real dataset row can be read. Do not use an alternate account, credential or download route to evade the gate.

### Old-to-new recording overlap auditor added

Files:
- \`lab/asr_stage_c/audit_portal_source_overlap.py\`
- \`lab/asr_stage_c/test_audit_portal_source_overlap.py\`

The auditor requires all three old split manifests (Train, Validation and Test) and a metadata export from the new Portal dataset. It checks exact source strings, source/recording IDs, entry IDs, stored/reconstructed recording hashes and exact audio SHA-256 where available. It groups all new slices by \`source_id\` so slices from the same lesson cannot be split apart.

The auditor is deliberately fail-closed: any exact match becomes \`overlap_detected\`; missing identity becomes \`pending_missing_identity\`; and a non-match remains \`pending_crosswalk_required\`. It never treats differing IDs alone as proof of independence and never marks a clip eligible for human review. The report records \`no_overlap_claimed=false\` and \`ready_for_human_review=false\` until an authoritative source crosswalk is provided.

CI [run 52837489002](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52837489002) passed **72/72 tests** and \`compileall\`. A first test attempt found a missing test fixture; that fixture was corrected, and the subsequent run passed.

### Current stop/go

- GO: source-overlap audit code and tests; reference-free inference/scoring tooling; source retrieval fixture tests.
- BLOCKED: reading the new Portal dataset rows, old/new identity crosswalk, overlap audit on real data, human-reviewed test queue, confirmatory ASR inference.
- No model or weight change; no production deployment.
- \`main\` is currently verified at \`87ade0f988e725881e3b2f0e16c33061d462707e\`.


## 9. Recovered original Stage-C identity inventory — 30 December 2026

The exact original Stage-C data artifact was recovered from workflow run \`51290229063\`:

- Artifact: \`portal-gemara-stage-c-data\`, artifact ID \`17642664600\`, original archive size 234,694,090 bytes.
- Source dataset: \`portal-daf-yomi/daf-yomi-whisper-talmud-reading-1\`, declared CC-BY-4.0.
- Original import manifest SHA-256: \`838f34930090d9c0e6275de892059698ca6602d398995bdb4bbdb43bf133bf8a\`.
- Exact old split manifests:
  - \`train.tsv\`: 549 clips / 348 recordings; SHA-256 \`8eea8b2fcb1ede61d4f403002b22eeeb046fd8ecc5e0898806ee592ddcb41c77\`.
  - \`val.tsv\`: 72 clips / 43 recordings; SHA-256 \`dad008409ba31e8073f7e9eb26be97a3c0e5444e223b7f888c6161788ba9ff55\`.
  - \`test.jsonl\`: 73 clips / 43 recordings; SHA-256 \`52281c7dba16cb885fc49a2e756e91dcbf3f741c2789a3f349304617000eaa10\`.
- Full import manifest: 694 segment rows, 434 distinct recording IDs, 434 source-entry IDs and 434 original-source audio SHA-256 values. Every recording/source entry belongs to exactly one old split; split recording/source overlap is zero.
- The original import JSONL includes \`recording_id\`, \`source_entry_id\`, \`source_audio_sha256\`, \`source\`, dataset and segment timing. These fields are absent from the reduced Train/Validation TSVs and old Test JSONL, so the full import manifest is necessary for the strongest old/new comparison.
- The recovered archive includes the original WAV chunks. The generated local metadata-only identity index contained 694 rows and 694 unique chunk WAV SHA-256 values; it contained no transcript or audio bytes and was not committed as raw dataset content.

The auditor now accepts \`--old-import\` and compares:
- old/new \`source\`, \`source_id\`, \`recording_id\`, \`source_entry_id\`;
- exact source-audio SHA-256 and exact audio-chunk SHA-256 where supplied;
- old Stage-C reconstructed recording hashes.
Non-matches remain pending; they do not prove independent source identity.

Recommended command once the new Parakeet metadata export is available:

\`\`\`bash
python lab/asr_stage_c/audit_portal_source_overlap.py \\
  --old-train old-stage-c/splits/train.tsv \\
  --old-validation old-stage-c/splits/val.tsv \\
  --old-test old-stage-c/splits/test.jsonl \\
  --old-import old-stage-c/portal_gemara.jsonl \\
  --new-manifest new-portal/parakeet_metadata.jsonl \\
  --output new-portal/overlap_report.json
\`\`\`

CI [run 52838380677](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52838380677) passed **75/75 tests** and compileall after the original-import matching changes.

### Fresh dataset access — still not confirmed

The user reported that approval was granted. The connected Hugging Face account and the GitHub Actions token both identify as \`keren123mor\`, but the most recent authenticated row probe still returned a gated/not-granted error for all three current Portal repositories, with zero rows read. Public metadata visibility is not row-level authorization. No new audio or transcript was imported. Re-run the access probe once the Hub confirms that this exact account can read a row.


## WS4 update — recovered Stage-C split-integrity verification — 30 December 2026

Added:
- `lab/asr_stage_c/verify_stagec_split_integrity.py`: fail-closed reconciliation of the original import manifest against Train / Validation / Test, with exact WAV SHA-256 verification where audio is available.
- `lab/asr_stage_c/test_verify_stagec_split_integrity.py`: seven regression tests for clean split pass, recording/source-entry/source-audio leakage, missing or extra chunks, identity mismatch and duplicated chunk paths.
- `lab/asr_stage_c/recovered_stagec_integrity_report_2026-12-30.json`: report from the recovered original artifact.

Actual recovered artifact result:
- **694/694** original import rows reconciled one-to-one with split manifests.
- Split counts: Train **549**, Validation **72**, Test **73**.
- **694/694** audio files hashed; **694** unique WAV SHA-256 values.
- All 694 rows have dataset, source, recording ID, source-entry ID and original source-audio SHA-256.
- **434** unique recordings, source-entry IDs and source-audio hashes.
- Zero missing or extra split paths, zero cross-split collisions and zero identity mismatches.
- Recording, source-entry and source-audio separation: PASS.
- Speaker separation: **unknown**, not inferred; speaker IDs are absent.

Local verification: seven new unit tests passed, and the integrity verifier passed against the full recovered archive. This checks the old baseline only; it does not turn the old 73-clip test into a fresh confirmatory test and does not change model weights.

Next: use this integrity-verified old baseline as the overlap reference once a real row can be read from the new Portal dataset. Current access remains blocked until Hub row-level permission is observed.



## WS4 update — Hebrew audio-source alternatives reviewed — 30 December 2026

- Added `lab/asr_stage_c/AUDIO_SOURCE_ALTERNATIVES_2026-12-30.md` with a source-by-source review, pinned metadata and licensing gates.
- Best currently available open fallback: Google FLEURS Hebrew `he_il`, pinned to revision `70bb2e84b976b7e960aa89f1c648e09c59f894dd`, CC-BY-4.0, 3,242 train / 328 validation / 792 test examples; official card/paper describe split speaker disjointness and prompted read speech.
- The FLEURS Dataset Viewer rejected row retrieval in this pass. Parquet file listings and sizes were verified, but no audio or transcript rows were downloaded. It is only a general-Hebrew read-speech diagnostic candidate, not a replacement for a Torah-domain test; source overlap with GigaAM-He's disclosed HebDB/ivrit.ai training sources is not yet conclusively audited.
- Campus IL (75,924 rows / 152h), KAN (10,000 rows) and Coursera lack clear explicit licenses/provenance in their cards; all remain excluded/pending.
- YodaLingua Hebrew has a disclosed CC-BY-4.0 card (45,877 clips / 120.3h / 2,226 speakers) but is manual-gated and unavailable to the connected account. It remains a possible auxiliary source only if access is granted.
- Existing HebDB and ivrit.ai/crowd-transcribe-v5 are already disclosed GigaAM-He adaptation sources and are not independent holdout candidates.
- No candidate audio was imported, no review queue was created, no weights changed and no production/main files were modified.
- Next: retain Portal as preferred Torah-domain source; when row access becomes real, run overlap audit first. FLEURS may be prepared separately as an external read-speech diagnostic only after its Parquet data can be retrieved, overlap checks are complete and human-review gate is met.



## WS4 correction — FLEURS layered rights and Portal access retry — 30 December 2026

- New source review: FLEURS card says the corpus is built from FLoRes dev/devtest sentences. FLEURS declares CC-BY-4.0; the upstream FLoRes-101 source identifies the underlying sentence corpus as CC-BY-SA-4.0.
- Corrected eligibility: do not treat audio+reference as a single CC-BY-4.0 item. Keep separate audio and source-text rights fields; full paired corpus stays `pending_rights_review`. No automated `rights_confirmed=true` for FLEURS.
- FLEURS is still only a general read-Hebrew diagnostic candidate, not Torah audio; no audio/text data was downloaded, and source overlap with GigaAM-He's disclosed adaptation sources remains unverified.
- Direct row-read retry was run for all three Portal candidates under authenticated account `keren123mor`; Parakeet, Evaluation and Evaluation-IL all remain gated/not-granted. Zero rows read.
- No model or weights changed; no data imported; main/production unchanged.



## WS4 update — exact-domain shiur and alternate Hebrew sources — 30 December 2026

- Found exact-domain lead `yaacovgg/shiur-clips-flac`, pinned at `0fe106fc0a9dc776c4def06b72f958a2a160d311`, approximately 99.9 GB with many FLAC folders. It has no license tag, no README/LICENSE and no usable audio/text mapping in Dataset Viewer (only 50 text rows). Status is `pending_rights_and_provenance`; do not import until uploader permission, explicit license, provenance and transcript mapping are supplied.
- Knesset panel-hq is a secondary general-Hebrew candidate, CC-BY-SA-4.0, 40.8 h / 10,972 clips per card; session-disjoint by date per speaker but not speaker-disjoint. Filter metadata returned 2,463 test rows marked hq and 0.5–20s. Not Torah-domain; labels are aligned/filtered but not human-reviewed; audio overlap against GigaAM-He training sources remains pending.
- YodaLingua-preview exposes 100 Hebrew samples (63 speaker IDs, 50/50 gender values), but its card says transcripts are ASR-generated. The card's claim that attribution is not required conflicts with its CC-BY-4.0 tag. Keep `pending_rights_review`; audio-only review queue is a possible later use.
- FLEURS remains pending layered license review (audio CC-BY-4.0; FLoRes-derived text source CC-BY-SA-4.0).
- Portal Parakeet/Evaluation/Evaluation-IL direct row-read retry still returned gated/not-granted for `keren123mor`; zero rows read.
- No candidate audio/transcript imported; no human labels approved; weights and main/production unchanged.



## WS4 update — shiur-clips manifest recheck — 30 December 2026

A bounded read-only recheck corrected the earlier assumption that the candidate had no transcript/audio mapping:
- The pinned public dataset `yaacovgg/shiur-clips-flac` contains a 119,704,687-byte `manifest.csv` with `shiurid,wav_path,text`, plus `test_shiurim.txt` with 50 shiur IDs.
- In a sampled folder, the FLAC chunk names correspond by ID/index pattern to manifest WAV paths; the WAV-to-FLAC mapping has not been proven by content hashes or a full-tree audit.
- One test-list ID (`822308`) has a FLAC directory. The full 50-ID split coverage/exclusivity against manifest and audio tree remains unverified.
- The inspected text sample is English-led with Hebrew phrases/transliterations; this does not establish corpus-wide language proportions and is not a primary Hebrew ASR benchmark.
- No license metadata, README or LICENSE was found. Original recording/source permissions and transcript rights are still unknown.

Decision remains fail-closed: `pending_rights_and_provenance`. No audio was downloaded; no data imported; no transcript approved; no source-overlap audit or human audio review performed. No model weights or `main` changed. Full evidence and mandatory gates: `lab/asr_stage_c/SHIUR_CLIPS_CORPUS_AUDIT_2026-12-30.md`.
## WS4 update — shiur-clips owner/contact and Viewer check — 30 December 2026

- Rechecked live HF repository metadata at pinned revision `0fe106fc0a9dc776c4def06b72f958a2a160d311`: public/ungated, still no declared license.
- Uploader profile exposes no public bio or social/contact links; the dataset has no public discussion threads.
- Dataset Viewer exposes only one `default/test` split with 50 rows and one string `text` column. This is distinct from the 50 shiur IDs in `test_shiurim.txt`; correspondence is not established.
- No public permission response/contact route was found in the checked HF surfaces. Rights and source provenance remain blocked.
- Decision unchanged: `pending_rights_and_provenance`; no audio download, import, training, scoring, or publication. No weights, production files, or `main` changed.
## WS4 update — Torah text-corpus and adjacent-model search — 30 December 2026

- Found gated `thechanster/yeshivish-ai-bavli-source-library`: README claims 899,656 reference-addressed text segments (789,603 Hebrew/Aramaic; 110,053 English), 1,750 editions / 1,229 works, with source and license metadata. The connected account is denied access; no rows/files read; no aggregate license declared. Potential source-memory/retrieval lead only, pending access and per-source rights audit.
- Found `NHLOCAL/otzar-hatorah`: public, dataset tag declares CC-BY-4.0, Dataset Viewer reports 9,306 rows. Its own card says it aggregates approximately 12,000 Word/PDF documents from many authors/institutions; no document-level permission ledger or blanket relicensing evidence was found. Keep rights/provenance pending.
- `TheRabbiGaon/otzar-hatorah` is a mirror/duplicate of NHLOCAL (commit message explicitly says “Duplicate from NHLOCAL/otzar-hatorah”); do not count it as an independent corpus.
- `staviv/Torah-reading-data--alignment-and-slicer` describes a Torah-reading/te'amim alignment pipeline and reports 337h in its README, but GitHub tree contains code/text experiments, no audio corpus, and no root LICENSE. Its acquisition script downloads from YouTube; public availability is not permission. Not a Hebrew shiur audio source.
- `shimonkolodny/whisper-torah` is Apache-2.0 model packaging for English Yeshivish shiurim with Hebrew/Aramaic transliterated into Latin characters; card says references are not fully human-checked and discloses no training dataset. Not compatible with Hebrew-script ASR.

No data or labels imported; no model weights changed. Full audit: `TORAH_TEXT_CORPUS_CANDIDATES_2026-12-30.md`.
## WS4 rights correction — Otzar HaTorah source corpus — 30 December 2026

A direct read of `NHLOCAL/The-Digital-Genizah` on branch `alonim` confirms its README's explicit legal boundary: Apache-2.0 covers only code/scripts, while every externally sourced book/article/pamphlet has separate rights and users must verify them. The README names Gmach Otzar HaTorah as a source. Its Gmach processing script expects a separate local archive directory; the inspected Gmach subtree contains no original documents or item-level permission register. Thus the HF `CC-BY-4.0` card tag is not sufficient proof of authority to license all 9,306 source documents. Reclassify as `blocked_pending_original_rights`; no ingestion/training until written custodian authorization or authoritative per-source license records are supplied. TheRabbiGaon mirror inherits the same blocker.

Evidence and exact source links: `lab/asr_stage_c/TORAH_TEXT_CORPUS_CANDIDATES_2026-12-30.md`. No data or weights changed.
## WS4 source lead — Dafyomi.org downloadable archive — 30 December 2026

- The Dafyomi.org FAQ says the main archive is Rav Dovid Grossman's English Daf Yomi shiurim, originally recorded 1985–1992; users may download and share at no charge with source acknowledgement.
- The download page says recordings are resliced into one-amud-per-file MP3/WMA/Real files.
- This is not explicit ML-training/model-derivative permission; no ASR training or dataset redistribution should occur without a written clarification. No machine-readable human transcripts were found.
- Because the lessons are English, this is only a possible separate English/Yeshivish terminology diagnostic, not a substitute for a Hebrew Gemara benchmark.
- Status: `pending_training_permission_and_transcripts`. No audio downloaded or labels created.
## WS4 quality-gate correction — at least 20 independent test recordings — 30 December 2026

A review of the fresh-test gate found that the previous operational command required 20 test clips but did not enforce 20 distinct recording/source groups. This could allow many clips from only a few recordings to satisfy the numeric sample-size gate.

Corrected in the research branch:
- `verify_human_reviewed_test.py` now accepts `min_test_recordings` and rejects fewer than the requested number of distinct `recording_hash` values in Test.
- CLI adds `--min-test-recordings`, default 20 (fail-closed operational default).
- The documented fresh-test command now specifies both `--min-test-clips 20` and `--min-test-recordings 20`.
- `test_verify_human_reviewed_test.py` adds a regression test proving that a single recording cannot satisfy a two-recording minimum even when all other human-review requirements pass.

This change strengthens the independent-source sample-size gate; it does not create any new audio or labels. CI is expected from the Stage-C validation workflow triggered by the code push. No model weights, production files or `main` changed.
The independent-recording gate change is CI-verified: [Stage-C run 52845865609](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52845865609) completed successfully on the WS4 branch after the code and protocol changes. The workflow executed the full Stage-C unit-test suite and `compileall`. No benchmark data or weights changed.
## WS4 update — source-indexed Torah cantillation corpus found — 30 December 2026

A new source was found for a distinct Tanakh-reading/cantillation lane:
- Commons category `Torah and Haftarah cantillation by Asael`: 1,124 files (the category listing is partial); parent source description says the same reader recorded the Torah and Haftarot in full.
- The `Vayavinu Bamikra` Wikisource index maps each listed recording to reader, melody, pronunciation and exact verse range. The Bereshit page sample includes multiple readers for the same aliyah (Asael, Nahum, Orel Zion, Itamar Malka), with verse references.
- Sample Commons file licenses vary: several CC BY-SA 3.0, Nahum's sample also offers CC BY 2.5, and Orel Zion's sample is public-domain-dedicated. Every selected file must be checked individually. The text index page has its own CC BY-SA 4.0 notice.
- Use status: `pending_per_file_rights_and_model_derivative_review`. Need a complete metadata/license ledger, verse-to-text edition reconciliation, file-hash dedupe and legal review of model weights/share-alike before import/training.
- This is **not** Gemara shiur speech; keep separate. No files or audio payloads were downloaded.

Also checked HUJI Corpus of Spoken Hebrew: 30 conversations / ~12 hours total audio / ~230 minutes transcribed / 60 participants. Primary site permits academic research, while a third-party index labels it CC BY 4.0. Rights scope conflict remains; `pending_scope_clarification`. General conversation only, no data imported.

Detailed evidence: `lab/asr_stage_c/WIKIMEDIA_TORAH_CANTILLATION_AUDIO_REVIEW_2026-12-30.md`.
## WS4 update — full Tanakh cantillation source inventory — 30 December 2026

The expanded metadata-only inventory completed successfully on [run 52849733739](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849733739):
- 96 Vayavinu index pages: 54 weekly-parasha, 11 calendar/special readings, 11 Ketuvim, 8 Neviim, 5 Torah-book index pages, 2 Torah text selections, 1 combined-parashot page, 4 other.
- 2,051 mapping rows, 1,867 unique indexed file titles, 2,000 Commons/category union assets.
- 1,913 rows have no explicit verse-range field; 138 have one. 52 mapped assets lack Commons file metadata. 133/1,124 Asael-category files lack a direct Vayavinu mapping.
- 84 duplicate SHA-1 groups, 108 excess filenames among 1,948 files with returned SHA-1.
- Commons labels: CC BY-SA 3.0 1,473; CC BY-SA 4.0 395; CC BY 2.5 67; CC0 7; Public Domain 6; missing 52. All remain unapproved for project training; CC BY-SA model-derivative implications are unresolved.
- Individually checked 13 CC0/PD pages create a candidate queue only: 7 AdoniTzedek Lech Lecha sequential aliyot, 5 Nombody Chukat first-aliyah tradition variants and 1 Orel Zion Bereshit first aliyah. Only Orel has an exact verse span in the source index. Keep the sequential set and first-aliyah variants grouped against split leakage.

No audio payloads were downloaded, no text/audio rows imported, no labels approved and no model weights changed. Full details and item-level links: `WIKIMEDIA_TORAH_CANTILLATION_INVENTORY_RESULTS_2026-12-30.md` and `WIKIMEDIA_TORAH_CANTILLATION_PERMISSIVE_CANDIDATES_2026-12-30.md`.
Machine-readable shortlist: `lab/asr_stage_c/WIKIMEDIA_TORAH_CANTILLATION_CANDIDATE_QUEUE_2026-12-30.jsonl` (13 rows; every row remains pending / not approved).
## WS4 correction — source-index details versus exact verse references

The original parser overclassified every nonempty fifth template field as an exact range. This is corrected in the current metadata inventory. Across 2,051 rows, 1,913 have no details and 138 have details; only 34 rows contain verse spans (43 spans total: 24 standalone, 5 embedded in notes, 5 multi-span). 51 rows are chapter-only labels, 11 descriptive boundaries, and 42 free-text notes/other. Multiple spans must be preserved. This means only one of the 13 CC0/PD shortlist items (Orel Zion Bereshit) currently has an explicit span, and no range is assumed from aliyah labels. Corrected workflow [52851005819](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52851005819), 9 parser tests passed.
## Additional Tanakh audio source candidates

The corrected inventory also surfaced 67 CC BY 2.5 file assets with distinct Commons SHA-1s (69 index mappings, across 13 pages). 65 Commons uploaders are `Nevuchadnezzar` and 2 `Berlowitz`; uploader and reader identities must be kept separate. Only seven of these files have explicit verse spans in the index, all seven sequential Bereshit aliyot under the Nahum label. File-page and author/permission checks are still pending.

A separate Dovi Samuel series has 10 mapped audio files under CC BY-SA 4.0 metadata, with explicit one- or multi-span reading notes. They are one reader's first ten daily units of a Samuel reading schedule; keep them together as a book/source lane and resolve share-alike/model-derivative implications before use. Neither track supplies a 20-recording blind benchmark at this point.
