# WS4 ASR/editor — status checkpoint
Date: 31 December 2026
Active branch: `torah-ws4-asr-editor-quality-20261230`
Meirushuli audit commit: `f0e83f599b445c52dd046e3dc385e2d125678000`

## Overall state

The research branch remains the only active target. Latest final Stage-C validation on this branch is [run 53000499826](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53000499826), success: 110 Python tests, 88 Node tests, and Python compileall. Latest browser/editor workflow is [run 53000493810](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53000493810), success, including the live pinned-editor E2E. No main, merge, or production changes were made.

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


## Historical ASR metric reconciliation — all results remain old-test pilots

Every score below uses the previously exposed 73-clip Stage-C Gemara test, or the associated 72-row Validation split. None is a new confirmatory benchmark.

| Experiment | WER | CER (no spaces) | Interpretation |
|---|---:|---:|---|
| Base GigaAM-He, 73-clip test | 79.6721% | 32.7237% | Original acoustic baseline |
| Adapted GigaAM-He, 80-step CPU pilot | 58.2295% | 21.5056% | Both metrics improved on the same exposed test; Validation WER at step 80 was 59.94% |
| CTC prefix beam + transcript LM | 49.1148% | 19.6604% | Decoder-only; no acoustic weight change |
| CTC beam + expanded canonical text corpus | 47.4754% | 18.7622% | Decoder-only; same old test; canonical text is not speech labels |
| Gimmel, non-editor-equivalent mean scoring | 84.20% at margin 0.00; 83.80% at 0.25 | Not recorded in the retained comparison | Diagnostic only; scoring method did not match the editor |
| Gimmel, editor-equivalent score-sum, Validation | 80.44% raw → 77.06% at selected margin 4.0 | 32.81% → 32.98% | WER better, CER regressed; blocked by dual-metric gate |
| GigaAM + Gimmel, locked 73-clip test | 79.6721% → 75.8033% | 32.7237% → 33.0666% | 59 fewer word errors but 21 more character errors; not approved |

The 80-step adaptation completed successfully in run [51302813354](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/51302813354). It used 549 Train chunks (1.7852 hours), 72 Validation chunks (0.2341 hours), 73 test chunks (0.2333 hours); total old pilot material was 2.2526 hours. The 73 test clips had already been inspected and labels were not fully re-audited by a human.

The CTC beam results are from the same historical split and are not a new independent sample. The Gimmel gate is correctly fail-closed because every candidate margin either worsened WER, worsened CER, or failed the dual-metric non-regression condition. Do not use Gimmel on held-out test data to tune a threshold.

**Latency caveat:** the older pilot reports do not provide a consistent paired per-clip latency table/p50/p95 for each model path. The new human-reviewed scorer records p50/p95, but it has not been run because no new test has passed rights, overlap and human-review gates. No fresh WER/CER or latency measurement exists yet.

## Final CI refresh — 31 December 2026

- [Stage-C validation run 53000499826](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53000499826): success; 110 Python unit tests passed; 88 Node tests passed; Python compileall passed. Includes the explicit `tosafot_reading` and `tanakh_reading` domain tests.
- [Editor/browser workflow run 53000493810](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53000493810): success. Isolated Chromium extension checks passed, then live E2E against pinned upstream editor commit `5f6d0b6959994189b6cb6caf827240ccd3f4e120`; exact source lookup/copy, no user-text mutation, rejection without change, explicit approval before apply, stale-suggestion rejection, save/version/restore/undo/redo/re-save all passed.
- The live E2E was not a production installation; logs confirm `production_files_modified=false` and `model_inference=false`.



## WS4 continuation refresh — 31 December 2026 evening

- Verified research branch head before this documentation update: `1c2efdfccb651a3aa179cf197b915e0da39db21a`.
- Stage-C Actions [53001064045](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53001064045): success on that head; 110 Python tests, 88 Node tests and Python compileall passed.
- Browser/extension Actions [53001064069](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53001064069): success on that head; extension smoke and pinned-editor live E2E passed. Isolated CI only, not production.
- Portal Eval metadata export and full overlap: **BLOCKED**. Previous inspection covered 77/437 Eval rows; 360 rows remain unretrieved (row count only). Current Hugging Face connector call returned HTTP 429 before account/repository/split metadata could be returned. No retry was made; permission state remains unverified in this continuation. Detailed ledger: `PORTAL_EVAL_METADATA_OVERLAP_BLOCKER_2026-12-31.md`.
- No 20 independent recording hashes, approved rights, or human-reviewed blind references are ready. The existing overlap auditor is ready but has not been run against an incomplete manifest.
- Fresh benchmark: **BLOCKED**. No new WER/CER/S/D/I or latency values; do not reuse historical 73-clip scores.
- Gimmel: still disabled because its Validation CER regressed despite a WER gain (80.44% → 77.06% WER; 32.81% → 32.98% CER). Both metrics must be non-regressing.
- Model choices and four separate domain labels remain unchanged. No audio download, inference, training, weight update, main/production edit, merge or deployment occurred in this continuation.


## WS4 Portal Eval result — complete metadata export and old-corpus overlap (31 December 2026 evening)

See `PORTAL_EVAL_RECORDING_OVERLAP_REPORT_2026-12-31.md`.

- Export: 437/437 Eval rows, 0 missing/duplicate row indexes. Parquet column projection read only six identity metadata leaves; audio/transcript/text columns were not read. Range support and stable main/Parquet revisions verified. Workflow [53003897774](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53003897774), artifact [18346001176](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53003897774/artifacts/18346001176).
- Old baseline: full original import 694; Train 549, Validation 72, Test 73. Old full import contains 434 unique sources, recording IDs, entry IDs and source-audio hashes.
- Exact overlap: 280 rows / 205 source groups; old split distribution Train 225, Validation 25, Test 30. The same 280 rows match both exact source and entry IDs.
- Pending: 157 rows / 121 source groups not matched to old import. These remain pending, not independently verified. No audio hashes or source_id/recording_id in Eval metadata.
- Rights-approved rows: 0; human-reviewed labels: 0; fresh ASR inference and metrics: blocked. No fresh Test admitted.
- Stage-C [53003897775](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53003897775): success. 110 Python tests, 88 Node tests and compileall passed.
- Existing Gimmel gate remains blocked by CER regression despite WER improvement.


## Authoritative Portal Eval overlap workflow and current CI — 31 December 2026

- Full existing overlap auditor in GitHub Actions [53004410182](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53004410182): **success**. It downloaded the complete 694-row old Stage-C bundle and the complete 437-row metadata-only Eval export, ran `audit_portal_source_overlap.py`, and uploaded artifact [18347010107](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53004410182/artifacts/18347010107).
- Official result: 437 rows / 326 source groups; 280 overlapping rows / 205 groups; 157 pending rows / 121 groups. `no_overlap_claimed=false`, `ready_for_human_review=false`.
- Latest checked Stage-C run [53004622574](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53004622574) passed on branch head `763caad1ac56315365dff9bba4e6dea2cec423dd`. The validation job's ASR test/compileall step and editor Node step both passed.
- Do not treat 121 pending source groups as independent recordings. No recording hashes, per-recording rights, blind human labels, new inference metrics or latency are available. Gimmel remains gated by CER regression.


## Pending-source alias audit — 31 December 2026 late update

Detailed report: `lab/asr_stage_c/PORTAL_EVAL_PENDING_SOURCE_ALIAS_AUDIT_2026-12-31.md`.

- Compared all 121 pending Eval source filenames with all 434 old source filenames from the complete 694-row old import.
- In addition to the auditor's exact match check, applied deterministic Unicode NFKC/casefold, path-basename, punctuation/separator normalization, and extension-stripped stem checks.
- No additional alias matches were found: 0 normalized-basename matches and 0 stem matches.
- The pending groups contain 157 Eval rows. 31 groups contain multiple Eval rows (67 rows total; maximum 4 rows in a group); the other 90 groups are single-row groups. Therefore the 157 rows are not 157 independent recordings.
- The pending filenames span 12 source-code families. This is a metadata observation only; it does not verify recording, speaker, rights, or independence.
- Eval still lacks explicit `source_id`, `recording_id`, recording/audio hash and source-audio SHA-256. Different filenames can still alias the same underlying audio.
- Decision unchanged: 280 rows / 205 groups are known overlap; 157 rows / 121 groups stay `pending_crosswalk_required`; 0 new independent recordings are approved. No review queue, audio, rights approval, inference, training, or weight changes.
- Next decisive evidence is the source owner's authoritative SRT-to-audio registry/canonical IDs, or (only after per-recording rights approval) authorized audio plus SHA-256 comparison to the full old source-audio hash inventory.

The report was committed to this research branch. No code or production file changed. No main update, merge or deployment.


## Source-code SRT-to-original-audio crosswalk — 31 December 2026 continuation

New report: `lab/asr_stage_c/PORTAL_EVAL_SOURCE_AUDIO_CROSSWALK_2026-12-31.md`.

- Inspected the dataset-curator's public source repository `shaiengel/aligner`, current main commit `2d86702ef0a543570b588ae2369d87c872c9e9d2` (5 August 2025), read-only.
- The preparation code pairs audio and SRT paths using the same index; stores the SRT filename as `source_id`; and computes `source_entry_id=uuid5(NAMESPACE_DNS, source_id)`. The dataset serialization stores `audio.path` as this source-entry ID, so it is not an audio-content hash.
- Recomputed UUID5 from each exact SRT basename in the pending worklist: **121/121** source groups matched exactly, 0 mismatches.
- Found explicit paired SRT/MP3 templates for five source series: `01_BR`, `02_SB`, `03_ER`, `04_PS`, `06_YM`. They cover **74 groups / 102 rows** and give expected original MP3 names and local repo_audio directories.
- The other seven source series `07_SK`, `08_BZ`, `09_RH`, `10_TN`, `11_MG`, `12_MD`, `13_HG` cover **47 groups / 55 rows**; the inspected public generator does not give explicit audio directory/file templates for them. Their .mp3 basenames are candidate-only; no directories are inferred.
- Original `repo_audio`/SRT folders are excluded by that repository's .gitignore and are not in the public repository. No original MP3 files or hashes were available.
- This improves source lineage but does not clear the fresh-test gate: 0 source MP3s acquired, 0 new audio SHA-256s, 0 per-source rights approvals, 0 human-reviewed blind references, and 0 new independent recordings admitted. All 121 groups stay pending for content-hash identity and rights review.
- Next decisive evidence: owner's canonical source registry and source-level reuse authorization; after rights approval, obtain originals through an authorized route and compute full-recording SHA-256 versus all 434 prior source-audio hashes.

No audio or transcript bytes were fetched, and no inference, training, weights, main/production changes, merge or deployment occurred.


## Creator attribution metadata export — 31 December 2026 continuation

Detailed report: `lab/asr_stage_c/PORTAL_EVAL_CREATOR_ATTRIBUTION_AUDIT_2026-12-31.md`.

- Extended the Parquet metadata allowlist with `metadata.creator`; retained the explicit exclusion of audio and transcript/text.
- Export run [53007060105](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53007060105), artifact [18346983578](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53007060105/artifacts/18346983578), succeeded.
- 437/437 Eval rows, 437 unique row indexes, 0 missing. Projected seven metadata leaves only; no audio bytes or transcript/text read.
- Creator value: `zisman` in 437/437 total Eval rows, including 157/157 rows and all 121 pending source groups.
- `creator` is an attribution field, not a speaker ID, legal identity, rights grant or original audio fingerprint. This supports a focused source-owner rights/registry request but does not prove speaker identity or recording independence.
- Pending decision unchanged: 280 old-overlap rows / 205 groups; 157 pending rows / 121 groups; 0 rights-cleared, 0 new original audio hashes, 0 human-reviewed blind references, 0 new independent recordings admitted.
- Requested decisive evidence remains a canonical source registry, per-recording reuse permission and original MP3 SHA-256; compare those hashes with all 434 old source-audio hashes only after rights clearance.

No inference, training, weight change, main/production edit, merge or deployment occurred.


## Final CI closeout — 31 December 2026

- Metadata-only export after the creator-field and contract-test changes: [run 53007079414](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53007079414), success; artifact [18347102275](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53007079414/artifacts/18347102275). Reconfirmed all 437 Eval rows, `creator=zisman` 437/437, and no audio/transcript columns or bytes.
- Stage-C validation after the exporter/test change: [run 53007079409](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53007079409), success on exact code/test commit `fbb51fccbebf4f52090a04ed868ecbf822060462`. ASR tests/compileall and editor policy/runtime/bootstrap/source-bridge tests passed.
- Later commits after the tested code/test commit were documentation-only; no application or test code changed after `fbb51fccbebf4f52090a04ed868ecbf822060462`.
- No additional E2E, inference or training run was necessary for these metadata/documentation-only updates.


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

## Repository ref safety closeout — 31 December 2026

During creation of the full split leakage report, the GitHub create_file connector unexpectedly committed the standalone report file to the default main ref despite the research-branch argument. This was detected immediately.

- The unintended commit contained only lab/asr_stage_c/PORTAL_EVAL_FULL_SPLIT_LEAKAGE_AUDIT_2026-12-31.md; it did not modify production code.
- The main ref was restored with an expected-SHA lease to its exact prior head: cb0f63a315cb84e7dcf00e2a3c45401c58791b66.
- Follow-up verification confirmed the current main head is still that exact SHA and the new report path is absent from main.
- The report was then recreated through Git blob/tree/commit operations explicitly based on the research branch head and committed to this branch as 904bcfb57af3cd319d401bcdf32b568086396047.
- Stage-C validation on that research-branch commit passed: https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53009406097 (success; ASR tests/compileall and editor policy/runtime/bootstrap/source-bridge tests).

Final state: the research branch contains the full-split report; main remains at its pre-task head. No production files, model weights, training, inference, merge or deployment were changed.


## Yerushalmi Meir Commons audio candidate — 31 December 2026 continuation

New report: `lab/asr_stage_c/YERUSHALMI_MEIR_COMMONS_AUDIO_CANDIDATE_AUDIT_2026-12-31.md`.

- Identified public Commons category `Category:ירושלמי מאיר`, with 39 tractate subcategories. Nineteen visible subcategory counts total **771 Commons file entries** (not deduplicated recording identities).
- Individually checked 13 Ogg file pages across Berakhot, Shekalim, Kiddushin, Sanhedrin, Ketubot, Peah, Pesachim, Sheviit and Chagigah. All 13 name author `מאירושולי`, source Own work, and CC BY-SA 4.0.
- Duration examples range from 4:57 to 28:25. A sample metadata CSV is available at `/mnt/data/yerushalmi-meir-sample.csv` for this conversation; it contains 13 file-page references and Commons checksums only where directly visible.
- Commons file pages link to Hebrew Wikisource `ביאור:ירושלמי מאיר` subpages. These are marked `לא בדוק`; some include a Leiden text layout and a separate modern `באר משה` explanatory layer. Do not assume the whole page is the audio transcript; keep classical Yerushalmi text and commentary separate.
- Correct lane: `gemara_reading`, not spontaneous `gemara_shiur`.
- Creator metadata points to one author/uploader. Voice has not been acoustically reviewed; no speaker diversity or independent original recording hashes are claimed.
- CC BY-SA 4.0 audio license and separate Wikisource text rights require project-specific review of model-weight/derivative implications. Rights-approved rows: 0; audio acquired: 0; local SHA-256: 0; human-reviewed labels: 0; training/inference: 0.
- Next: complete all 39 subcategory file inventory, deduplicate by Commons SHA1, resolve CC BY-SA model-use/text rights, then only after clearance obtain originals and calculate full-file SHA256 against prior corpus material.

No audio or transcript content was downloaded, no inference/training/weight edit occurred, and main/production remained untouched.


## Complete Commons category inventory correction — 31 December 2026

The current Commons parent-category listing explicitly shows **39 of 39 subcategories** and a count for each. The complete category-level total is **1,686 file entries**, not 771. The earlier 771 figure was only the subtotal from the first 19 visible subcategory counts and is superseded by this full inventory.

| Tractate subcategory | Commons file entries |
|---|---:|
| בבא בתרא | 34 |
| בבא מציעא | 37 |
| בבא קמא | 44 |
| ביצה | 22 |
| בכורים | 0 |
| ברכות | 69 |
| גיטין | 53 |
| דמאי | 34 |
| הוריות | 19 |
| חגיגה | 22 |
| חלה | 84 |
| יבמות | 84 |
| יומא | 42 |
| כלאים | 44 |
| כתובות | 72 |
| מגילה | 34 |
| מועד קטן | 19 |
| מכות | 8 |
| מעשר שני | 33 |
| מעשרות | 27 |
| נדרים | 40 |
| נזיר | 47 |
| נידה | 12 |
| סוטה | 47 |
| סוכה | 26 |
| סנהדרין | 57 |
| עבודה זרה | 37 |
| עירובין | 65 |
| ערלה | 20 |
| פאה | 71 |
| פסחים | 71 |
| קידושין | 48 |
| ראש השנה | 21 |
| שבועות | 44 |
| שביעית | 31 |
| שבת | 149 |
| שקלים | 33 |
| תענית | 26 |
| תרומות | 60 |
| **Total** | **1,686** |

Source: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8 (39/39 subcategories; the Commons page labels the counts as file entries).

**Counting caveat:** 1,686 is a category file-entry count only. It is not a count of audio files, unique recordings, speakers, or eligible training examples. It may include duplicate/variant files; a full file-type census across all 39 categories remains outstanding. Do not infer that the separately found QR-code PNG belongs to this 39-category tree. The empty `בכורים` subcategory is counted as zero. No recording-level SHA1 deduplication has yet been completed across these 39 categories.

A 39-row category-count CSV is now stored at `lab/asr_stage_c/yerushalmi_meir_categories_2026-12-31.csv`. The earlier 13-file individually inspected sample remains a separate sample and does not represent the whole series. The previously observed duplicate/variant signals (including two Sheviit daf א entries) remain pending exact file-page and checksum comparison.

**Updated status:** 39/39 category counts inventoried; 1,686 raw file entries; 13 Ogg pages individually checked; full per-file metadata export and SHA1 dedup still incomplete; rights-approved examples 0; audio acquired 0; transcript alignment 0; blind-review candidates admitted 0. Keep this source candidate-only and `gemara_reading`-only. Do not use it for training, inference, or blind evaluation until rights, recording identity, transcript, and split isolation are cleared.


## File-list review and duplicate candidates — 31 December 2026

Two category pages were inspected at the file-list level:

- **Eruvin:** Commons lists 65/65 entries as Ogg audio files, with file names, durations and sizes for the complete category listing. Examples: daf א 7:35 / 4.28 MB; daf סה 11:31 / 6.25 MB. The category's 65 entries form a coherent daf sequence, but file-page metadata/checksums have not yet been harvested for every entry.
- **Peah:** Commons lists 71/71 entries as Ogg audio. The listing contains two naming series for overlapping daf readings. At least eight visible pairs (daf א–ח) have the same displayed duration to the second but materially different sizes, e.g. daf א 21:05 at 10.78 MB vs 8.82 MB; daf ג 22:42 at 11.60 MB vs 9.50 MB; daf ח 15:28 at 8.33 MB vs 6.59 MB. This is a strong re-encoding/duplicate-audio candidate, not a confirmed duplicate: no same-file SHA1 match or acoustic comparison has been established for the pairs. For the file 'ירושלמי מאיר מסכת פאה דף ג.ogg', the Commons page exposes SHA1 3bda8da658a23f940c1fd7662095b0061d79ed33, duration 1,361.8039 seconds, size 12,163,370 bytes, media type application/ogg, author מאירושולי, and CC BY-SA 4.0. The second Peah-gimel filename's checksum has not been captured.
- **Sheviit:** The category listing shows two daf א files with different durations (12:19 / 6.31 MB and 22:40 / 12.79 MB). Do not collapse them as duplicate based on daf title alone; preserve as distinct recording variants pending content/source review.

A small CSV, lab/asr_stage_c/yerushalmi_meir_duplicate_candidates_2026-12-31.csv, records eight Peah same-duration pairs and the Sheviit different-duration pair. It is an audit queue, not a deduplicated corpus.

### Corrected scope note

The 1,686 total is the Commons count of file entries across 39 subcategories. It must not be reported as 1,686 distinct recordings. The category-level listings inspected so far show Ogg audio for Eruvin (65/65) and Peah (71/71); the full file-type and checksum census across all 39 categories remains outstanding. A separately found CC0 QR-code PNG is categorized under 'Hebrew wikisource QR Codes', not shown in the Yerushalmi Meir child-category list; it is therefore not evidence that the 1,686 count includes non-audio items. Duplicate/re-encode inflation, however, is directly demonstrated by the Peah listing.

### CC BY-SA 4.0 / AI-training clarification

Creative Commons' 2025 guidance on using CC-licensed works for AI training says (as a deliberately conservative approach) that where AI models or outputs are based on ShareAlike material and are publicly shared, the same CC license should be considered for the model/output. The guidance also stresses that license terms apply only where copyright permission is required, and that whether a model/output is an adaptation is fact- and law-dependent. This does not establish that the WS4 model weights are legally an adaptation, nor does it itself grant project approval. Record as rights_review_required; obtain a project decision on intended model/weight distribution, attribution and ShareAlike compatibility before using this audio for training or public model release.

Official references:
- Commons Eruvin file list: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%A2%D7%99%D7%A8%D7%95%D7%91%D7%99%D7%9F
- Commons Peah file list: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%A4%D7%90%D7%94
- Commons Sheviit file list: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%A9%D7%91%D7%99%D7%A2%D7%99%D7%AA
- CC BY-SA 4.0 deed: https://creativecommons.org/licenses/by-sa/4.0/
- Creative Commons AI training guidance: https://creativecommons.org/using-cc-licensed-works-for-ai-training-2/

**Counts after this pass:** 39/39 subcategory counts catalogued; 1,686 raw category entries; 136 category-listed Ogg entries reviewed in detail at list level across Eruvin and Peah; 9 explicit duplicate/variant pairs queued (8 likely re-encodes in Peah, 1 different-duration Sheviit pair); 13 individual Ogg file pages previously checked; local full-audio SHA-256 = 0; rights-cleared = 0; aligned transcript pages = 0; blind-review candidates admitted = 0. No audio download, inference, training, model-weight change, merge, deployment or production edit occurred.


## Additional Peah pair and expanded listing sample — 31 December 2026

An additional file page was inspected for the alternate Peah recording `תלמוד ירושלמי מאיר מסכת פאה דף יג.ogg`. Commons lists duration 1,669.766 seconds (displayed as 27:50), size 11,991,568 bytes (11.44 MB), Ogg Vorbis at 57 kbps, SHA1 `1d0bf009bac9393301a3c0109e2c3c91e2d72adc`, creator `מאירושולי`, source `Own work`, date 7 March 2023, license CC BY-SA 4.0. The Peah category listing also contains `ירושלמי מאיר מסכת פאה דף יג.ogg` with displayed duration 27:50 and size 13.24 MB. This adds a ninth same-daf/same-rounded-duration Peah pair to the audit queue. The other version's individual file-page SHA1 has not been captured, and neither audio has been compared acoustically; retain as `duplicate_or_reencode_candidate`, not a confirmed duplicate.

Additional category-list pages surfaced file-series entries for Kiddushin (48), Sukkah (26), Moed Katan (19), Terumot (60), Berakhot (69) and Maaser Sheni (33). The visible entries are Ogg-named readings with duration and file-size metadata. These are added to the search queue only; this pass did not export every file row or inspect every page in those six categories. Eruvin (65) and Peah (71) remain the only categories whose category listings were explicitly reviewed as complete Ogg lists in this pass.

**Latest audit totals:** 39/39 category counts; 1,686 raw category entries; category-list review confirms 65 Eruvin Ogg files and 71 Peah Ogg files; 9 same-daf/same-duration Peah pairs enumerated (including daf ג and יג with individual-page metadata for one side each); 1 Sheviit daf א different-duration variant pair; 10 total pair rows in the duplicate-candidate CSV. Fourteen individual Ogg file pages have now been inspected across the combined audit. Full 39-category metadata export and comprehensive checksum dedup remain outstanding. Full local-file SHA-256 count: 0; rights-cleared count: 0; transcript-alignment and blind-review admissions: 0. No audio was downloaded, and no inference, training or weight modification occurred.


## Expanded tractate-page spot check — 31 December 2026

Six additional category listings were inspected: Kiddushin (48 file entries), Sukkah (26), Moed Katan (19), Terumot (60), Berakhot (69), and Maaser Sheni (33). The visible entries on these Commons pages are Ogg-named readings with duration/size fields. This is a category-page spot check only: no full export or file-page SHA1 harvest was completed for these six categories.

**Additional Terumot variant:** The Terumot category lists `ירושלמי מאיר מסכת תרומות דף נ.ogg` at 14:11 / 6.87 MB and `תלמוד ירושלמי מאיר מסכת תרומות דף נ.ogg` at 5:14 / 2.78 MB. Same tractate/daf label but substantially different durations. Treat them as separate recording variants / alignment candidates pending file-page metadata and content review, not as byte or audio duplicates.

Reference category pages:
- Kiddushin: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%A7%D7%99%D7%93%D7%95%D7%A9%D7%99%D7%9F
- Sukkah: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%A1%D7%95%D7%9B%D7%94
- Moed Katan: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%9E%D7%95%D7%A2%D7%93_%D7%A7%D7%98%D7%9F
- Terumot: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%AA%D7%A8%D7%95%D7%מו%D7%AA
- Berakhot: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%91%D7%A8%D7%9B%D7%95%D7%AA
- Maaser Sheni: https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%9E%D7%A2%D7%A9%D7%A8_%D7%A9%D7%A0%D7%99

**Updated running queue:** 39/39 category counts; 1,686 raw category entries; complete Ogg lists explicitly confirmed for Eruvin (65) and Peah (71); six further category lists spot-checked; 9 same-daf/same-rounded-duration Peah candidate pairs; one different-duration Sheviit pair; one different-duration Terumot pair. Total CSV rows (excluding header): 11. Fourteen individual Ogg file pages inspected, with file-page SHA1 visible for selected pages only. No full 39-category metadata export, no complete deduplication, no local full-file SHA-256, no rights clearance, no aligned references and no blind-review admissions. No audio download, inference, training or weight modification.


## Global Hebrew audio category cross-check — 31 December 2026

The Commons parent still reports 39 tractate subcategories. A separate `Category:Audio files in Hebrew` listing (1,735 total files; first 200 displayed) contains many `ירושלמי מאיר` Ogg records with durations and sizes, including Bava Batra (34-file series), Bava Metzia (37), Bava Kamma (44), Beitzah, Challah and additional tractates. This is an independent category-index cross-check that the visible series files are audio, but it does not prove every one of the 1,686 parent-child category entries has a unique recording identity or a fully inspected Ogg MIME field.

**Additional Challah daf-d variant:** The global audio-category listing contains `הירושלמי מאיר מסכת חלה דף ד.ogg` at 18:52 / 8.57 MB and `ירושלמי המאיר מסכת חלה דף ד.ogg` at 18:52 / 9.15 MB. Similar daf label and displayed duration with different file size; author/source/license fields for both exact file pages were not checked in this pass. Queue as `possible_variant_pending_file_page_review`; do not treat as a confirmed duplicate or assume the same rights holder.

Source: https://commons.wikimedia.org/wiki/Category:Audio_files_in_Hebrew . The category is broader than this project and is an index only; use the exact Commons file page as the canonical record for metadata and licensing.

**Updated pair queue:** 9 Peah same-daf/same-rounded-duration pairs; Sheviit daf א and Terumot daf נ different-duration variants; Challah daf ד possible same-duration variant with creator/license pending. Total: 12 pair/variant rows in CSV (excluding header). Full-file SHA-256, comprehensive SHA1 census, license clearance, exact text alignment and blind-review admission remain zero.


## Meirushuli Tosafot metadata triage — 31 December 2026

Report: `lab/asr_stage_c/MEIRUSHULI_TOSAFOT_METADATA_TRIAGE_2026-12-31.md`. Derived from the complete metadata artifact of Actions run 52961133668 (artifact 18328137625; SHA-256 `bdded40d25e2d7181e9d0ede32bafcb3fa68e0ade546b629e6626ebb96df9993`).

- Parsed all 3,457 Tosafot audio candidates from the existing metadata artifact. All 3,457 rows have Commons CC0 metadata, author `מאירושולי`, credit `Own work`, distinct Commons file pages and distinct Commons SHA-1 values.
- 3,350 candidate files have Hebrew Wikisource global-usage mappings; 3,298 link to the author's user subpage. These map to 1,471 unique Wikisource page titles and 6,665 usage rows. 107 candidates have no usage mapping.
- Found 3,424 unique `source_as_listed` labels and 33 repeated-label groups (33 extra file entries). These are variant-review candidates, not confirmed duplicates. Different Commons SHA-1 values do not prove independent original recording sessions.
- 3,056 files list durations between 60 and 600 seconds. This is metadata only; no audio has been downloaded, hashed locally, played or acoustically compared.
- Rights/training approvals remain 0; text-layer approvals remain 0. No candidate is admitted to Train, Validation or Test. Keep the collection in `tosafot_reading`, separate from spontaneous Gemara shiur, Portal Daf Yomi and Tanakh recitation.
- Two companion metadata CSVs were generated for this session (full 3,457-row review queue and repeated-source-label variant queue); they are attached to the conversation, not committed as Stage-C manifests.

Portal Eval remains rejected: full official Train/Eval comparison found 437/437 Eval rows sharing exact source/entry identities with the official Train split. No new independent recordings, hashes, human-reviewed references, inference, WER/CER, S/D/I or latency results are available.

No audio/transcript content was acquired, no inference/training/weights changed, and no production/main change or merge occurred.

**Next action:** build a metadata-only, revision-pinned crosswalk across the 1,471 Wikisource pages to determine which exact filenames have a distinct `תמלול` entry and record each page's license notice. All rows remain pending; no audio acquisition before the project rights gate closes.


## Portal dataset identity correction — 31 December 2026

**Do not conflate the two Portal repositories.** The complete 437-row Eval export and 8,286-row Train/Eval overlap audit were executed against `portal-daf-yomi/daf-yomi-whisper-talmud-reading-1` (the earlier Portal Whisper reading corpus), as hard-coded in `export_portal_eval_metadata.py` and the workflow `portal-eval-metadata-export.yml`. The 437/437 leakage result applies only to that repository and its exact Train/Eval revision.

The separately named `portal-daf-yomi/portal-daf-yomi-parakeet-talmud-dataset` is a different, manually gated repository. The existing access-probe ledger reports that the connected account/token was not authorized for that dataset at the last actual row-access checks. No new grant evidence was supplied in this continuation, so no repeat access attempt was made. Its metadata export, current authorization, split counts and overlap with the old 694-row import remain **unverified / pending access**. Do not describe the Whisper 437-row audit as a completed Parakeet audit.

The exact distinction is retained for future continuation: Whisper Eval = fully exported and rejected due to full Train overlap; Parakeet = separate gated candidate with prior access denial and no completed export.


## Meirushuli Wikisource crosswalk completed — 31 December 2026

Report: `lab/asr_stage_c/MEIRUSHULI_TOSAFOT_WIKISOURCE_CROSSWALK_2026-12-31.md`. Actions run [53026174391](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026174391) succeeded; artifact `18354509790`, SHA-256 `7990fdc725c348c3d032b700969b15e6042840456f2d6967c564bf294f8c7e89`.

- From 3,457 Meirushuli Tosafot audio candidates, 3,298 link to an author Wikisource subpage. The corrected page-ID-based crawler fetched all 726 unique author subpages.
- 2,999 candidate rows have an exact filename-stem match followed by a nearby `תמלול` marker; 299 have the filename but no nearby marker. These are candidate locators only, not verified spoken transcripts.
- The 159 rows without an author subpage break down into 52 with another/public Wikisource usage and 107 with no Wikisource usage.
- Exact-marker candidates map to 691 distinct Wikisource page IDs and 2,998 distinct source-label strings.
- Wikisource `rightsinfo` reports CC BY-SA 4.0 for the text layer. Commons audio file metadata reports CC0 1.0 separately. Neither layer has project approval; no audio/transcript payloads or text contents were saved.
- Three unique pages (20 candidate rows) explicitly carried `לא בדוק`; absence of this marker elsewhere does not establish human review. No full audio was listened to or aligned.
- A 100-row review-priority queue was generated (25 each from Shabbat, Eruvin, Pesachim and Berakhot, 60–600 second listed duration, one per page/source label); this is not a set of 100 independently verified recordings.

Current approvals remain: local audio SHA-256 = 0; independent recording hashes approved = 0; rights-cleared pairs = 0; human-reviewed references = 0; training approvals = 0. Fresh WER/CER/S/D/I/latency remain unavailable. Portal Whisper Eval is still rejected due to 437/437 row overlap with official Train; Parakeet remains a separate gated dataset with access unverified/no grant change. Gimmel stays disabled because Validation CER regressed.

Next gate: approve the paired rights route (CC0 audio plus independently pinned public-domain Tosafot text, or explicit approval of Wikisource CC BY-SA 4.0 and ShareAlike implications). Only after this, acquire a bounded candidate sample, compute local full-file SHA-256, listen to full recordings and conduct blinded human text review.


## Sefaria Vilna Edition — potential public-domain Tosafot reference route (31 December 2026)

A promising alternative to the Wikisource text layer was identified. The Sefaria `Tosafot on Pesachim` collection lists the Daf 49a Tosafot entries (4, 5, 6, 10, 17); its metadata for the Vilna Edition names NLI as source, Sefaria as digitizer, and labels that Hebrew version Public Domain. The Meirushuli sample filename referring to `ושורפו לפני הבירה` appears to locate the passage under Pesachim 49a:5, with a secondary catalogue identifying the second comment as 49a:5:2.

This is **not yet an approved reference source**: the exact canonical Sefaria segment/page and its version metadata still need to be recorded for each chosen file; exact audio-to-text alignment also remains unverified. Exclude English translations and modern annotations. If the precise Vilna segment is confirmed, the preferred rights path may be CC0 Commons audio paired with the Public Domain classical Hebrew text, avoiding the Wikisource CC BY-SA 4.0 text layer.

No audio was downloaded or listened to; no local audio hashes or human reviews were created. Rights/training approvals remain 0; no new test/metrics. The next gate is a source-level rights/reference choice, then a small human-reviewed sample only after that choice is closed.


## Final validation and editor E2E on updated research head — 31 December 2026

Updated branch head before these reports: `8315334dc6ba1104bc64aae1d0b1eb9ae66743ee`.

- Stage-C validation [run 53026993815](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026993815): **success**; 133 Python unit tests passed, Python `compileall` passed, and 88 Node tests passed.
- Browser/extension workflow [run 53026993761](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026993761): **success**; source-browser build/tests passed, Chromium extension smoke passed, and live E2E passed against the pinned read-only editor snapshot.
- Live E2E log explicitly reports `model_inference=false` and `production_files_modified=false`.
- Passed interaction checks: exact source lookup/copy without document mutation; reject correction leaves text unchanged; accepted correction applies only after explicit approval; stale suggestion rejected without damage; save/version snapshot; restore; undo/redo; re-save.
- Workflow artifact: `approved-source-editor-extension-private`, ID `18355083813`, SHA-256 `5e30867eb80215997190e3a960bac41a1d1aa5018b4d50badb5c18c2c8eb6e18`.

These are research/isolated browser tests, not production deployment or ASR accuracy evidence. No model inference or weights changed. The current benchmark remains blocked: 0 approved independent recording hashes, 0 fresh human-reviewed test references, and no fresh WER/CER/S/D/I/latency. Historical Gimmel Validation still regresses CER and remains disabled.


## One Meirushuli candidate rights-screened, reference-located and integrity-verified — 31 December 2026

Detailed record: `lab/asr_stage_c/MEIRUSHULI_PESACHIM_49A_5_SOURCE_RECORD_2026-12-31.json`; technical report: `lab/asr_stage_c/MEIRUSHULI_PESACHIM_49A_5_TECHNICAL_QA_2026-12-31.md`.

A single audio file, `תוס_פסחים_3_מט_א_ושורפו_לפני_הבירה.ogg`, passed individual page-level rights screening: its Commons page identifies `מאירושולי`, `Own work`, CC0 1.0, 830,468 bytes and 1:51 duration. The linked Wikisource page contains the exact `תמלול` locator; its CC BY-SA 4.0 page layer is **not** being used as the reference text.

Sefaria API verification identified the exact canonical reference `Tosafot on Pesachim 49a:5`. The selected Hebrew version is `Vilna Edition`, source NLI catalogue `NNL_ALEPH001300957`, license Public Domain. The API response for the canonical segment states `heVersionTitle=Vilna Edition`, `heLicense=Public Domain` and contains the candidate anchor. Both dot and colon URL notations resolve to the same canonical ref and same payload hash.

Single-file technical QA [run 53029724192](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53029724192) succeeded:
- Commons SHA-1 verified: `4946fb458b52ca7f3bc011f5fb11ff20fa54e1bc`.
- Local SHA-256: `167b51dc52ef1a4bf2262591d288bed528d1d8d370ec2350f086ca243336157b`.
- Ogg/Vorbis, 48 kHz, stereo, 111.12 seconds.
- Artifact ID `18355897276`, SHA-256 `13ea7c3e35cb3b415ebe4eb4895974a3e0958520a8f583c30f28ac3dfe6ff167`.

Boundary: this is **one** candidate in `tosafot_reading`, not a spontaneous shiur, not an independently approved test item and not training-approved. Full audio listening and human alignment against the pinned Vilna text with all ASR predictions hidden have not started. No ASR inference, WER/CER/S/D/I, latency or weight training occurred. Project training approval remains false; Test admission remains false. Do not count this item toward the 20-recording gate until the full listening, text review and split-leakage checks pass.

The broader benchmark remains at 0 approved independent recording hashes and 0 fresh human-reviewed Test references. Portal Whisper Eval remains rejected due to 437/437 overlap with official Train; Portal Parakeet remains separately gated with access not newly granted. Gimmel remains disabled due to the prior CER regression.


## Sefaria four-tractate rights + candidate segment mapper — 31 December 2026, evening

### Reference-text rights metadata

Sefaria workflow [53030122213](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53030122213) succeeded; artifact [18356536942](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53030122213/artifacts/18356536942), SHA-256 `9966fd9cf071d89574b782052e475842405bf00fdbf89fc2117c4cbdb78d9247`. The version API returned HTTP 200 for all four indexes — `Tosafot_on_Shabbat`, `Tosafot_on_Eruvin`, `Tosafot_on_Pesachim` and `Tosafot_on_Berakhot`. Each returned one Hebrew `Vilna Edition` version, source NLI catalogue record `NNL_ALEPH001300957`, license `Public Domain`. This is version metadata only; it does not cover translations, modern annotations, audio or project training permission.

The existing single-file Pesachim candidate remains the only exact segment resolved so far: `Tosafot on Pesachim 49a:5`, with both alternate reference notations collapsed to the same canonical ref. Full audio listening and human alignment remain pending.

### New bounded mapper and CI

Added:
- `lab/asr_stage_c/map_meirushuli_candidates_to_sefaria.py`
- `lab/asr_stage_c/test_map_meirushuli_candidates_to_sefaria.py`
- `.github/workflows/meirushuli-sefaria-candidate-crosswalk.yml`
- `lab/asr_stage_c/MEIRUSHULI_SEFARIA_FOUR_TRACTATE_RIGHTS_PROBE_2026-12-31.md`

The mapper uses only the previously published metadata-only Wikisource crosswalk. It selects up to 25 transcript-marker candidates per tractate, parses daf/side/incipit, queries each unique Sefaria daf page and independently probes any proposed segment. It persists identifiers, version/license metadata, match status and Hebrew text hashes, not the Hebrew text or audio. It never approves training or split assignment.

Stage-C validation [53031326329](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53031326329) succeeded on code/test commit `aa1d5ffb480cbf1e4bb32a5951472ccc96467acc`: 150 Python tests, the editor Node checks and `compileall` passed. The dedicated Sefaria mapping workflow [53031331223](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53031331223) is currently executing on code/workflow commit `d4a5a892f3ee3fcd277afe46895f22e558d184ad`. Its unit-test/compile step and download of the earlier crosswalk artifact passed; the external page/segment mapping step has not yet returned a final result.

### Current gate

- Four-tractate Hebrew Vilna version metadata: verified as Public Domain in Sefaria's API.
- Exact segment refs: only Pesachim 49a:5 verified; other candidate refs await mapper output.
- Audio rights screening is per Commons file page and remains a separate gate; no automatic approval inferred from the text license.
- Audio downloaded in this mapping pass: 0; listening reviews: 0; human alignment reviews: 0; training approvals: 0.
- No Train/Validation/Test assignment, ASR inference, training, model-weight change, production/main edit or merge.

**Next:** finish the Sefaria page/segment mapping; then take only the exact-ref candidates through individual audio rights, full-file listening, recording-identity/deduplication and blind human text-alignment review. Keep every unverified pair `pending`.


### Execution-scope correction — 31 December 2026

The first 100-candidate run [53031331223](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53031331223) was cancelled after the run was taking too long; it produced no mapping artifact and must not be counted as a completed probe. The workflow was narrowed to a 20-candidate pilot: five candidates per tractate, with one candidate per distinct daf/side page. The replacement run [53031775075](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53031775075) is now active on branch head `1fe12d23caeac4e549761f29e409b9c0624be468`. Its unit-test/compile step and crosswalk-artifact download passed; the Sefaria page/segment requests are still running. No exact segment-mapping result is available yet.


### Completed 20-candidate exact segment crosswalk — 31 December 2026

The bounded Sefaria workflow [53031775075](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53031775075) completed successfully and published artifact [18358065486](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53031775075/artifacts/18358065486), SHA-256 `cf530a8db59537a9f30555f68e0f539531d15af25095d2431d7e5e5fe74d3289`. Full findings and 18 canonical refs: `lab/asr_stage_c/MEIRUSHULI_SEFARIA_EXACT_SEGMENT_CROSSWALK_PILOT_2026-12-31.md`.

- The input was 3,298 candidate rows; the deterministic sample used 20 distinct daf/side pages, five from each of Shabbat, Eruvin, Pesachim and Berakhot.
- 18/20 filename incipits were found in exactly one canonical Sefaria Vilna segment. Each proposed segment was then fetched separately and independently returned Hebrew `Vilna Edition`, NLI source `NNL_ALEPH001300957`, and `Public Domain` metadata.
- Per tractate: Shabbat 4/5; Eruvin 5/5; Pesachim 5/5; Berakhot 4/5.
- Two rows remain `pending`: Shabbat 80b candidate `למימרא דשיעורא דר' יהודה נפיש`, and Berakhot 50a candidate `אבל אי אקדימו ואזמינו עלייהו בדוכתייהו`. No guessed ref is assigned.
- The exact locator result is not a proof of full spoken alignment. Audio payloads downloaded/listened to by this mapper: 0/0; blind human alignment reviews: 0; project training approvals: 0; split admissions: 0; inference/training/weight changes: none.
- Commons CC0/Own-work metadata is a separate layer; this run did not re-open each audio file page or grant project-side authorization. Distinct file hashes and daf pages do not prove distinct original recording sessions.

The first 100-row attempt [53031331223] was cancelled when the workflow was narrowed to this pilot; it yielded no artifact and is not a result. The 20-row pilot has now passed. The next run expands the same method to 25 candidates per tractate, 100 total, while preserving all pending/rights/listening/training guardrails.


## Sefaria exact segment crosswalk — 100-candidate result (31 December 2026)

Completed successfully: [Actions 53032127608](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53032127608), artifact [18356219652](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53032127608/artifacts/18356219652), SHA-256 `c77b443bc70b7e5cd49d986d0fdd716f22629c7173e637343d3eb2051c20d612`. Full report: `lab/asr_stage_c/MEIRUSHULI_SEFARIA_EXACT_SEGMENT_CROSSWALK_100_2026-12-31.md`.

- Sample: 100 candidates from the 3,298-row metadata crosswalk; 25 from each of Shabbat, Eruvin, Pesachim, Berakhot; one candidate per unique daf/side page.
- 92/100 candidates (92%) matched exactly one canonical Sefaria segment by normalized Hebrew incipit; each of the 92 proposed segments was separately fetched and independently confirmed as Hebrew Vilna Edition, NLI source `NNL_ALEPH001300957`, Public Domain.
- Per tractate: Shabbat 24/25; Eruvin 24/25; Pesachim 24/25; Berakhot 20/25.
- Eight pending: six had no exact incipit match; two matched more than one segment (Eruvin 3b, segments 19/20; Berakhot 59b, segments 16/17). None was resolved by guessing. The exact eight filenames/outcomes are in the report.
- All 100 daf page requests returned HTTP 200 and page-level Vilna/NLI/Public Domain metadata; 92 canonical segment requests returned exact per-segment metadata. No Hebrew text or audio bytes were persisted.
- Audio downloads/listening: 0; human alignment reviews: 0; project training approvals: 0; split assignments: 0; ASR inference/training/weight changes: none. These are reference locators, not verified spoken alignment or 100 independent recordings.

The previous 20-row pilot overlaps this sample and is superseded for aggregate counts; do not sum 18/20 and 92/100. Next: extend metadata-only mapping to up to 100 candidates per tractate, one per unique daf/side, then select a small number for separate audio rights, full listening and blind human review.


### 400-row Sefaria metadata crosswalk queued — 31 December 2026

After the successful 100-row result, the workflow sample was expanded to `--per-tractate 100` (up to 400 total, 100 per tractate, unique daf/side page). Dedicated run [53033294039](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53033294039) is queued on current branch head `e36fd3b3af338d282b3854ae33f8cf365cd50876`. It has not started yet, so no new 400-row result is available.

The Stage-C test suite passed on the immediately preceding code/documentation head in run [53033282793](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53033282793). The crosswalk change only alters the per-tractate metadata sample size; no source code, model or editor runtime changed. Do not count the 400-row run as complete until its artifact is published and inspected. All audio/listening/training/split approvals remain zero.


## Full Meirushuli Sefaria crosswalk audit — 390 unique daf pages

Artifact [18358920764](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53033294039/artifacts/18358920764), run [53033294039](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53033294039), SHA-256 `6065701cc6b1d9ac10ff3a2003bca51de35a69ef26309d9920ba48678b5063de`. Full pending-row list and coverage analysis: `lab/asr_stage_c/MEIRUSHULI_SEFARIA_UNIQUE_PAGE_COVERAGE_2026-12-31.md`.

- Actual output was 390 rows, not 400: Shabbat 100, Eruvin 100, Pesachim 100, Berakhot 90. The filtered Berakhot pool contains only 90 unique parseable daf/side pages under the current filename parser.
- 360/390 exact unique segment locators, each separately fetched and verified as Hebrew Vilna Edition, NLI `NNL_ALEPH001300957`, Public Domain. Pending: 23 no exact incipit hit, 7 multiple-segment ambiguity.
- Per tractate exact: Shabbat 92/100; Eruvin 95/100; Pesachim 98/100; Berakhot 75/90.
- Independent output checks: 390 unique Commons SHA-1s/file titles/daf refs; no duplicate canonical ref among the 360 successes; no success with missing segment hash or wrong/missing segment rights metadata.
- The 2,999 exact filename+nearby-marker rows yield 2,944 parseable candidate rows and 692 distinct unique daf/side pages. 55 marker rows remain unparsed under the current rules. Thus after the 390-page pass, 302 distinct pages remain: 178 Shabbat, 100 Eruvin, 24 Pesachim, and 0 Berakhot.
- Follow-on run [53036170110](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53036170110) is using the previous 390-page output as an exclusion list. At last poll, its tests/downloads passed and page/segment queries were still running; no follow-on result is claimed yet.
- All audio/listening/human alignment/project training/split approvals remain 0. No inference/training/weight changes.


### 390-row dual-layer rights metadata join

The 390-row Sefaria crosswalk was joined by Commons SHA-1 against the full existing Commons candidate inventory: 390/390 matched; 0 missing. All 390 source file metadata rows report author `מאירושולי`, credit `Own work`, license label `CC0`, and an individual Commons file-page URL. All 390 remain `pending_manual_per_file_review` and `training_approval=not_approved`; no audio payloads were downloaded. This is file-page metadata evidence, not a project-side training authorization. The Sefaria Public Domain Hebrew Vilna reference is a separate text rights layer. See the appended audit in `MEIRUSHULI_SEFARIA_UNIQUE_PAGE_COVERAGE_2026-12-31.md`.

### Filename parser recovery queue

55 of the 2,999 exact filename+nearby-transcript-marker candidate rows remain unparsed under the current strict parser; linked Wikisource page distribution: Shabbat 32, Pesachim 9, Eruvin 7, Berakhot 7. They are documented separately in `MEIRUSHULI_FILENAME_PARSE_RECOVERY_55_2026-12-31.md`. Keep them pending; do not infer daf/side for malformed or incomplete names.


## Final closure of all 692 parseable unique daf/side pages — 31 December 2026

The follow-on exclusion-aware mapping has now completed successfully: [Actions 53036170110](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53036170110), artifact [18359172933](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53036170110/artifacts/18359172933), SHA-256 `2029b8786eb104df811235ceedb32406999fca53955bc248db39adf0b0b1416d`. It queried only the 302 pages absent from the previous 390-page artifact.

Combined result across both non-overlapping artifacts: **692 unique pages / 644 exact canonical refs with segment-level Public Domain verification / 48 pending** (35 no exact incipit match; 13 multi-segment ambiguity). Exact locator rate: 93.1%.

| Tractate | Unique pages | Exact segment + PD | Pending |
|---|---:|---:|---:|
| Shabbat | 278 | 260 | 18 |
| Eruvin | 200 | 189 | 11 |
| Pesachim | 124 | 120 | 4 |
| Berakhot | 90 | 75 | 15 |
| Total | 692 | 644 | 48 |

The 390-page and 302-page artifact sets have zero overlap in Commons SHA-1, filename and daf/side ref. Among the 644 exact successes, each has one canonical Sefaria reference, a Hebrew-segment SHA-256 and separate per-segment metadata stating Hebrew `Vilna Edition`, NLI catalogue source `NNL_ALEPH001300957`, and `Public Domain`. No canonical ref duplicates another.

The entire 692-row set also joins by Commons SHA-1 to 692/692 rows in the original Commons metadata inventory: author `מאירושולי`, credit `Own work`, license label `CC0`, file page URL present. The per-file audio status remains `cc0_metadata_observed_pending_project_review`; project training approvals remain 0. No audio payloads were downloaded/listened to; no local audio SHA-256, human alignment, or split assignment exists.

The 55 marker rows that the current strict parser cannot resolve remain in the separate recovery queue (`MEIRUSHULI_FILENAME_PARSE_RECOVERY_55_2026-12-31.md`). They are not additional distinct known daf pages until the parser and page locator are safely resolved. This closes the current well-parsed 692-page mapping scope; do not continue broad duplicate mapping.

Full combined report: `lab/asr_stage_c/MEIRUSHULI_SEFARIA_COMPLETE_692_PAGE_CROSSWALK_2026-12-31.md`. Machine-level 390+302 details: `MEIRUSHULI_SEFARIA_UNIQUE_PAGE_COVERAGE_2026-12-31.md` and the two Actions artifacts.

### CI after parser/exclusion updates

Stage-C [run 53036648072](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53036648072) passed 151 Python tests, 88 Node tests, and Python compileall. Browser/extension live E2E [run 53036648184](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53036648184) passed Chromium smoke and live E2E against pinned read-only editor; logs report `model_inference=false` and `production_files_modified=false`.

### Next work — leave locator discovery and move to bounded audio review

1. Select a small, balanced shortlist from the 644 exact-reference candidates; one per daf/source label and avoid repeated original recording sessions.
2. Re-open the individual Commons page for each selected file and verify its own author/source/license/Commons SHA-1/size before acquisition. The previous 692-row join is metadata evidence, not a fresh page re-open or a project-side permission.
3. Acquire only individually cleared files, record local SHA-256 and ffprobe metadata; no model inference yet.
4. Full listening and blind human alignment to the pinned Sefaria segment remain necessary. A matching incipit is only a locator, not complete audio/text verification.
5. Do not admit any candidate to Train/Validation/Test or change weights before these gates close. Keep this separate `tosafot_reading` lane; it does not establish spontaneous Gemara-shiur speaker diversity or a blind benchmark.


### Bounded 20-file Commons rights recheck

A deterministic shortlist builder and per-file Commons API recheck were added. The sample is five files per tractate, duration 60–180 seconds, only from the 644 exact-reference rows, with one occurrence of the source label, and unique SHA-1/daf/canonical ref. It downloads no audio and writes no transcript text. Method: `MEIRUSHULI_AUDIO_RIGHTS_SHORTLIST_20_METHOD_2026-12-31.md`.

Dedicated workflow [53037984405](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53037984405) has passed unit tests/compile and all three artifact downloads, generated the 20-row shortlist, and is currently re-opening individual Commons file pages to compare current SHA-1, byte size, author, credit, and CC0 1.0 metadata. Its per-file result artifact is not available yet; no pass/fail count is claimed. No audio bytes have been downloaded.

The first Stage-C run [53037931257] failed because a new test expected an empty selection when all candidates were pending; the implementation correctly fails closed with a ValueError when it cannot form the required per-tractate sample. The test was corrected to assert the fail-closed exception. Stage-C [53037984404](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53037984404) then passed 161 Python tests, 88 Node tests and compileall. This correction changes no runtime/model behavior.


### Individual Commons file-page recheck — 20/20 passed

Dedicated metadata-only workflow [53037984405](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53037984405) completed successfully, artifact [18360680191](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53037984405/artifacts/18360680191), SHA-256 `c0728974d45c31c1bf475a33e74ce2e38957574878abfe86a2432618d8316083`.

- Balanced shortlist: 20 candidates, five per tractate, 60–180 seconds; 20 unique SHA-1/file/page/canonical refs/source labels.
- Reopened all 20 Commons file pages. Exact SHA-1 matched 20/20; byte size matched 20/20; Artist `מאירושולי` 20/20; Credit `Own work` 20/20; LicenseShortName `CC0` plus CC0 1.0 LicenseUrl 20/20. Missing/mismatched metadata: 0.
- All 20 current page-level metadata records now have the status `individual_commons_page_metadata_match`. This is more current and stronger than the archived 692-row metadata join.
- Audio downloads/listening/local SHA-256: 0; human alignment reviews: 0; project training approvals: 0; split assignments: 0; inference/training/weights: none.

Full report with all 20 canonical references and SHA-1s: `MEIRUSHULI_20_FILE_COMMONS_RIGHTS_RECHECK_2026-12-31.md`.

**Next:** isolated technical QA of these 20 individually verified files, repeating byte count/SHA-1, computing local SHA-256 and ffprobe metadata. Temporary audio must be deleted after QA; upload only metadata/hash reports. Keep all training approval and split fields pending until full listening and blind human alignment.


### 20-file technical audio QA attempt and Wikimedia rate limit — 31 December 2026

First technical-QA run [53038622469](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53038622469) passed unit tests/compile and downloaded the 20-row rights-verified shortlist. Its live per-file preflight reopened all 20 Commons pages successfully (20/20). The first four temporary audio downloads also passed byte-size, Commons SHA-1, local SHA-256 and ffprobe. The fifth media request then received Wikimedia HTTP 429; the run failed closed and uploaded no partial artifact. Its cleanup path deletes the temporary audio directory on exception.

The downloader was updated to:
- honor numeric `Retry-After` headers;
- use conservative exponential backoff (for HTTP 429, 15 seconds doubling up to 120 seconds; for transient 5xx, 5 seconds doubling up to 45 seconds);
- wait 5 seconds between successful media downloads;
- retain the existing one-file-at-a-time hash/ffprobe checks and unconditional temporary-directory cleanup.

The revised unit tests check the rate-limit/backoff policy. Stage-C [run 53038999079](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53038999079) passed after this change. Revised technical-QA workflow [run 53039004002](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53039004002) is currently running on script commit `010f3a9833a52da826865eb722efd9d4a2b08326` and workflow commit `eeacde103b2e96488fdfe4312ff6ed071aa73ef9`. It has passed install, unit tests/compile and shortlist artifact download; the metadata recheck/media technical-QA step remains in progress. No revised run result or artifact is available yet.

No audio listening, transcription, ASR inference, model training, split assignment or weight change occurred. The 4 technical passes in the failed run are not counted as a complete 20-file batch result. Do not count the technical QA as complete until the revised run publishes a full report and confirms temporary audio deletion.


### Latest status update — 1 January 2027


### 20-file technical audio QA — completed successfully (1 January 2027)

Revised technical-QA workflow [53039004002](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53039004002) completed with **success**. The run re-opened all 20 individual Commons pages (20/20), downloaded each audio payload sequentially to the ephemeral runner, verified Commons SHA-1 and byte size (20/20), computed 20 distinct local SHA-256 hashes, and passed ffprobe on all 20 files. Total temporary media processed: 12,958,923 bytes. All 20 were Ogg/Vorbis; duration range 70.080–173.632 seconds.

The metadata-only artifact [18359704791](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53039004002/artifacts/18359704791) contains only `technical_qa_records.jsonl` and `technical_qa_report.json` (8,588 bytes; SHA-256 `9e3aa93439bf358855747b46b10695b162f1bf8a4835fd53f284220e21153477`). The workflow log confirms all 20 per-file SHA-1/SHA-256/ffprobe passes, `audio_payloads_retained_or_uploaded=0`, and `temporary_audio_deleted=true`. No audio file was included in the artifact.

This **does not** count as listening or speech/text alignment. Full listening: 0; blind human alignment: 0; ASR inference: no; model training: no; Train/Validation/Test admission: 0; project training approvals: 0. Different file hashes do not prove 20 independent original recording sessions or speakers.

Detailed per-file Commons SHA-1, local SHA-256, durations, sample rates, channels and approval boundary: [20-file technical QA report](https://github.com/kerenliron123-collab/GemachStationBuild/blob/torah-ws4-asr-editor-quality-20261230/lab/asr_stage_c/MEIRUSHULI_20_FILE_TECHNICAL_AUDIO_QA_2027-01-01.md).

**Next required gate:** human full-clip listening and blind comparison against the exact pinned Sefaria segment, with model predictions hidden; record clipping, partial coverage, mismatch/uncertainty and possible shared recording-session identity. Keep every item `not_approved` and out of all data splits until that review and project approval are complete. This update supersedes the earlier note that workflow 53039004002 was still in progress and the earlier instruction to run technical QA.



### Human review pack prepared — 1 January 2027

To move directly to the remaining required gate, a blind-to-model review kit has been committed on this research branch:
- CSV worksheet: `lab/asr_stage_c/MEIRUSHULI_20_FILE_BLIND_ALIGNMENT_REVIEW_2027-01-01.csv` — 20 records, five per tractate, randomized review order, Commons source-page links, exact pinned Sefaria refs and blank human-review fields.
- Review protocol: `lab/asr_stage_c/MEIRUSHULI_20_FILE_BLIND_ALIGNMENT_REVIEW_GUIDE_2027-01-01.md` — full-clip listening, exact-segment comparison, alignment classes, clipping and same-session checks. It explicitly excludes model predictions from the review.

The review pack contains links and metadata only; no audio media was retained or committed. Current gate remains 0/20 listened and 0/20 human-aligned. Do not use these files for training or any data split until a completed reviewer sheet is returned and approved. The review list is not a certified blind benchmark and unique file hashes do not prove independent original recording sessions.
