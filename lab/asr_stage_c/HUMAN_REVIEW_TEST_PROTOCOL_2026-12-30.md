# Protocol — human review of a fresh ASR test set

Date: 30 December 2026
Scope: ASR research only. The selected models remain unchanged.

## Purpose

The old 73-clip Stage-C test is previously inspected and its transcripts were not fully human-re-audited. Do not reuse it as a confirmatory test. A fresh test must consist of new, recording-disjoint audio and labels checked by a human against the entire audio clip.

## Human review requirements

For every proposed test clip, the reviewer must:
1. Listen to the complete audio, not only an ASR excerpt.
2. Check every word in the reference transcript against the audio and correct omissions, insertions and substitutions.
3. Review without seeing the model's suggested transcript.
4. Record a stable reviewer ID, review timestamp with timezone, review method, audio SHA-256 and reference SHA-256.
5. Mark the row approved only after completing the review.

Do not mark a row approved based only on a dataset flag such as golden_segments, a source transcription, or model output. Do not use the answer/reference file during inference.

## Required JSONL row fields

Every row needs id, path, duration_seconds, domain, dataset, source, license, rights_confirmed, recording_hash, audio_sha256, and split (train, validation, or test).

For test rows also include:
- reference and reference_sha256
- human_review.status = approved
- human_review.reviewer_id
- human_review.reviewed_at (timezone-aware ISO 8601)
- human_review.method (listen_and_correct, listen_verified_verbatim, or double_review_adjudicated)
- human_review.listened_to_full_clip = true
- human_review.transcript_checked_against_audio = true
- human_review.asr_suggestion_hidden = true
- human_review.audio_sha256 equal to the file's SHA-256
- human_review.reference_sha256 equal to the exact reviewed reference SHA-256

## Gate command

python lab/asr_stage_c/verify_human_reviewed_test.py --manifest fresh_reviewed_manifest.jsonl --audio-root fresh_audio --output-dir fresh_test_gate --min-test-clips 20

A successful run writes two separate files:
- test_audio_only.jsonl — input to ASR inference; contains no transcript.
- test_references_for_scoring_only.jsonl — reference text and review evidence; do not pass to inference.

The gate rejects duplicate IDs/audio, missing audio, wrong hashes, missing rights confirmation, incomplete human review, recording leakage and missing splits. Add --require-speaker-disjoint only when stable speaker hashes are available for all partitions.

## After gate success

Freeze the Validation-selected CTC configuration and Gimmel decision before decoding. Run every selected system on the exact IDs in test_audio_only.jsonl. Store predictions by ID. Only after all predictions are frozen, join against the separate scoring references and report WER/CER, error types, per-domain/per-recording metrics and inference wall time. Do not tune thresholds on this test.

Passing the manifest gate proves audit metadata and integrity checks; it does not by itself prove that the reviewer actually listened. The review process must be performed honestly and recorded by the human reviewer.


## Reference-free inference and post-inference scoring

The validated inference runner accepts only the gate-generated audio-only manifest; it rejects reference/transcript fields and verifies each audio SHA-256 again before decoding. It compares the original checkpoint (greedy), adapted checkpoint (greedy), and adapted checkpoint with the CTC Beam configuration selected on Validation. Gimmel remains bypassed.

Example inference command:

\`\`\`bash
python lab/asr_stage_c/infer_human_reviewed_audio_only.py \\
  --manifest fresh_test_gate/test_audio_only.jsonl \\
  --base-checkpoint BASE.ckpt \\
  --adapted-checkpoint ADAPTED.ckpt \\
  --train-manifest TRAIN.tsv \\
  --locked-config VALIDATION_SELECTED.json \\
  --output-predictions fresh_test_gate/predictions.jsonl \\
  --output-report fresh_test_gate/inference_report.json \\
  --device cuda
\`\`\`

Add --extra-text RIGHTS_CLEARED_TEXT.txt only when the exact text corpus hash is included in the Validation-selected CTC configuration. The inference report records the audio-manifest, checkpoint, selected-config and prediction-file hashes, confirms reference_used=false, and records per-system inference times.

Only after predictions have been written and their hash recorded, score them against the separate reference file:

\`\`\`bash
python lab/asr_stage_c/score_human_reviewed_predictions.py \\
  --audio-manifest fresh_test_gate/test_audio_only.jsonl \\
  --references fresh_test_gate/test_references_for_scoring_only.jsonl \\
  --predictions fresh_test_gate/predictions.jsonl \\
  --inference-report fresh_test_gate/inference_report.json \\
  --output fresh_test_gate/score_report.json
\`\`\`

The scorer refuses changed prediction files, extra/missing IDs, embedded reference text, mismatched audio hashes or incorrect reference hashes. It reports WER/CER and S/D/I globally, by domain and by recording, together with per-system mean/p50/p95 latency.

CI verification on 30 December 2026: [run 52833658059](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52833658059) passed 64 unit tests and compileall. This is tooling/contract verification only; no fresh audio benchmark has been run and no human review has been fabricated.


## Source selection update — Portal Parakeet candidate

Preferred candidate for the next audit queue:

- \`portal-daf-yomi/portal-daf-yomi-parakeet-talmud-dataset\`
- Observed revision: \`e3cfb824f4fee0640a87465d1b88955449553e28\`
- Dataset card: https://huggingface.co/datasets/portal-daf-yomi/portal-daf-yomi-parakeet-talmud-dataset
- Declared license: CC-BY-4.0; manual access gate.
- The dataset stores plain-text aligned slices up to 30 seconds and includes source, lesson/source_id and entry identifiers.

**Do not take its supplied train/validation/test split at face value.** The dataset card explicitly says neighbouring slices from one lesson can be assigned to different splits. Before selecting a test:
1. Enumerate every source_id across all splits and group all slices by source_id.
2. Exclude every group that appears in the prior Stage-C source corpus. Compare against the full prior import/split manifests (train, validation and test), not just the old 73 test examples. Also compare source identifiers, entry identifiers and exact audio hashes.
3. Require stable source/lesson identity. Unknown or ambiguous mapping means pending/reject, not presumed disjoint.
4. Limit test clips to 0.5–20 seconds for the current GigaAM recipe; preserve original audio, transcript draft, source seek and dataset attribution.
5. Create a reviewer queue with all model/ASR suggestions withheld. The source transcript remains a draft until the reviewer listens to the full clip and corrects or confirms it.

A second candidate is \`portal-daf-yomi/portal-daf-yomi-evaluation\` (full lesson audio + transcript + VTT, CC-BY-4.0, auto-gated). \`portal-daf-yomi/portal-daf-yomi-evaluation-il\` is another auto-gated CC-BY-4.0 candidate. Neither has yet been examined for source overlap.

**Access blocker:** the connected Hugging Face account used in this investigation has not been granted access to these gated datasets. Request access to the preferred Parakeet dataset at the link above. The GitHub Actions \`NF_\` secret is a separate credential; after access is granted, confirm that its account also has permission before running any importer.

No gated audio or transcript was downloaded. No human review was fabricated. The audio benchmark remains blocked until access, overlap audit and manual review are complete.


## Verified access outcome — 30 December 2026

The three repositories above were checked using corrected IDs in bounded GitHub Actions probes:
- Authenticated: runs 52834962311 and 52834967997. Each repository is gated; the current GitHub Actions \`HF_TOKEN\` credential is not authorized. Zero rows were read.
- Anonymous: run 52834968042. All three require authentication. Zero rows were read.
- The scripts did not save audio or transcript contents; the probe only records access status, split/schema information and metadata lengths when access is available.

The first probe attempts used obsolete repository aliases and are disregarded. The current scripts now use the three real dataset IDs. Both probe workflows have been restored to manual-dispatch-only after the checks.

**Required access action:** request/obtain approval at the Portal Parakeet dataset page, then ensure the account behind the GitHub Actions \`NF_\` secret is also allowed. The connected Hugging Face account and GitHub token are separate credentials; approval of one does not grant the other. Do not attempt import until both required credentials have legitimate access.


## Old/new source overlap gate — mandatory before human review

The Portal Parakeet dataset's supplied split labels cannot be trusted for recording independence because adjacent slices of one lesson may appear in different splits. First export the new metadata while retaining \`source\`, \`source_id\`, \`entry_id\`, \`seek\`, \`duration\` and audio hashes. Then run the overlap auditor against the complete old Stage-C Train, Validation and Test manifests:

\`\`\`bash
python lab/asr_stage_c/audit_portal_source_overlap.py \\
  --old-train <old-stage-c>/train.tsv \\
  --old-validation <old-stage-c>/val.tsv \\
  --old-test <old-stage-c>/test.jsonl \\
  --new-manifest <new-portal>/parakeet_metadata.jsonl \\
  --output <new-portal>/overlap_report.json
\`\`\`

The tool groups new slices by \`source_id\`, checks exact source/recording/entry/audio-hash matches against every old split, and reports exact overlaps. Importantly, a lack of exact matches is **not** proof of independence: remaining groups are marked \`pending_crosswalk_required\` until an authoritative mapping establishes how Portal \`source\`/\`source_id\` values relate to old recording identities. No pending group enters the review queue.

### Access approval verification

The user reports that access approval has been granted. However, the connected Hugging Face identity and the GitHub Actions token both resolve to \`keren123mor\`, while authenticated dataset row access still returned a gated/not-granted response in run [52836993268](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52836993268). Zero data rows were read. Re-test access only after the approval is effective for this account; do not start the importer based only on the approval message or public repository metadata.

CI for the new overlap auditor: [run 52837489002](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52837489002), 72/72 tests and compileall passed.


## Original Stage-C artifact and complete overlap inputs

The original split bundle is retained as a GitHub Actions artifact:
- Workflow run: \`51290229063\`
- Artifact ID: \`17642664600\`
- Artifact name: \`portal-gemara-stage-c-data\`
- Source dataset: \`portal-daf-yomi/daf-yomi-whisper-talmud-reading-1\`, declared CC-BY-4.0.

Verified original composition:
- Train: 549 segments, 348 recordings.
- Validation: 72 segments, 43 recordings.
- Test: 73 segments, 43 recordings.
- Complete import manifest: 694 segments, 434 distinct recordings, 434 distinct source-entry IDs, 434 distinct source-audio SHA-256 values.
- Recording/source identity is disjoint between all old splits.

The reduced split manifests omit \`source_entry_id\` and \`source_audio_sha256\`. Therefore, the **complete** \`portal_gemara.jsonl\` must be passed to the overlap auditor with all three exact old split manifests:

\`\`\`bash
python lab/asr_stage_c/audit_portal_source_overlap.py \\
  --old-train old-stage-c/splits/train.tsv \\
  --old-validation old-stage-c/splits/val.tsv \\
  --old-test old-stage-c/splits/test.jsonl \\
  --old-import old-stage-c/portal_gemara.jsonl \\
  --new-manifest new-portal/parakeet_metadata.jsonl \\
  --output new-portal/overlap_report.json
\`\`\`

The complete import adds comparisons against original source-entry IDs, original source-audio SHA-256, recording IDs and source strings, in addition to the split-level recording hashes and audio chunk hashes. Even with no exact match, every new group stays \`pending_crosswalk_required\` until source lineage is authoritatively mapped.

The auditor/identity matching tests passed in [run 52838380677](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52838380677), 75/75 plus compileall.

Access reminder: the user reported approval, but actual row reading for \`keren123mor\` still returns a gated/not-granted error in the last authenticated probe. Do not import or assert access until a real row is readable.
## Additional blind-test independence minimum — 30 December 2026

The blind-test gate now distinguishes **number of clips** from **number of independent recordings**:
- Keep `--min-test-clips 20` to require at least 20 reviewed test clips.
- Also require `--min-test-recordings 20` to require at least 20 distinct `recording_hash` groups in Test.
- The CLI defaults to 20 distinct test recordings. The test manifest still has to be recording-disjoint from Train and Validation.
- Multiple chunks cut from the same lesson count as one recording group, not as multiple independent sources.

Updated command:

```bash
python lab/asr_stage_c/verify_human_reviewed_test.py \
  --manifest fresh_reviewed_manifest.jsonl \
  --audio-root fresh_audio \
  --output-dir fresh_test_gate \
  --min-test-clips 20 \
  --min-test-recordings 20
```

The Python function accepts an explicit lower threshold for small unit fixtures; operational CLI runs default to 20 distinct recording groups. A regression test ensures that one recording split into multiple clips cannot satisfy a 20-recording minimum.
CI verification for the independent-recording gate: [Stage-C run 52845865609](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52845865609) completed successfully on the documentation-updated WS4 head; the workflow ran the full ASR Stage-C unit-test suite and `compileall`.
