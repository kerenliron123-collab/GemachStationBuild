# Portal Eval pending-source filename alias audit
Date: 31 December 2026
Repository: `kerenliron123-collab/GemachStationBuild`
Research branch: `torah-ws4-asr-editor-quality-20261230`
Status: `121_GROUPS_STILL_PENDING_AUTHORITATIVE_RECORDING_CROSSWALK`

## Scope and inputs

This is a metadata-only, offline follow-up to the complete Eval export and the successful full old/new overlap audit.

- New source: `portal-daf-yomi/daf-yomi-whisper-talmud-reading-1`, config `default`, original split `eval`.
- New manifest: all 437 rows from the verified metadata-only Parquet projection (dataset revision `c2471a089ab8035a33201dfa607a88c6e36e7214`; Parquet conversion revision `aff6cbf43c844181e38820560594f46cb2e4d0cd`).
- Old material: complete original 694-row `portal_gemara.jsonl` plus Train 549 / Validation 72 / Test 73, recovered from Actions run [51290229063](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/51290229063), artifact `17642664600`.
- Existing authoritative overlap audit: Actions run [53004410182](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53004410182), artifact `18347010107`.

No new Hub access was attempted. No audio, transcript, or text columns were read; no audio bytes were requested.

## Additional deterministic filename checks

The 434 distinct old `source` filenames were compared with every pending Eval `source` filename using:

1. exact source value (already covered by the authoritative auditor);
2. Unicode NFKC normalization and case-folding;
3. path-separator normalization and basename-only comparison;
4. punctuation/separator normalization (including spaces, underscores, and hyphens);
5. extension-stripped stem comparison.

Results:

| Measurement | Result |
|---|---:|
| Old import rows | 694 |
| Old distinct source filenames | 434 |
| Eval rows | 437 |
| Exact overlap rows | 280 |
| Pending Eval rows | 157 |
| Pending source groups | 121 |
| Additional basename-normalized matches | 0 |
| Additional extension-stripped stem matches | 0 |

The alias checks found **no additional old/new filename matches** among the 121 pending source groups. This adds no new overlap detections; it also does not prove that differently named files cannot contain the same underlying recording.

## Within-Eval grouping observations

- 31 of the 121 pending source groups contain more than one Eval row.
- Those 31 groups contain 67 rows in total; the largest group contains 4 rows.
- The other 90 groups contain one Eval row each.
- The 121 groups span 12 source filename tractate codes: BR 14, BZ 10, ER 14, HG 3, MD 3, MG 6, PS 9, RH 7, SB 25, SK 9, TN 9, YM 12.

Therefore 157 Eval rows must not be described as 157 recordings. The current `source` field is a filename-level grouping key; no audio identity hash was available to turn this into verified recording identities.

A row-level metadata-only worklist was generated in the session as `pending121.csv` (121 groups; 17,895 bytes; SHA-256 `f2e817911771476f1e39365e8aa6adf201e19cda10b8ef4b165761519f1cdadf`). It contains source filename, Eval row indexes, entry IDs, seek offsets, durations and segment counts; no audio or transcript content.

## Missing evidence and decision

The Eval projection does not contain an explicit `source_id`, `recording_id`, `recording_hash`, `source_audio_sha256`, or local `audio_sha256`. The pending groups have `source`, `entry_id`, `seek`, `duration`, quality score and segment count only.

A decisive crosswalk still requires at least one authoritative source:
- the dataset owner's source-file/recording registry mapping SRT filenames to canonical audio asset IDs or hashes; or
- after per-recording rights approval, authorized acquisition of selected original audio and byte-level SHA-256 comparison against the old corpus, with provenance preserved.

A similar daf/tractate label, a different filename, or a failed metadata lookup is not an identity proof. Do not admit any pending group to human review, Train, Validation or Test on this evidence alone.

**Decision remains fail-closed:** 280 rows / 205 groups are known overlap; 157 rows / 121 groups remain `pending_crosswalk_required`; 0 new groups are cleared as independent recordings. No rights approval, audio acquisition, human review, inference, WER/CER measurement, training, or weight change occurred.

## Guardrails

No main/production update, merge, deployment, model-weight change, training, or inference. Keep the old exposed 73-clip Test non-confirmatory and keep Gimmel disabled until its Validation WER and CER both pass the existing non-regression gate.
