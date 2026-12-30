# Wikimedia Torah cantillation inventory — verified metadata results
Date: 30 December 2026
Branch: `torah-ws4-asr-editor-quality-20261230`

## Executive result

The metadata-only inventory completed successfully on run [52849733739](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849733739), commit `4b3687665a0436451963d9caa5c6c3b781599831`.

- 7 parser/unit tests passed.
- All 96 linked Wikisource index pages were parsed.
- The source-index pages produced 2,051 file-to-index mapping rows and 1,867 unique mapped file titles.
- Combined Commons asset inventory: 2,000 unique file titles, including 1,124 members of the Asael Torah/Haftarah category.
- 133 files in the Asael category were not directly mapped by the Vayavinu index in this pass.
- 52 mapped files lacked adequate Commons image metadata; their licence/provenance is pending.
- 1,913 rows have an empty fifth/template-detail field. Another 138 rows have non-empty detail text, but that field is not always a verse range. The corrected classifier found 34 rows containing explicit verse spans (43 spans total): 24 rows with a standalone span, 5 with one span embedded in explanatory notes, and 5 with multiple spans. It classified 51 rows as chapter units/chapter labels, 11 as descriptive boundaries, and 42 as free-text notes/other. Do not infer a verse range from an aliyah number, filename or usual custom; even extracted spans remain draft reference candidates pending full-audio and edition verification.
- 1,353 conservative index-page/section/detail grouping keys are emitted by the corrected manifest. These are grouping aids for deduplication and leakage review, **not** verified recording IDs or independent-source counts.
- The index has 25 distinct reader-label strings. These are labels, not a verified count of real speakers; one label can cover many files, and alternate aliases may represent the same person.
- 84 duplicate-content SHA-1 groups were found among the 1,948 files for which Commons returned a SHA-1. These groups contain 192 filenames, i.e. 108 excess filenames beyond one file per identical content hash. The asset inventory has 1,840 unique SHA-1 values.
- 0 audio payloads were downloaded. 0 files are rights-approved for project training; 0 model-training approvals have been issued.

## Index coverage by collection

| Wikisource index family | Index pages | Mapping rows |
|---|---:|---:|
| Weekly parashot | 54 | 1,092 |
| Calendar / special readings | 11 | 301 |
| Ketuvim | 11 | 284 |
| Neviim | 8 | 234 |
| Combined parashot | 1 | 124 |
| Torah text selections (including Shema / Aseret HaDibrot) | 2 | 9 |
| Torah-book index pages | 5 | 0 |
| Other Vayavinu index pages | 4 | 7 |
| **Total** | **96** | **2,051** |

The 96 page revisions are recorded by page title, revision ID and timestamp in the exported JSONL; there were no pages missing revision metadata. The five dedicated Torah-book index pages currently contain no matching `קובץ טעמים` records, even though the weekly-parasha pages contain many Torah recordings.

## Commons licence metadata distribution

Counts below refer to the union of Commons category members and files found in the Vayavinu index (2,000 file titles). The Commons metadata label is not, by itself, an approval for this project's training use.

| Commons licence label | Files |
|---|---:|
| CC BY-SA 3.0 | 1,473 |
| CC BY-SA 4.0 | 395 |
| CC BY 2.5 | 67 |
| CC0 | 7 |
| Public domain | 6 |
| Missing / no usable licence metadata | 52 |
| **Total** | **2,000** |

For CC BY-SA files, legal review of share-alike obligations for adapted/trained model weights and any redistribution is still required. Do not assume a model-weight licensing outcome. File, index-page and underlying Tanakh-edition rights are separate layers and must be recorded separately.

## Candidate set with individually checked CC0 / Public Domain file pages

The following 13 files are the best initial rights-screened shortlist because each Commons file page was individually inspected and carries either CC0 1.0 or an explicit Public Domain statement. They remain `candidate_only_not_training_approved`: the audio has not been downloaded, checked by listening, hashed locally, or reconciled to a pinned Tanakh text edition.

### A. CC0 1.0 — AdoniTzedek, Parashat Lech Lecha

Each file page identifies the uploader/author as AdoniTzedek, labels the file “Own work”, and declares CC0 1.0.

| File page | Index section | Commons SHA-1 |
|---|---|---|
| [Lech Lecha 1](https://commons.wikimedia.org/wiki/File:Ac_Genesis_Lekh_Lekha-1_AdoniTzedek.oga) | ראשון | `c746b157754ad67bef563b8cd8361cf616797f02` |
| [Lech Lecha 2](https://commons.wikimedia.org/wiki/File:Ac_Genesis_Lekh_Lekha-2_AdoniTzedek.oga) | שני | `b5f71425509cd725459d0b72092463542b38a184` |
| [Lech Lecha 3](https://commons.wikimedia.org/wiki/File:Ac_Genesis_Lekh_Lekha-3_AdoniTzedek.oga) | שלישי | `301a823d5a9fd32c0e4ba044d41c44113447b2ba` |
| [Lech Lecha 4](https://commons.wikimedia.org/wiki/File:Ac_Genesis_Lekh_Lekha-4_AdoniTzedek.oga) | רביעי | `7fee90b4bb71339996c77811c9f77e7fbade53d1` |
| [Lech Lecha 5](https://commons.wikimedia.org/wiki/File:Ac_Genesis_Lekh_Lekha-5_AdoniTzedek.oga) | חמישי | `f55b8300d41145c7e10cd29eb91b7dbec237cc1d` |
| [Lech Lecha 6](https://commons.wikimedia.org/wiki/File:Ac_Genesis_Lekh_Lekha-6_AdoniTzedek.oga) | ששי | `20a69f28dc18caf32c899641a1130f49422ddd52` |
| [Lech Lecha 7](https://commons.wikimedia.org/wiki/File:Ac_Genesis_Lekh_Lekha-7_AdoniTzedek.oga) | שביעי | `91b6519174279e82d407cf4271957fefdfe4a9aa` |

These are seven distinct file contents, but all are one reader's sequential aliyot from the same parashah. Do not describe them as seven speakers or seven independent recording sessions. The index records the aliyah names but does not provide exact verse ranges for these seven files.

### B. Public Domain — Nombody, Parashat Chukat first aliyah variants

The five pages identify Joshua Hosseinof as author and contain Public Domain statements. They are five pronunciation/tradition variants of the **same first aliyah** of Chukat. All five must share one passage/leakage group; they must not be split between Train, Validation and Test.

| File page | Index melody / tradition | Commons SHA-1 |
|---|---|---|
| [Chukat 1 — Ashkenaz](https://commons.wikimedia.org/wiki/File:Df_Numbers_%E1%B8%A4uqqat-1_Nombody_Ashkenaz.oga) | אשכנזי | `074a8e612d9cd828af624eadffa02d735dfbf6ad` |
| [Chukat 1 — Morocco](https://commons.wikimedia.org/wiki/File:Df_Numbers_%E1%B8%A4uqqat-1_Nombody_Morocco.oga) | ספרדי־מרוקאית | `f63b4b96cab26d3e87f262690b32a3d977513456` |
| [Chukat 1 — Portugal](https://commons.wikimedia.org/wiki/File:Df_Numbers_%E1%B8%A4uqqat-1_Nombody_Portugal.oga) | ספרדי־פורטוגזית | `8a46143c4a6aca2e347c433ee84a321b2af4ac77` |
| [Chukat 1 — Turkey](https://commons.wikimedia.org/wiki/File:Df_Numbers_%E1%B8%A4uqqat-1_Nombody_Turkey.oga) | ספרדי־טורקית | `8c3ca2af27d81cd1832951ae83c47799a0c8686b` |
| [Chukat 1 — Yerushalmi](https://commons.wikimedia.org/wiki/File:Df_Numbers_%E1%B8%A4uqqat-1_Nombody_Yerushalmi.oga) | ספרדי־ירושלמי | `3e69b757199155f352926a13e88610e01f6cf042` |

The Wikitext index gives the aliyah name but no exact verse range for these five files. The exact range must be checked against the complete audio and a pinned text edition; do not derive it from the filename or from a customary aliyah division.

### C. Public Domain — Orel Zion, Parashat Bereshit first aliyah

- [Bereshit 1 — Orel Zion](https://commons.wikimedia.org/wiki/File:Aa_Genesis_Bereshit-1_Orel_Zion.oga)
- Commons page identifies Orel Zion, gives an explicit Public Domain dedication, and reports an Ogg audio file.
- Vayavinu index maps it to Parashat Bereshit, first aliyah, reader label `אוראל`, melody `ספרדית`, pronunciation `ישראלית`, and exact range `א,א-ב,ג`.
- Commons SHA-1: `294c47855e1543d4cdcdb57cd54ab80cb5d4c02e`.

## Required use gates for the 13-file shortlist

1. Do not download audio until the exact selected files are frozen in a source manifest and the rights record is preserved.
2. After authorized retrieval, compute local SHA-256 and verify it against the Commons file metadata where an equivalent hash is available. Commons' SHA-1 is a duplicate-screening signal, not a substitute for a local content hash.
3. Listen to the full audio. The index page and aliyah label are not proof of every spoken/sung word or the precise verse boundary.
4. Reconcile against one named, pinned Tanakh text edition. Only Orel Zion's Bereshit file currently has an exact range in the Vayavinu index among these 13 files.
5. Assign each source passage/recording group wholly to one split. Keep five Chukat variants together; keep all seven Lech Lecha sequential aliyot in a single recording/source group unless evidence proves they were separate recording sessions. Do not claim speaker disjointness from uploader labels.
6. Preserve attribution, source URLs and the individual file-page license statement. For CC0/Public Domain candidates, keep the license review record anyway; the project training decision is separate.
7. Keep `rights_approved=false` and `training_approval=not_approved` until the project-side rights review and data quality checks pass.

## Artifact and integrity

- Workflow: [52849733739](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849733739)
- Artifact: `torah-cantillation-metadata-52849733739`, ID `18282665033`
- Artifact SHA-256: `544b1810b3fc9c6f0f57be017ac3e0cfd42d03ad2e32905ddb4dbd87b2b19aa5`
- The artifact contains only `vayavinu_audio_mappings.jsonl`, `commons_audio_assets.jsonl`, and `inventory_report.json` (metadata only).
- The inventory's page revisions are pinned in the mapping rows.
- No audio data or transcripts were downloaded; no dataset rows were imported; no human review was fabricated; no weights or production files changed.

## Decision

The 13 CC0/Public Domain files form a practical first *candidate review queue* for the Tanakh cantillation lane, not an approved training corpus. The major constraints are the missing verse ranges for 12/13 files, shared passage/session groupings, no local audio hashes/listening verification yet, and the model-derivative review for the much larger CC BY-SA portion of the corpus. Keep this entire lane separate from Gemara shiur ASR.
## Machine-readable candidate review queue

Created `WIKIMEDIA_TORAH_CANTILLATION_CANDIDATE_QUEUE_2026-12-30.jsonl` with 13 rows, one for each individually checked CC0/Public Domain file page. Each row includes the Commons file page, asserted file-level licence, Commons SHA-1, index passage/aliyah fields, reader label, melody/pronunciation, grouping key, and fail-closed defaults: `rights_approved=false`, `training_approval=not_approved`, `audio_payload_downloaded=false`, and no local SHA-256 yet. This is a review queue only; it is not an SFT/ASR manifest and must not be passed to a trainer.


## Correction to the first inventory's reference-field interpretation — 30 December 2026

The fifth field of the source Wikitext template is general detail text, not a guaranteed verse-range field. The first report version treated any nonempty value as if it were an exact reference; that interpretation was too broad. The parser was corrected and the complete metadata scan rerun successfully on [run 52851005819](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52851005819).

Corrected counts across 2,051 mapping rows:
- 1,913 have no detail text.
- 138 have some detail text.
- 34 rows contain one or more explicit-looking verse spans; total extracted spans: 43.
- Of those 34 rows: 24 are a standalone span, 5 have one span embedded in notes, and 5 have multiple spans. The multi-span rows (notably daily Samuel reading segments) must preserve all their segments; they must not be reduced to a single continuous range.
- 51 rows are chapter units/chapter labels, 11 are descriptive boundary notes, and 42 are free-text notes or other details.
- The new `passage_group_key` is a conservative page/section/detail grouping helper, not a recording or speaker identity.

This corrects the prior wording that had described 138 nonempty details as verse ranges. The 13-file CC0/Public Domain shortlist remains unchanged: among those 13, only the Orel Zion Bereshit file has an explicit span in its index row. All other candidate references remain pending.

Corrected artifact:
- Workflow: [52851005819](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52851005819)
- Artifact ID: `18282007488`
- SHA-256: `15d81e1c71ff3176cc313a6f853e3f7f87692791b4f0b191374916c113a00b30`
- 9 parser tests passed. No audio bytes downloaded.
## Additional licence tracks — CC BY 2.5 and Dovi Samuel readings

### CC BY 2.5 metadata track

- 67 Commons assets carry a CC BY 2.5 `LicenseShortName` metadata value, each with a different Commons SHA-1.
- The 67 assets produce 69 Vayavinu mapping rows across 13 index pages: weekly parashot 35 mappings, Ketuvim 20, calendar readings 10, and combined parashot 4.
- The Commons uploader is `Nevuchadnezzar` for 65 and `Berlowitz` for 2. The Vayavinu reader-label counts are `Nahum` 49, `נבוכדנאצר` 14, `נחום` 4, and `Berlowitz` 2. Uploader, asserted author and reader label are not automatically interchangeable; several file descriptions say the author is assumed from the uploader.
- Seven rows have an explicit verse span; all seven are the sequential first-through-seventh aliyot of Bereshit under the `Nahum` reader label. They are one parasha/reader sequence, not seven independent speakers or seven blind-test sources.
- The remaining 60 files have chapter/detail/blank fields rather than an explicit verse span in the source index.

Decision: `pending_per_file_page_and_author_review`. This is potentially useful because CC BY 2.5 is not a share-alike licence, but attribution, file-level authorship/permission and any model-derivative obligations still require review. Do not import/train based only on the Commons API licence label.

### Dovi — Samuel monthly-reading series

The index contains 10 mapped Dovi recordings for the first 10 daily sections of a one-month Samuel reading schedule (files `H Samuel-M01` through `H Samuel-M10`). Commons metadata says CC BY-SA 4.0 and the uploader/author is Dovi. The Wikitext details include explicit verse spans: some files contain one span and others contain multiple non-contiguous spans, which must all be preserved. These are 10 recordings by one reader in one book-reading series, not a 20-recording independent blind set. The model-weight/share-alike implications remain unresolved.

The CC BY 2.5 and Dovi series are useful future candidate tracks, but neither changes the zero project-side training approvals and neither is ready for blind evaluation. The full JSONL inventory has the relevant metadata and exact Commons file titles.
