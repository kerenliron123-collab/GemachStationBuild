# Meirushuli Tosafot audio — metadata triage and variant queue

Date: 31 December 2026  
Branch: `torah-ws4-asr-editor-quality-20261230`  
Scope: metadata-only analysis of the existing inventory artifact; no audio or transcript payloads accessed.

## Outcome

The full metadata artifact from Actions run `52961133668` (artifact `18328137625`, SHA-256 `bdded40d25e2d7181e9d0ede32bafcb3fa68e0ade546b629e6626ebb96df9993`) was downloaded and analysed locally. Only the existing metadata JSONL files were used.

| Check | Result |
|---|---:|
| Tosafot audio filename candidates | 3,457 |
| Distinct Commons file pages | 3,457 |
| Distinct Commons SHA-1 values | 3,457 |
| Candidate pages with CC0 metadata label | 3,457 |
| Candidate pages with author `מאירושולי` | 3,457 |
| Candidate pages with credit `Own work` | 3,457 |
| Candidates with a Wikisource global-usage mapping | 3,350 |
| Candidates linked to the author's Wikisource subpage | 3,298 |
| Distinct Wikisource page titles | 1,471 |
| Total Wikisource usage rows | 6,665 |
| Candidates without a Wikisource global-usage mapping | 107 |
| Unique `source_as_listed` labels | 3,424 |
| Repeated `source_as_listed` groups | 33 groups (33 extra file entries) |
| Local audio SHA-256 values | 0 |
| Audio payloads downloaded / listened to | 0 / 0 |
| Project rights approvals / training approvals | 0 / 0 |
| Separate text-rights approvals | 0 |

The 3,457 unique Commons SHA-1 values show that the listed file payloads have different Commons checksums. They do **not** prove 3,457 independent original recording sessions: re-encodes, alternate takes, copied readings, or shared underlying recordings can have different file hashes. The 33 repeated source-label groups are therefore a useful manual variant queue, not automatic duplicates. They must not be collapsed or split across partitions without content-level review.

3,056 candidate files have listed durations between 60 and 600 seconds. Duration and metadata are triage signals only; no acoustic or transcript quality has been checked.

## Text crosswalk findings

The inventory has 6,665 Wikisource usage rows across 1,471 distinct page titles. The author subpage is linked from 3,298 candidate files. Earlier manual spot-checks found explicit filename-like `תמלול` labels for selected Tosafot entries on Pesachim 49a, Shabbat 119a and Eruvin 92a. These are useful page-level locator examples, not proof that all linked files have transcripts or that every spoken word matches the associated text.

Wikisource pages can include multiple layers: classical Gemara/Rashi/Tosafot text, user-added transcript labels and modern Hebrew explanation. Keep the candidate reference tracks separate. Do not use the whole page as the reference for a file named after one Tosafot paragraph. The Wikisource page/text layer has a rights status separate from the audio file's CC0 metadata; all candidate text rights remain pending separate review.

## Companion review files

Two metadata-only CSVs were generated in this work session and are provided as downloadable companions: `MEIRUSHULI_TOSAFOT_METADATA_REVIEW_QUEUE_2026-12-31.csv` (one row per candidate, 3,457 rows) and `MEIRUSHULI_SOURCE_LABEL_VARIANT_CANDIDATES_2026-12-31.csv` (the 33 repeated source-label groups expanded to individual rows). They preserve file-page URLs, page IDs/revisions, Commons SHA-1, duration/size/MIME, source labels, tractate hints, Wikisource usage links, and pending rights/training fields. These are triage queues only, not Stage-C manifests; the CSV files themselves are attached to the conversation and are not committed to the repository.

## Decision

The metadata inventory is now converted into a deterministic review queue. **No Meirushuli candidate is approved for training, Validation, or Test.** The CC0 page metadata is encouraging, but before audio acquisition the project still needs a recorded rights decision and separate treatment of the linked text rights. After clearance, a small candidate batch can be acquired, locally SHA-256 hashed, fully listened to, and aligned to an identified text edition by a human reviewer with model suggestions hidden for any blind-test reference.

Keep this collection in `tosafot_reading`. It is one uploader/author series and does not establish speaker diversity or spontaneous `gemara_shiur` performance. Keep it separate from Tanakh cantillation, Yerushalmi Meir, and Portal Daf Yomi reading data. Portal Eval remains rejected as a fresh test because the full official Train/Eval audit found 437/437 Eval rows source/entry-overlapping with Train.

## Next action

Complete an automated page-level crosswalk for the 1,471 linked Wikisource page titles, checking whether each candidate filename maps to a distinct `תמלול` entry and recording the page revision and page-license notice. Continue to keep all rows pending; the result of that pass will be a review-priority queue, not an audio approval. Do not download any audio until the project-side rights gate is closed.


## Completed Wikisource candidate crosswalk — 31 December 2026

The metadata-only crosswalk subsequently completed in Actions run `53026174391` (artifact `18354509790`; SHA-256 `7990fdc725c348c3d032b700969b15e6042840456f2d6967c564bf294f8c7e89`). It fetched all 726 author subpages linked by 3,298 candidate rows.

- 2,999 rows matched exact normalized filename stems plus a nearby `תמלול` marker.
- 299 rows had the filename stem but no nearby `תמלול` marker.
- 52 files had only public/other Wikisource usage; 107 had no Wikisource usage.
- Exact-marker rows span 691 distinct pages and 2,998 source labels.
- Wikisource site rights metadata states CC BY-SA 4.0, independently of Commons audio metadata CC0 1.0.
- These are candidate text locators, not verified audio/transcript alignments. No audio or transcript payload was retrieved or saved; local SHA-256, human reviews and rights approvals remain zero.

A balanced 100-row review-priority queue was generated (25 candidates per tractate for Shabbat, Eruvin, Pesachim and Berakhot; one per page/source label; listed duration 60–600 seconds). This is not a set of 100 proven independent recordings. The next action is to decide the paired audio/text rights path before any audio acquisition.
