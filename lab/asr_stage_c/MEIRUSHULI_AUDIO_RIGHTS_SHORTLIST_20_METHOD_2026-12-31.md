# Meirushuli — 20-file audio rights recheck shortlist

Date: 31 December 2026  
Branch: `torah-ws4-asr-editor-quality-20261230`  
Current workflow: [53037984405](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53037984405).

## Selection rule

The shortlist builder reads the completed 692-page Sefaria crosswalk (390 + 302 non-overlapping batches) and the original Commons metadata inventory (3,457 candidate files). It only selects rows with:
- a unique Sefaria segment locator already verified against the Hebrew Vilna Edition and Public Domain/NLI segment metadata;
- Commons inventory CC0, author `מאירושולי`, credit `Own work`;
- one source-label occurrence in the full metadata inventory;
- duration between 60 and 180 seconds;
- unique Commons SHA-1, unique daf/side page, and unique canonical Sefaria ref.

It selects five rows per tractate, distributed by daf/side order over the eligible pool, rather than taking the first five entries. The deterministic output contains 20 candidates (five each from Shabbat, Eruvin, Pesachim and Berakhot). The shortlist includes no audio bytes and no full Hebrew text.

## Recheck workflow

The dedicated workflow first runs unit tests and downloads the two verified Sefaria mapping artifacts plus the full Commons per-file metadata inventory. It then builds the 20-row shortlist and re-opens the 20 individual Commons file pages through the MediaWiki API. For each file it compares:
- current Commons SHA-1 with the previously inventoried SHA-1;
- current byte size with the recorded size;
- `Artist` containing `מאירושולי`;
- `Credit` containing `Own work`;
- `LicenseShortName` and `LicenseUrl` identifying CC0 1.0.

Only a full match is labelled `individual_commons_page_metadata_match`; any missing or changed field remains pending. The check is metadata-only and never downloads the media payload.

## Approval boundary

This shortlist is for source-level triage, not a training manifest. All 20 rows start with:
- `audio_downloaded=false`;
- `audio_listened_to=false`;
- `human_alignment_reviewed=false`;
- `training_approval=not_approved`.

Even an individual Commons page match does not itself equal project-side training approval or full spoken alignment. After the recheck, a separately bounded acquisition and technical QA stage may be considered. Each recording must still be fully listened to and human-aligned against the pinned Sefaria segment with model predictions hidden. Shared or re-encoded original recording sessions must not be counted as independent samples.

## Current execution

The dedicated workflow [53037984405](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53037984405) has passed its unit-test/compile step, downloaded all three source artifacts, and built the 20-row shortlist. Its individual Commons metadata requests are still running; no result count is claimed yet. The earlier Stage-C test run failed only because one new fail-closed unit test expected an empty shortlist instead of the documented exception. That test was corrected, and Stage-C run [53037984404](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53037984404) now passes 161 Python tests, 88 Node tests and compileall.

No media was downloaded or played, no model inference/training ran, and no weight or production/main change was made.


### 20-file technical audio QA attempt and Wikimedia rate limit — 31 December 2026

First technical-QA run [53038622469](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53038622469) passed unit tests/compile and downloaded the 20-row rights-verified shortlist. Its live per-file preflight reopened all 20 Commons pages successfully (20/20). The first four temporary audio downloads also passed byte-size, Commons SHA-1, local SHA-256 and ffprobe. The fifth media request then received Wikimedia HTTP 429; the run failed closed and uploaded no partial artifact. Its cleanup path deletes the temporary audio directory on exception.

The downloader was updated to:
- honor numeric `Retry-After` headers;
- use conservative exponential backoff (for HTTP 429, 15 seconds doubling up to 120 seconds; for transient 5xx, 5 seconds doubling up to 45 seconds);
- wait 5 seconds between successful media downloads;
- retain the existing one-file-at-a-time hash/ffprobe checks and unconditional temporary-directory cleanup.

The revised unit tests check the rate-limit/backoff policy. Stage-C [run 53038999079](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53038999079) passed after this change. Revised technical-QA workflow [run 53039004002](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53039004002) is currently running on script commit `010f3a9833a52da826865eb722efd9d4a2b08326` and workflow commit `eeacde103b2e96488fdfe4312ff6ed071aa73ef9`. It has passed install, unit tests/compile and shortlist artifact download; the metadata recheck/media technical-QA step remains in progress. No revised run result or artifact is available yet.

No audio listening, transcription, ASR inference, model training, split assignment or weight change occurred. The 4 technical passes in the failed run are not counted as a complete 20-file batch result. Do not count the technical QA as complete until the revised run publishes a full report and confirms temporary audio deletion.


### Technical QA completion update


### 20-file technical audio QA — completed successfully (1 January 2027)

Revised technical-QA workflow [53039004002](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53039004002) completed with **success**. The run re-opened all 20 individual Commons pages (20/20), downloaded each audio payload sequentially to the ephemeral runner, verified Commons SHA-1 and byte size (20/20), computed 20 distinct local SHA-256 hashes, and passed ffprobe on all 20 files. Total temporary media processed: 12,958,923 bytes. All 20 were Ogg/Vorbis; duration range 70.080–173.632 seconds.

The metadata-only artifact [18359704791](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53039004002/artifacts/18359704791) contains only `technical_qa_records.jsonl` and `technical_qa_report.json` (8,588 bytes; SHA-256 `9e3aa93439bf358855747b46b10695b162f1bf8a4835fd53f284220e21153477`). The workflow log confirms all 20 per-file SHA-1/SHA-256/ffprobe passes, `audio_payloads_retained_or_uploaded=0`, and `temporary_audio_deleted=true`. No audio file was included in the artifact.

This **does not** count as listening or speech/text alignment. Full listening: 0; blind human alignment: 0; ASR inference: no; model training: no; Train/Validation/Test admission: 0; project training approvals: 0. Different file hashes do not prove 20 independent original recording sessions or speakers.

Detailed per-file Commons SHA-1, local SHA-256, durations, sample rates, channels and approval boundary: [20-file technical QA report](https://github.com/kerenliron123-collab/GemachStationBuild/blob/torah-ws4-asr-editor-quality-20261230/lab/asr_stage_c/MEIRUSHULI_20_FILE_TECHNICAL_AUDIO_QA_2027-01-01.md).

**Next required gate:** human full-clip listening and blind comparison against the exact pinned Sefaria segment, with model predictions hidden; record clipping, partial coverage, mismatch/uncertainty and possible shared recording-session identity. Keep every item `not_approved` and out of all data splits until that review and project approval are complete. This update supersedes the earlier note that workflow 53039004002 was still in progress and the earlier instruction to run technical QA.
