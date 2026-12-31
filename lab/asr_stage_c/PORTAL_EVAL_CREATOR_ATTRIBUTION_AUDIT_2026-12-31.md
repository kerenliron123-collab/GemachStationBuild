# Portal Eval creator attribution metadata audit
Date: 31 December 2026
Repository: `kerenliron123-collab/GemachStationBuild`
Research branch: `torah-ws4-asr-editor-quality-20261230`
Status: `CREATOR_METADATA_EXPORTED_437_OF_437; PER_RECORDING_RIGHTS_STILL_PENDING`

## Export and reproducibility

The metadata-only Parquet exporter was extended to include `metadata.creator` in its explicit allowlist. No audio or transcript/text column was added.

- Initial successful export: [run 53007060105](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53007060105), artifact `18346983578`.
- Repeat after contract-test update: [run 53007079414](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53007079414), artifact [`18347102275`](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53007079414/artifacts/18347102275), success.
- The repeat export used the updated creator projection and test suite and independently reproduced the same 437/437-row result.
- Rows: 437/437, unique indexes 437, missing rows 0.
- Parquet projection: `metadata.creator`, `metadata.duration`, `metadata.entry_id`, `metadata.number_of_segments`, `metadata.quality_score`, `metadata.seek`, `metadata.source`.
- Main dataset revision: `c2471a089ab8035a33201dfa607a88c6e36e7214`.
- Parquet conversion revision: `aff6cbf43c844181e38820560594f46cb2e4d0cd`.
- `audio_column_read=false`, `transcript_or_text_column_read=false`, `audio_bytes_requested=false`.

The export used only selected Parquet metadata leaves; it did not request audio bytes, inspect transcripts, or save audio/text content.

## Creator attribution result

| Scope | Rows | Distinct source files | Creator metadata |
|---|---:|---:|---|
| Full Eval | 437 | 326 | `zisman` — 437/437 |
| Pending unmatched portion | 157 | 121 | `zisman` — 157/157 |

Every Eval row, including every pending row, has the same metadata creator string, `zisman`.

The field is preserved from the source dataset's `metadata.creator`; it is not a verified speaker ID, an individual legal identity, an ownership declaration, or a per-recording rights grant. A shared creator string does not prove all recordings are by one speaker or by multiple speakers.

## Relevance to the source crosswalk

This provides one consistent attribution value for the 121 pending groups and can be included in a source-owner rights request. It does not add a recording ID, full audio hash, source asset URL or a canonical source registry.

It does not change the previous overlap totals:
- 280 Eval rows / 205 groups are known old-data overlap.
- 157 Eval rows / 121 groups remain pending crosswalk.
- The original source code gives explicit SRT-to-MP3 templates for 74 of those groups / 102 rows, but no original MP3 bytes were present in the public code repository.
- The other 47 groups / 55 rows still lack an explicit public audio path template.

## Decision and next requirement

- Creator metadata exported: **437/437**.
- Pending candidate rows with a creator string: **157/157**.
- Per-recording rights approvals: **0**.
- Original MP3s available and checked: **0**.
- Full-recording SHA-256 values for new candidates: **0**.
- Human-reviewed references: **0**.
- New independent recordings admitted to fresh Test: **0**.

The correct next request is a source-owner package or registry for creator/source `zisman`, containing canonical recording ID, exact original MP3 asset/path, item-level reuse permission/attribution, and original audio SHA-256 for each selected SRT. After rights clearance, compare original full-file hashes against the full previous 434-source hash inventory. Do not substitute the shared creator string or generated UUID5 entry ID for recording identity.

No audio/transcript bytes, inference, training, weight updates, main/production edits, merge or deployment occurred.
