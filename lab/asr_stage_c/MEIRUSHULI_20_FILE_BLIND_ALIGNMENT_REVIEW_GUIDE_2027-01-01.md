# Meirushuli — blind-to-model human alignment review (20 clips)

Date: 1 January 2027  
Branch: `torah-ws4-asr-editor-quality-20261230`  
Purpose: complete audio-to-source review before any training/split admission.  
Technical QA report: [20-file report](https://github.com/kerenliron123-collab/GemachStationBuild/blob/torah-ws4-asr-editor-quality-20261230/lab/asr_stage_c/MEIRUSHULI_20_FILE_TECHNICAL_AUDIO_QA_2027-01-01.md)  
Review sheet: [CSV — 20 items](https://github.com/kerenliron123-collab/GemachStationBuild/blob/torah-ws4-asr-editor-quality-20261230/lab/asr_stage_c/MEIRUSHULI_20_FILE_BLIND_ALIGNMENT_REVIEW_2027-01-01.csv)

## Important correction from the Pesachim 49a:5 pilot

The user confirmed on 1 January 2027 that the separate pilot recording (Pesachim 49a:5) is an **explanation of the daf/Tosafot, not a verbatim reading**. Its printed Tosafot text is therefore a contextual topic reference, not the audio transcript. Do not mark full/partial/mismatch against that printed passage, and do not calculate WER/CER against it.

This correction applies to the pilot only. It does **not** prove that every item in the separate 20-file shortlist has the same recording type. Classify each of the 20 clips independently before choosing its reference method.

For each clip, first record one type: `verbatim_reading`, `commentary_explanation`, `mixed`, or `uncertain`:
- `verbatim_reading`: compare the heard reading to the exact pinned edition, including clipping and boundaries.
- `commentary_explanation`: the printed source is context only; ASR evaluation requires a human-verified verbatim transcript of the spoken explanation.
- `mixed`: separate reading and explanatory spans; only the reading spans may be aligned to the printed text, while commentary spans require their own transcript.
- `uncertain`: leave pending; do not force a text match.

Never treat an exact filename incipit or source-page link as proof of verbatim reading. Keep all items out of every split until the correct transcript/reference, audio rights, and recording identity are separately established.
## Simplified user check — Pesachim pilot only

The user-facing pilot form asks only:
1. Does the explanation discuss the displayed Tosafot passage? `yes` / `partly` / `no` / `uncertain`.
2. Did the clip appear cut off? `no` / `start` / `end` / `both` / `uncertain`.
3. Confirm that the entire clip was heard. An optional notes field is available.

The printed Tosafot is shown collapsed under an optional details section and is context only. No word-for-word match, transcript scoring, reviewer identity entry, session matching, or technical metadata judgment is requested from the user.

The simple form exports a local CSV row. Its result is an audio/context review note only: it does not create a verbatim speech transcript, establish recording independence, grant training permission, or admit the audio to any split. Those remain separate project gates.

## Review rules

1. Do not open, inspect or discuss any ASR output, model prediction, model correction or model score while reviewing.
2. Open the Commons file page from the CSV and listen to the **entire** recording. Technical ffprobe success does not count as listening.
3. First classify the clip type as described above. Compare against the pinned Sefaria reference only for a confirmed verbatim-reading span. For commentary, use a separately human-verified verbatim transcript of what was spoken; the printed Tosafot is context only.
4. For confirmed verbatim-reading spans only, mark one alignment outcome:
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

Only confirmed verbatim-reading records with full listening and documented `full` alignment may be considered for a separately approved train/validation candidate pool. Commentary recordings require their own human-verified verbatim speech transcript before any ASR scoring or split consideration. Partial, mismatch or uncertain records remain pending or are excluded with a reason. Any test/benchmark set must be isolated from training and must also satisfy independent-session identity and sample-diversity requirements. This 20-item list is a bounded Meirushuli Tosafot candidate sample; its recording type must be classified item-by-item. It is not yet a general Gemara-shiur benchmark.

Current baseline: 20/20 technical checks passed; 0/20 listened; 0/20 human-aligned; 0 split admissions; 0 training approvals. Model outputs are intentionally absent from the review sheet.
