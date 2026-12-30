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
