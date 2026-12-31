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

1. **Fresh ASR blind test:** no new set has yet passed the recording-level overlap and human-review gates. The old 73-clip test is exposed and remains non-confirmatory. The same Portal dataset has a distinct 437-row `eval` split, but only 77 rows were inspected before Dataset Viewer paging returned HTTP 429. A complete source/entry-ID export and overlap audit against all old Train/Validation/Test and the full 694-row import are still required; 437 rows are not 437 proven independent recordings.
2. **At least 20 independent recordings:** no new group of 20 distinct, hash-verified, rights-cleared and human-reviewed recordings is ready. Until the Portal Eval crosswalk is complete and every chosen transcript is reviewed with ASR output hidden, do not add those rows to Train, Validation or Test.
3. **Meirushuli:** the metadata-only candidate inventory and Commons global-usage crosswalk are complete (3,457 candidate files, 3,350 with Hebrew Wikisource usage, 1,471 distinct page URLs), but audio payloads and text pages have not been reviewed for exact spoken alignment. Commons CC0 audio-page metadata is not project training approval; linked text remains separately pending its page-specific rights review.
4. **Other sources:** `shiur-clips-flac` has no declared license/provenance; Dafyomi.org's public free-download terms do not explicitly grant ML/training rights; HUJI's participant consent is for academic research; FLEURS is general read Hebrew rather than Gemara/Tosafot/Tanakh; Tanakh cantillation assets have per-file license and verse-alignment gates. None is approved as this project's new Torah-domain blind set.
5. **Gimmel:** the dual-metric Validation safety gate still blocks post-processing; do not apply Gimmel to a test or relax the gate.

## Hard guardrails

- Do not mix `tosafot_reading`, spontaneous `gemara_shiur`, or Tanakh cantillation lanes.
- No candidate audio is training-approved; no human transcript labels have been approved by this source-discovery pass.
- Never use blind-test data for training or threshold tuning.
- No weight changes, production integration, main update or merge.

## Next practical action

1. Export the Portal `eval` split as metadata only, compare all `source` / `entry_id` values with the full old import and old Train/Validation/Test, and report the number of distinct candidate recording groups. Keep unmatched identities pending until the same-source mapping is proven.
2. Obtain source-specific permission where the dataset card is insufficient, then human-review at least 20 independent selected clips with ASR suggestions hidden and bind each review to the exact audio/reference hashes.
3. Run the existing reference-free GigaAM comparison, freeze predictions, then calculate WER/CER/S/D/I and p50/p95 latency. Gimmel stays disabled unless it passes both WER and CER on Validation.
4. Keep Tosafot and Tanakh in their new separate domain labels; no main/production changes.

## Meirushuli source expansion — 31 December 2026

A separate search of Commons file pages found additional CC0/Own work examples by the same author, `מאירושולי`, in Shabbat, Berakhot and Eruvin, alongside the previously documented Pesachim run. Examples include Shabbat 119a / 45b / 11a / 72b, Berakhot 54b, and Eruvin 24b / 67b / 92a. The exact durations, dates and file links are in `MEIRUSHULI_BAVLI_TOSAFOT_AUDIO_AUDIT_2026-12-31.md`.

Important count rule: **374 remains the minimum number of Pesachim filename entries on the eight inspected uploader-list pages only.** The further tractate examples are spot-checked file pages, not a full uploader inventory; do not add those examples to the 374 or infer the total number of unique audios.

Decision remains candidate-only. This makes the source more interesting for a multi-tractate Tosafot reading lane, but the complete file list, every license page, deduplication, transcript correctness and speaker identity remain pending. No audio was downloaded or played; no training/benchmark data was imported.


### Per-segment Wikisource transcript crosswalk evidence

Two further user subpages now show the same pattern:
- Shabbat 119a: two named Tosafot entries are each marked `תמלול`; the first matches the inspected CC0 audio filename.
- Eruvin 92a: five named Tosafot entries are marked `תמלול`; one matches the inspected CC0 audio filename exactly.
Both user pages are marked unreviewed and declare CC BY-SA 4.0; they also contain modern Hebrew explanatory text. This supports an automated audio-filename-to-text-page candidate crosswalk, but not verified speech/text alignment or reuse rights for the text. See the expanded Meirushuli audit for exact links and details.


## Full Meirushuli Commons inventory — latest run 31 December 2026

Latest successful full metadata/globalusage run: [52961133668](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52961133668), artifact ID `18328137625`, SHA-256 `bdded40d25e2d7181e9d0ede32bafcb3fa68e0ade546b629e6626ebb96df9993`.

- 5,706 latest-uploader files; 5,300 audio files; 3,457 Tosafot filename/audio candidates.
- Imageinfo metadata present for all 3,457 candidates; all 3,457 candidate pages show CC0 metadata, author `מאירושולי`, credit `Own work`.
- 3,350 candidates have Hebrew Wikisource globalusage; mapped to 1,471 unique page URLs with 6,665 usage rows.
- Zero duplicate Commons SHA-1 groups across the 5,706 listed files; zero local audio SHA-256 hashes because no audio payload was downloaded.
- Rights approvals: 0; training approvals: 0; text rights pending for all mapped candidate pages.

This metadata-only audit supersedes counts from run 52922720369. It does not certify exact audio/text alignment, the rights status of Wikisource text, or project training permission. Full detail: `MEIRUSHULI_BAVLI_TOSAFOT_AUDIO_AUDIT_2026-12-31.md`.


## Latest execution refresh — 31 December 2026, evening

### Fixed domain partitioning

The data schema now explicitly supports four separate lanes: `gemara_shiur`, `gemara_reading`, `tosafot_reading`, and `tanakh_reading`. The legacy `torah_reading` label remains accepted for compatibility, but new Tanakh recitation candidates should use `tanakh_reading`. The importer, Stage-C manifest validator and fresh-test human-review gate accept the new labels; unit tests exercise both. These changes do not alter selected models or model weights.

### Portal Eval split candidate — not admitted to corpus

The alias `daf-yomi-talmud-whisper-training` redirects to the already-known `daf-yomi-whisper-talmud-reading-1`; this is not a new source. Its declared CC-BY-4.0 card and Viewer structure show 8,286 Train rows and 437 Eval rows. The old Stage-C 694-row import came from the 8,286-row Train split; its 73-clip Test is exposed and invalid as new proof. One bounded request read 77 Eval rows and revealed `source` and `entry_id` fields, but subsequent paging was rate-limited (HTTP 429). No complete Eval recording count or train/eval recording-level overlap proof exists. No audio or complete transcripts were downloaded/imported. The 437 Eval rows are candidate reserve only.

### Editor End-to-End

Live E2E run [52999347949](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52999347949) passed in isolated Chromium against pinned editor commit `5f6d0b6959994189b6cb6caf827240ccd3f4e120`. It verified exact source lookup/display/copy, copy without document mutation, rejection without mutation, application only after explicit approval, stale-suggestion rejection, save/version snapshot, restore, undo/redo and re-save. The extension smoke test also passed. The initial E2E failure was a first-run welcome-dialog overlay; the research-branch test now dismisses it using the ordinary UI. Full report: `ASR_EDITOR_END_TO_END_REPORT_2026-12-31.md`. This was not production installation or deployment.

### Validation and quality conclusion

The last pre-domain-expansion Stage-C run [52961133608](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52961133608) passed 108 Python unit tests, 88 Node tests and compileall. Domain changes require a new CI run, triggered by this updated branch. There is still no new WER/CER result, no new latency result, and no confirmed 20-recording human-reviewed test. Historical 73-clip scores remain non-confirmatory.

No model selection change, training, model-weight edit, main update, merge or production change was made.
