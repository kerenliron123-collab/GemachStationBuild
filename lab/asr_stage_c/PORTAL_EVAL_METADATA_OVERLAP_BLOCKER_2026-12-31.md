# Portal Eval metadata export and recording-overlap decision
Date: 31 December 2026 — WS4 continuation
Repository: `kerenliron123-collab/GemachStationBuild`
Research branch: `torah-ws4-asr-editor-quality-20261230`
Status: `BLOCKED_INCOMPLETE_METADATA_EXPORT_AFTER_RATE_LIMIT`

## Decision

**No fresh ASR test is admitted. No overlap-free claim is made. No inference or scoring is run.** The existing Stage-C overlap auditor and human-review gate remain fail-closed. The old 73-clip Test remains exposed and non-confirmatory.

## Source and split facts

The existing dataset-card inspection identifies the Portal Daf Yomi Whisper dataset (canonical ID recorded in the prior handoff as `portal-daf-yomi/daf-yomi-whisper-talmud-reading-1`; alias `portal-daf-yomi/daf-yomi-talmud-whisper-training`) with:
- Train: 8,286 rows.
- Eval: 437 rows.
- Declared dataset-card license: CC-BY-4.0.
- Metadata fields observed in the earlier bounded Eval inspection: `source` and `entry_id`.

One earlier bounded Dataset Viewer read returned 77 Eval rows. Pagination then returned HTTP 429. Thus **360 is the arithmetic number of Eval rows not yet received (437 - 77); it is a row count, not a count of missing recordings**. The 77-row metadata response was not retained in this research branch as a complete reproducible 437-row JSONL artifact. It cannot serve as the full crosswalk.

During this continuation, a separate Hugging Face connector request for account identity, repository metadata and dataset split/schema information itself returned HTTP 429 Too Many Requests at the connector endpoint. The request produced no identity, authorization or split response. This is distinct from the earlier Dataset Viewer 429. No retry was attempted. This result does **not** establish that the underlying Hub account is denied; it establishes that current metadata retrieval could not be completed in this session.

## Eval row-map status

| Required field | Current evidence | Decision |
|---|---|---|
| Original split | Dataset card identifies `eval` | Known at split level |
| Eval row total | 437 | Declared total |
| Rows inspected | 77 in prior bounded read | Partial only |
| Rows not received | 360 rows | Row count only; row identities unavailable |
| `source` | Present in inspected rows | Not complete |
| `entry_id` | Present in inspected rows | Not complete |
| `source_id` / explicit recording ID | No complete field map retained | Unknown |
| Mapping from entry to full recording | Not established | Pending |
| Audio/chunk SHA-256 and source-audio hash | No audio fetched | Unavailable |
| Distinct recording groups | Not computable from retained evidence | Unknown |
| Full Eval metadata JSONL | Not present in branch | Missing |

No individual list of the 360 unreceived rows can be generated without their row identifiers. No inference should be made that the 437 Eval rows equal 437 recordings.

## Old/new overlap audit

The previous Stage-C integrity record contains 694 imported chunks:
- Train 549, Validation 72, Test 73.
- 434 unique recording/source-entry/source-audio identity groups were recorded in the full import.
- The complete original import and the three split manifests are required inputs; the split-only reduced files omit some source-entry and source-audio fields.

The existing `lab/asr_stage_c/audit_portal_source_overlap.py` already compares the new manifest against all three old splits and, when supplied, the full old import. It checks exact source, source_id, recording_id, entry_id, audio-chunk hash and source-audio hash matches. Exact matches are excluded. Non-matches remain `pending_crosswalk_required`; they are **not** treated as proof of independence.

**Audit status: `BLOCKED_NOT_RUN_ON_INCOMPLETE_EVAL_EXPORT`.** No zero-overlap result, unique-recording count, or full 437-row crosswalk is claimed. The auditor must be run only after the deterministic Eval metadata export is complete and joined to the exact old 694-row import plus Train/Validation/Test manifests.

## Independent recordings and human review

- New independently verified recording groups: **unknown**.
- Recording groups proven to be disjoint from all old splits: **0 approved** (this means none has passed the gate, not that there are zero recordings).
- New recording hashes: 0 computed.
- New rights-approved audio rows: 0.
- Human-approved transcript rows for this test: 0.
- ASR-blind reviewer packets created from this Eval split: 0.
- 20-recording / 20-hash threshold: **not met**.

The previous source transcript is not a human-verification substitute. A future selected test row must be listened to in full with ASR suggestions hidden; the review must be linked to exact audio and reference SHA-256 values and a timezone-aware reviewer audit record.

## Rights and transcript status

- Portal dataset card declares CC-BY-4.0. This is a dataset-level declaration, not a completed rights/attribution review for every underlying audio source or every selected evaluation item. No Portal Eval audio or full transcript was imported in this continuation.
- Meirushuli metadata inventory remains candidate-only: latest verified inventory has 5,706 uploader files, 5,300 audio files, 3,457 Tosafot filename/audio candidates; all 3,457 candidate Commons pages returned CC0 metadata. No audio payload was downloaded, no local audio SHA-256 values were made, and no project training approvals were granted. The mapped Wikisource text is a separate CC BY-SA 4.0 layer and remains pending its own rights and exact spoken-alignment review. Keep this source in `tosafot_reading`, not spontaneous `gemara_shiur`.
- Tanakh cantillation remains a separate `tanakh_reading` lane. The 67-file CC BY 2.5 set still has per-file review outstanding; 29/67 author/source records are explicitly assumed in metadata. The separate ten-file Dovi series remains CC BY-SA 4.0 with share-alike/model-use review pending and is one reader series, not ten independent speakers.

No audio was downloaded or played for this continuation. No labels were approved. No rights or training flags were promoted.

## Metrics and model gate

**Fresh benchmark decision: `BLOCKED`.** No new WER, CER, S/D/I, per-recording duration, per-file processing time, p50 latency or p95 latency is available because no eligible test set passed the recording, rights and human-review gates. Do not fill these fields with historical numbers.

Historical validation gate for `hebrew-gimmel-model`:
- Validation WER: 80.44% raw → 77.06% at margin 4.0 (improved by 3.38 percentage points).
- Validation CER (no spaces): 32.81% → 32.98% (regressed by 0.17 percentage points).
- Since both WER and CER must be non-regressing, Gimmel **remains disabled** in the transcription path. Do not tune on Test.

Model choices remain fixed: GigaAM-He CTC for acoustic recognition; `hebrew-gimmel-model` for text reranking, conditional on its dual-metric Validation gate. No model selection was reopened.

## Current branch and Actions verification

Branch head verified: `1c2efdfccb651a3aa179cf197b915e0da39db21a`.
- Stage-C validation run [53001064045](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53001064045): success on this exact head; 110 Python tests, 88 Node tests and Python compileall passed.
- Browser/extension E2E run [53001064069](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53001064069): success on this exact head; extension smoke and pinned-editor live E2E jobs passed. This was isolated CI only, not production deployment.
- The E2E behavior already verified in the prior report was not repeated by this continuation.

## Next permitted sequence

1. After the Hub/connector throttle has cleared, use the already authorized Hugging Face identity only. Prefer one bounded metadata-only export of the complete `eval` split. Preserve the dataset revision, original split, row index, `source`, `entry_id`, and every explicit recording/source identity field actually present. Exclude the audio column and transcript text from this metadata-only pass. Do not retry in a loop or use an access-bypass path.
2. Save a deterministic complete 437-row metadata manifest, report actual rows received and missing, deduplicate/group by authoritative recording identity, and keep ambiguous records pending.
3. Run the existing overlap auditor against the full old 694-row import and all three old split manifests. Publish all exact overlap matches and pending source groups. A miss alone never establishes independence.
4. For candidates surviving overlap, complete per-source/per-recording rights review; only then acquire audio through an authorized path, compute local recording hashes, and reconcile the exact spoken text.
5. Human-review at least 20 distinct recording hashes with ASR suggestions hidden and retain reference/audio hash audit evidence.
6. Only after the gates pass, run the existing audio-only GigaAM inference and post-inference scorer. Keep all four domains separate.

## Guardrails

No main update, merge, production change, model-weight change, training, audio download, inference or deployment occurred in this continuation.


## Superseding resolution — 31 December 2026

The earlier access blocker in this report was resolved for metadata discovery through an authorized Parquet column-projection workflow; the earlier 429 response is no longer the current blocker.

- Complete metadata-only export: [run 53003897774](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53003897774), 437/437 rows, 0 missing/duplicate indexes. Audio and transcript/text columns were not read.
- Authoritative existing overlap auditor: [run 53004410182](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53004410182), success; artifact [18347010107](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53004410182/artifacts/18347010107).
- 280 Eval rows / 205 source groups exactly overlap old imported Train/Validation/Test; 157 rows / 121 source groups remain `pending_crosswalk_required`.
- Thus the old metadata-retrieval blocker is closed, but the fresh-test blocker remains: no audio hashes, no per-recording rights approval, no human-reviewed references, and no inference. The 121 pending groups are not proof of recording independence and are not admitted for human review.
- Full current report: `lab/asr_stage_c/PORTAL_EVAL_RECORDING_OVERLAP_REPORT_2026-12-31.md`.
