# Meirushuli — blind-to-model human alignment review (20 clips)

Date: 1 January 2027  
Branch: `torah-ws4-asr-editor-quality-20261230`  
Purpose: complete audio-to-source review before any training/split admission.  
Technical QA report: [20-file report](https://github.com/kerenliron123-collab/GemachStationBuild/blob/torah-ws4-asr-editor-quality-20261230/lab/asr_stage_c/MEIRUSHULI_20_FILE_TECHNICAL_AUDIO_QA_2027-01-01.md)  
Review sheet: [CSV — 20 items](https://github.com/kerenliron123-collab/GemachStationBuild/blob/torah-ws4-asr-editor-quality-20261230/lab/asr_stage_c/MEIRUSHULI_20_FILE_BLIND_ALIGNMENT_REVIEW_2027-01-01.csv)

## Review rules

1. Do not open, inspect or discuss any ASR output, model prediction, model correction or model score while reviewing.
2. Open the Commons file page from the CSV and listen to the **entire** recording. Technical ffprobe success does not count as listening.
3. Compare the entire heard passage, in order, against the exact pinned Sefaria reference named in the CSV. The previously matched incipit alone is not enough.
4. Mark one alignment outcome:
   - `full`: the entire audible passage corresponds to the pinned segment, in order, with no material omitted/mismatched portion;
   - `partial`: only part of the pinned segment is present, or the clip begins/ends mid-passage;
   - `mismatch`: it is a different passage or materially different text;
   - `uncertain`: audio clarity, boundaries or source comparison do not allow a reliable decision.
5. Mark start/end cut-off separately. In `same_session_as_other_item`, record `yes` only when there is a defensible reason to believe two items come from the same original recording session/source recording; otherwise use `no` or `uncertain`. Unique filenames and hashes do not establish independent sessions.
6. Use an internal reviewer code in `reviewer_id`; do not enter personal data in this sheet. Put concise, evidence-based notes for partial/mismatch/uncertain results.
7. Preserve the original CSV and return the completed copy as a new review result. Do not overwrite the source shortlist or technical-QA report.

## Required fields in the CSV

- `audio_fully_listened`: yes / no
- `reference_compared_blind_to_model`: yes / no
- `alignment_result`: full / partial / mismatch / uncertain
- `start_cutoff`, `end_cutoff`: no / yes / uncertain
- `same_session_as_other_item`: no / yes / uncertain
- `related_review_id`: another R-id when same session is suspected/confirmed
- `reviewer_id`, `reviewed_utc`, `notes`

## Gate after review

Only records with full listening and a documented `full` alignment may be considered for a separately approved train/validation candidate pool. Partial, mismatch or uncertain records remain pending or are excluded with a reason. Any test/benchmark set must be isolated from training and must also satisfy independent-session identity and sample-diversity requirements. This 20-item list is a bounded Tosafot reading sample, not yet a general Gemara-shiur benchmark.

Current baseline: 20/20 technical checks passed; 0/20 listened; 0/20 human-aligned; 0 split admissions; 0 training approvals. Model outputs are intentionally absent from the review sheet.
