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
