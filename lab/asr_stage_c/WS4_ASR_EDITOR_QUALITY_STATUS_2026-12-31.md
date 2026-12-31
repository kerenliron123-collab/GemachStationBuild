# WS4 ASR/editor — status checkpoint
Date: 31 December 2026
Active branch: `torah-ws4-asr-editor-quality-20261230`
Meirushuli audit commit: `f0e83f599b445c52dd046e3dc385e2d125678000`

## Overall state

The research branch remains the only active target. The latest verified Stage-C validation before the documentation-only source audit was [run 52851628833](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52851628833), success. No code or CI assertion is made for the later documentation-only commits.

## New high-value Bavli reading candidate — Meirushuli

A scan of eight consecutive pages in the Wikimedia Commons uploads of `מאירושולי` found at least **374 file-list entries** whose filenames identify Tosafot readings in Pesachim. This is a count of matching listing entries, not 374 deduplicated or independently verified recordings.

- Four individual Commons file pages were spot-checked; all declare the uploader/author `מאירושולי`, Source = Own work, and CC0 1.0. Three of those samples are Pesachim files; the fourth is Berakhot.
- One Pesachim 49a file links to a Wikisource page whose `תוספות` section contains a separate transcript-labelled entry matching the audio filename/incipit and the original Tosafot text. This is a promising crosswalk, but exact audio-to-text word match is not verified.
- The Wikisource page is marked `לא בדוק` and declares CC BY-SA 4.0. The CC0 audio notice does not automatically license the Wikisource transcript, page annotations or other source text.
- Some file-list names appear duplicated or variant (including leading-dot variants). Deduplicate by Commons SHA-1 and, after authorized acquisition, local SHA-256.
- The author/uploader label is not yet an acoustically verified speaker ID. Keep all of this series in one source/reader group until full listening and recording-identity review.

Detailed audit: `lab/asr_stage_c/MEIRUSHULI_BAVLI_TOSAFOT_AUDIO_AUDIT_2026-12-31.md`.

**Decision:** promising candidate for a separate `gemara_reading` / `tosafot_reading` lane. It is not spontaneous shiur speech, does not replace the Gemara-shiur benchmark, and cannot itself prove speaker-generalization. No audio was downloaded or played; no references or labels approved; no model weights changed.

## Tanakh source audits

- CC BY 2.5: 67 distinct assets / 69 mappings / 13 index pages; 29/67 author/source metadata records are explicitly assumed from copyright claims. Only seven have explicit verse spans, all one Bereshit/Nahum series; one indexed span overlaps another. Keep all pending.
- Dovi Samuel: ten files from one reader's sequential 1 Samuel series under CC BY-SA 4.0 metadata; some references are multi-span and some boundaries remain chapter-only. Share-alike/model-use review pending.
- Prior CC0/Public Domain candidate queue: 13 file pages, all candidate-only; no project training approval.

Detailed Tanakh rights audit: `lab/asr_stage_c/WIKIMEDIA_TORAH_CANTILLATION_LICENSE_AUDIT_2026-12-31.md`.

## Remaining blockers

1. Meirushuli: deterministic complete per-file metadata/license inventory; SHA-1 deduplication; individual file-page rights/author capture; then, only after rights clearance, audio-level inspection and exact Tosafot alignment against a pinned edition.
2. Do not inherit CC0 status from the four spot checks to the remaining 370+ entries. Keep transcript-text rights separate from audio rights.
3. Fresh Gemara shiur data: Portal Parakeet/Evaluation still have no verified row-level access for the connected account. The old Stage-C 73-clip test remains non-confirmatory.
4. A fresh blind test still requires at least 20 clips and 20 distinct recording hashes, with complete recording-disjoint Train/Validation/Test splits.

## Hard guardrails

- Do not mix `tosafot_reading`, spontaneous `gemara_shiur`, or Tanakh cantillation lanes.
- No candidate audio is training-approved; no human transcript labels have been approved by this source-discovery pass.
- Never use blind-test data for training or threshold tuning.
- No weight changes, production integration, main update or merge.

## Next practical action

Prioritize a complete, reproducible Commons metadata export for the Meirushuli Pesachim series and per-file license classification. Keep the output metadata-only and fail-closed; no audio download or import until rights are cleared.


## Meirushuli source expansion — 31 December 2026

A separate search of Commons file pages found additional CC0/Own work examples by the same author, `מאירושולי`, in Shabbat, Berakhot and Eruvin, alongside the previously documented Pesachim run. Examples include Shabbat 119a / 45b / 11a / 72b, Berakhot 54b, and Eruvin 24b / 67b / 92a. The exact durations, dates and file links are in `MEIRUSHULI_BAVLI_TOSAFOT_AUDIO_AUDIT_2026-12-31.md`.

Important count rule: **374 remains the minimum number of Pesachim filename entries on the eight inspected uploader-list pages only.** The further tractate examples are spot-checked file pages, not a full uploader inventory; do not add those examples to the 374 or infer the total number of unique audios.

Decision remains candidate-only. This makes the source more interesting for a multi-tractate Tosafot reading lane, but the complete file list, every license page, deduplication, transcript correctness and speaker identity remain pending. No audio was downloaded or played; no training/benchmark data was imported.


### Per-segment Wikisource transcript crosswalk evidence

Two further user subpages now show the same pattern:
- Shabbat 119a: two named Tosafot entries are each marked `תמלול`; the first matches the inspected CC0 audio filename.
- Eruvin 92a: five named Tosafot entries are marked `תמלול`; one matches the inspected CC0 audio filename exactly.
Both user pages are marked unreviewed and declare CC BY-SA 4.0; they also contain modern Hebrew explanatory text. This supports an automated audio-filename-to-text-page candidate crosswalk, but not verified speech/text alignment or reuse rights for the text. See the expanded Meirushuli audit for exact links and details.
