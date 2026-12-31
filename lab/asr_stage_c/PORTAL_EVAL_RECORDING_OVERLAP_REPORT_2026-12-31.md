# Portal Eval full metadata and old-corpus overlap report
Date: 31 December 2026
Repository: `kerenliron123-collab/GemachStationBuild`
Research branch: `torah-ws4-asr-editor-quality-20261230`
Status: `metadata_export_complete_overlap_audit_with_121_pending_source_groups`

## 1. Metadata-only Eval export — PASS

Source dataset: `portal-daf-yomi/daf-yomi-whisper-talmud-reading-1`  
Config: `default`  
Original split: `eval`  
Declared row total: 437

GitHub Actions:
- Metadata-only Parquet export: [run 53003897774](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53003897774), success.
- Stage-C validation on the same commit: [run 53003897775](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53003897775), success.
- Metadata export artifact: [portal-eval-identity-metadata-only](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53003897774/artifacts/18346001176), artifact ID `18346001176`.

Verified export results:
- 437/437 rows received; 437 unique row indexes.
- Missing row indexes: 0. Duplicate row indexes: 0.
- One Parquet shard (`0000.parquet`), 5 row groups, 437 rows.
- Dataset main revision start/end: `c2471a089ab8035a33201dfa607a88c6e36e7214` (stable).
- Parquet conversion branch revision start/end: `aff6cbf43c844181e38820560594f46cb2e4d0cd` (stable).
- Provisional metadata identity groups: 326, grouped by `source`. This is not a count of acoustically verified recordings.

Projected Parquet columns were:
- `metadata.source`
- `metadata.entry_id`
- `metadata.seek`
- `metadata.duration`
- `metadata.quality_score`
- `metadata.number_of_segments`

HTTP Range support was verified before opening the Parquet shard. The exporter used column projection; it did not read `audio`, `transcript`, or `text` columns, did not request audio bytes, and did not save audio or transcript content. It also did not save signed audio URLs.

No `source_id`, `recording_id`, `recording_hash`, `source_audio_sha256` or local `audio_sha256` was present in the projected Eval metadata. These fields cannot be assumed or synthesized.

## 2. Complete old-corpus baseline used

The previous Stage-C bundle was recovered from run [51290229063](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/51290229063), artifact ID `17642664600`, including all three reduced split manifests and the original 694-row `portal_gemara.jsonl`.

| Old partition | Rows | Unique source groups |
|---|---:|---:|
| Train | 549 | 348 |
| Validation | 72 | 43 |
| Test | 73 | 43 |
| Complete original import | 694 | 434 |

The complete old import also contained:
- 434 unique recording IDs.
- 434 unique source-entry IDs.
- 434 unique original source-audio SHA-256 values.
- All three split manifests were included in the audit input; the full import supplied the original source-entry and source-audio fields omitted from reduced split files.

## 3. Old/new identity overlap

New Eval:
- 437 rows.
- 326 unique `source` values / provisional source groups.
- 326 unique `entry_id` values.
- 437/437 rows have both `source` and `entry_id`.

Exact matches against the complete old import:
- **280 Eval rows** have an exact `source` match in old material.
- The same **280 Eval rows** have an exact `entry_id` match against old `source_entry_id`.
- These are the same matched rows; entry matching did not add another overlap set.
- The matched rows break down by old split source as: Train 225, Validation 25, Test 30.
- These 280 rows belong to **205 source groups** already present in old material.

Remaining candidates:
- **157 Eval rows** did not match old source or entry identifiers.
- They fall into **121 source groups** not present in the old import.
- Every one remains `pending_crosswalk_required`. A failed exact lookup is not proof that a recording is independent; aliases, source renames and missing recording-level keys have not been ruled out.
- Rows without a source/entry identity: 0.

Fail-closed result:
- Row states: 280 `overlap_detected`; 157 `pending_crosswalk_required`.
- Group states: 205 `overlap_detected`; 121 `pending_crosswalk_required`.
- No group is approved as independent.
- No claim of zero overlap or recording-level independence is made.

## 4. Recording, rights and transcript gates

This export is identity metadata only. The source string appears as a source SRT filename; it is not an audio hash and does not prove a unique speaker or recording. The Eval metadata does not contain recording IDs or audio hashes. No new audio was acquired, listened to, or hashed.

The dataset card's CC-BY-4.0 declaration remains a dataset-level rights statement. There has been no per-recording/source attribution and underlying audio rights approval for these 437 rows. The supplied transcript was not read or persisted by this metadata export; it has not been human-verified against the audio. Human-approved references: 0.

Therefore:
- Independent recording hashes approved: 0.
- Rights-cleared Eval recordings: 0.
- Human-reviewed Eval transcripts: 0.
- Blind reviewer packets: 0.
- Eligible fresh Test rows: 0.

The Eval set cannot yet enter Train, Validation or Test. Keep it as a metadata-resolved candidate reserve.

## 5. Metrics and model gates

No inference was run. New WER, CER, S/D/I, per-recording processing time, p50 latency and p95 latency remain unavailable.

The prior Gimmel Validation gate remains blocked:
- WER: 80.44% → 77.06% (improved).
- CER: 32.81% → 32.98% (regressed).
The dual-metric non-regression requirement is not met. Gimmel remains disabled in transcription; no Test tuning occurred.

Model choices remain unchanged: GigaAM-He CTC acoustic recognition and `hebrew-gimmel-model` reranking only if its Validation gate passes.

## 6. Domain and next steps

This dataset is Daf Yomi *reading* material and remains in `gemara_reading`. Do not mix it into spontaneous `gemara_shiur`. Keep `tosafot_reading` and `tanakh_reading` separate as already defined.

Next required actions:
1. Resolve authoritative source lineage for the 121 pending groups; do not infer independence from non-match.
2. Obtain per-recording rights clearance and attribution for any candidates that remain.
3. Only after rights clearance, acquire selected recordings through an authorized path, compute local recording/audio SHA-256, and reconcile the spoken text.
4. Human-review at least 20 distinct recording hashes with ASR output hidden; bind each review to exact audio and reference hashes.
5. Only then run the existing audio-only inference and scorer.

## 7. Guardrails

No main/production changes, merge, audio download, model-weight edit, training, inference, or deployment occurred. No old E2E/browser test was repeated.


## Authoritative GitHub Actions overlap verification — 31 December 2026

The same export and old-corpus overlap were reproduced in GitHub Actions using the existing `audit_portal_source_overlap.py` script:

- Full overlap workflow: [run 53004410182](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53004410182), conclusion **success**.
- Job: `full-overlap-audit`; both input artifacts downloaded successfully; existing auditor completed successfully; full row/group report uploaded.
- Artifact: [portal-eval-full-overlap-audit](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53004410182/artifacts/18347010107), ID `18347010107`, SHA-256 `fb93fc6749de91a3e74454357b362976bb2db61cce353da10e0aadb96410ceda`.
- The run reports the same exact outcome: 437 rows examined, 326 source groups, 280 `overlap_detected` rows / 205 groups, 157 `pending_crosswalk_required` rows / 121 groups, `no_overlap_claimed=false`, `ready_for_human_review=false`.
- Old baseline in the report: Train 549, Validation 72, Test 73, full import 694 with 434 sources, recording IDs, source-entry IDs and source-audio hashes.

This authoritative workflow result supersedes any earlier local-only overlap calculations. No pending group is admitted to the human-review queue.


## Superseding full official Train/Eval split audit — 31 December 2026

**This section supersedes the prior interpretation of the 121 groups as possible fresh candidates.** The earlier audit compared Eval only against the 694-row old project import and its Train/Validation/Test manifests. The complete official Portal Train split contains 8,286 rows, so it was necessary to compare against that full upstream split as well.

Full report: `lab/asr_stage_c/PORTAL_EVAL_FULL_SPLIT_LEAKAGE_AUDIT_2026-12-31.md`.

- Metadata-only export and full Train/Eval audit: [Actions run 53008793450](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53008793450), success; artifact [18347996393](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53008793450/artifacts/18347996393).
- Exported all 8,286 Train and 437 Eval rows, with 0 missing row indexes. Only seven metadata leaves were projected; no audio or transcript/text columns were read.
- Train has 710 unique source SRT filenames and 710 source-entry IDs; Eval has 326 source groups.
- **All 437/437 Eval rows** match an official Train row on exact `source` filename and exact derived `entry_id`; all 326/326 Eval groups are present in Train.
- Window analysis: 375/437 Eval windows have temporal intersection with Train windows from the same source; the remaining 62 have no interval intersection but still share the same original source recording/entry ID. No exact same `source+seek+duration` window was found.
- Eval covers 13,110 seconds of 30-second windows; 1,423.016197 seconds (10.854433%) intersect the union of Train time intervals. 292/326 groups have at least one intersecting Eval window; 34 groups have no temporal intersection but are still source-overlapping.
- **Decision:** Portal Eval is not recording-disjoint from Train and is not eligible as a fresh held-out test. This invalidates all 121 groups as fresh-test candidates, even though they were absent from the previous 694-row project import.
- Fresh independent recordings approved: 0. Rights-approved candidate rows: 0. Human-reviewed blind references: 0. No fresh inference or metrics.
- Next path: obtain a separate rights-cleared source collection and canonical original recording identities/full-file hashes, then verify absence from all training material before human blind review.

No audio/transcript content, inference, training, weights, main/production changes, merge or deployment occurred.
