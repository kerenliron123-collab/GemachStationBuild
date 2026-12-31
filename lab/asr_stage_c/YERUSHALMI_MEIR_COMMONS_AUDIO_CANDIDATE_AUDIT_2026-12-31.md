
# Yerushalmi Meir Commons audio series — metadata-only candidate audit
Date: 31 December 2026
Repository: kerenliron123-collab/GemachStationBuild
Research branch: torah-ws4-asr-editor-quality-20261230
Status: `CANDIDATE_ONLY_CC_BY_SA_4_0_AUDIO; NOT_APPROVED_FOR_ASR_USE`

## Executive result

A substantial Hebrew audio-reading series for the Jerusalem Talmud was identified under Wikimedia Commons category `Category:ירושלמי מאיר`.

- The parent category reports **39 tractate subcategories**.
- Nineteen subcategory counts were retrieved from the parent/category search surfaces. They total **771 Commons file entries**. This is a category-file count, not a deduplicated recording count; it is not yet an audio SHA-1 or original-session count.
- Thirteen individual Ogg file pages across 10 tractates were inspected. Each names `מאירושולי` as author, identifies the file as Own work, and declares **CC BY-SA 4.0**. Examples include Berakhot, Eruvin, Shekalim, Kiddushin, Ketubot, Peah, Pesachim, Sheviit, Chagigah and Sanhedrin.
- The visible files are long-form daf readings (roughly 5–28 minutes in the individual examples), not 30-second clips.
- This is a promising distinct `gemara_reading` lane. It is not spontaneous `gemara_shiur`.
- **No audio was downloaded or played.** No local SHA-256, audio/text alignment, human label approval, rights approval, inference or training occurred.

## 1. Category coverage — counts are Commons file entries

The parent category reports 39 subcategories. The following 19 category totals were visible in Commons category pages/search results:

| Tractate category | Commons files |
|---|---:|
| Bava Batra | 34 |
| Bava Metzia | 37 |
| Bava Kamma | 44 |
| Beitzah | 22 |
| Bikurim | 0 |
| Berakhot | 69 |
| Gittin | 53 |
| Demai | 34 |
| Horayot | 19 |
| Chagigah | 22 |
| Challah | 84 |
| Eruvin | 65 |
| Kiddushin | 48 |
| Sheviit | 31 |
| Terumot | 60 |
| Peah | 71 |
| Sukkah | 26 |
| Moed Katan | 19 |
| Maaser Sheni | 33 |
| **Total across these 19 subcategories** | **771** |

Sources:
- Parent category: [Category:ירושלמי מאיר](https://commons.wikimedia.org/wiki/Category:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8) — 39 subcategories and the first 11 counts.
- Individual category pages: Berakhot, Eruvin, Kiddushin, Sheviit, Terumot, Peah, Sukkah, Moed Katan and Maaser Sheni.
- These counts are *category members*, not verified unique recordings. For example, the Sheviit category lists two different files for daf א, so duplicates/variants require content-hash deduplication.

## 2. Individual file-page spot checks

The following file pages were individually surfaced and checked for title, duration/size, author/source and license declaration. All 13 report author `מאירושולי`, source `Own work`, and CC BY-SA 4.0.

| Tractate | Daf | Duration | File size | Page |
|---|---|---:|---:|---|
| Berakhot | ד | 16:04 | 7.32 MB | [file page](https://commons.wikimedia.org/wiki/File:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8_%D7%9E%D7%A1%D7%9B%D7%AA_%D7%91%D7%A8%D7%9B%D7%95%D7%AA_%D7%93%D7%A3_%D7%93.ogg) |
| Berakhot | כא | 11:38 | 6.47 MB | [file page](https://commons.wikimedia.org/wiki/File:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8_%D7%9E%D7%A1%D7%9B%D7%AA_%D7%91%D7%A8%D7%9B%D7%95%D7%AA_%D7%93%D7%A3_%D7%9B%D7%90.ogg) |
| Berakhot | לה | 12:51 | 7.05 MB | [file page](https://commons.wikimedia.org/wiki/File:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8_%D7%9E%D7%A1%D7%9B%D7%AA_%D7%91%D7%A8%D7%9B%D7%95%D7%AA_%D7%93%D7%A3_%D7%9C%D7%94.ogg) |
| Shekalim | א | 4:57 | 2.36 MB | [file page](https://commons.wikimedia.org/wiki/File:%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8_%D7%9E%D7%A1%D7%9B%D7%AA_%D7%A9%D7%A7%D7%9C%D7%99%D7%9D_%D7%93%D7%A3_%D7%90.ogg) |
| Kiddushin | מו | 7:47 | 2.36 MB | [file page](https://commons.wikimedia.org/wiki/File:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8_%D7%A7%D7%99%D7%93%D7%95%D7%A9%D7%99%D7%9F_%D7%9E%D7%95.ogg) |
| Sanhedrin | נד | 6:35 | 2.06 MB | [file page](https://commons.wikimedia.org/wiki/File:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8_%D7%A1%D7%A0%D7%94%D7%93%D7%A8%D7%99%D7%9F_%D7%A0%D7%93.ogg) |
| Sanhedrin | לא | 10:40 | 3.48 MB | [file page](https://commons.wikimedia.org/wiki/File:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8_%D7%A1%D7%A0%D7%94%D7%93%D7%A8%D7%99%D7%9F_%D7%9C%D7%90.ogg) |
| Sanhedrin | ג | 9:23 | 3.09 MB | [file page](https://commons.wikimedia.org/wiki/File:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8_%D7%A1%D7%A0%D7%94%D7%93%D7%A8%D7%99%D7%9F_%D7%92.ogg) |
| Ketubot | כד | 7:46 | 2.28 MB | [file page](https://commons.wikimedia.org/wiki/File:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8_%D7%9B%D7%AA%D7%95%D7%91%D7%95%D7%AA_%D7%9B%D7%93.ogg) |
| Peah | ג | 22:42 | 11.60 MB | [file page](https://commons.wikimedia.org/wiki/File:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%A1%D7%9B%D7%AA_%D7%A4%D7%90%D7%94_%D7%93%D7%A3_%D7%92.ogg) |
| Pesachim | ב | 13:54 | 6.87 MB | [file page](https://commons.wikimedia.org/wiki/File:%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8_%D7%9E%D7%A1%D7%9B%D7%AA_%D7%A4%D7%A1%D7%97%D7%99%D7%9D_%D7%93%D7%A3_%D7%91.ogg) |
| Sheviit | ד | 28:25 | 16.76 MB | [file page](https://commons.wikimedia.org/wiki/File:%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8_%D7%9E%D7%A1%D7%9B%D7%AA_%D7%A9%D7%91%D7%99%D7%A2%D7%99%D7%AA_%D7%93%D7%A3_%D7%93.ogg) |
| Chagigah | יז | 13:44 | 3.94 MB | [file page](https://commons.wikimedia.org/wiki/File:%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8_%D7%97%D7%92%D7%99%D7%92%D7%94_%D7%99%D7%96.ogg) |

Commons exposes checksums on only a subset of the search-indexed pages in this pass. A few visible examples include:
- Ketubot כד: `5c109fc11d808588b64a680ee8ab6789557fb1d0`.
- Kiddushin מו: `da4b5bd106727216080316a0a268cacaa3814bcc`.
- Sanhedrin ג: `fa1fe0831c16d5db00b47a06ec7ee5ac65a64436`.

These checksum values are Commons file metadata, not local SHA-256. The sample CSV preserves a blank when a checksum was not directly visible. Do not fill blanks by inference.

## 3. Audio/text linkage and label risk

Commons file pages show usage on Hebrew Wikisource subpages, e.g.:
- [Kiddushin, chapter 4 subpage](https://he.wikisource.org/wiki/%D7%91%D7%99%D7%90%D7%95%D7%A8%3A%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%9E%D7%A1%D7%9B%D7%AA_%D7%A7%D7%99%D7%93%D7%95%D7%A9%D7%99%D7%9F) and [the chapter-one Leiden-layout page](https://he.wikisource.org/wiki/%D7%91%D7%99%D7%90%D7%95%D7%A8%3A%D7%99%D7%A8%D7%95%D7%A9%D7%9C%D7%9E%D7%99_%D7%9E%D7%90%D7%99%D7%A8/%D7%9E%D7%A1%D7%9B%D7%AA_%D7%A7%D7%99%D7%93%D7%95%D7%A9%D7%99%D7%9F/%D7%94%D7%93%D7%A4%D7%A1%D7%94_%D7%A2%D7%9D_%D7%9C%D7%99%D7%99%D7%93%D7%9F_%28%D7%A4%D7%A8%D7%A7_%D7%A8%D7%90%D7%A9%D7%95%D7%9F%29).
- These subpages are marked `לא בדוק` (not reviewed).
- At least one page contains the classical Yerushalmi text in a printed/Leiden layout, and related pages also include the modern `באר משה` explanation/commentary. Do not treat the whole page as a verbatim audio transcript. Separate the classical base text from modern explanatory layer; the audio-to-text exact alignment has not been checked.
- The page's exact reference edition and licensing must be pinned and recorded separately from the audio license.

## 4. Rights and model-use blocker

The 13 inspected audio file pages each declare **CC BY-SA 4.0**, with attribution and share-alike terms. Examples directly show author `מאירושולי`, Source `Own work`, and CC BY-SA 4.0.

This is not project training approval:
- The implications of CC BY-SA 4.0 for the planned model training/weights, fine-tuned model distribution and derived corpora remain unresolved.
- Per-recording rights approval: 0.
- Full audio hashes calculated locally: 0.
- Recording-level duplicate audit: not run.
- Audio-to-reference alignment/human review: 0.
- Fresh blind-test candidates admitted: 0.

Treat the audio and the linked Wikisource text as separate rights layers. The Wikisource pages are user-generated/unreviewed, and may contain both classical source text and a modern commentary. The fact that the Ogg file page has CC BY-SA 4.0 does not automatically clear all text layers or exact source editions.

## 5. Suitability and limitations

- Correct lane: `gemara_reading` (reading of Yerushalmi text).
- Not `gemara_shiur`: this is not a collection of spontaneous lectures.
- A single named author/creator appears on the checked pages. The voice itself has not been listened to or compared, so speaker identity is not independently established. Do not claim speaker diversity.
- 771 category file entries in the 19 visible subcategories are ample for further inventory but not a count of distinct recordings. Duplicate variants, multiple files for a daf and duplicate SHA1 groups must be resolved before admission.
- The old Portal Eval leakage does not automatically apply to this Commons source, but this candidate must be checked against every existing project Train/Validation/Test source and any pretrained-source disclosures before any use.

## 6. Next permitted actions

1. Complete metadata-only inventory of all 39 category subcollections: file title, exact file-page URL, duration, file size, Commons SHA1, author, source, license, upload date, linked Wikisource page.
2. Deduplicate by Commons SHA1; inspect all files with duplicate/variant daf titles.
3. Record the exact underlying reference edition and split base text from explanatory commentary; preserve uncertain/mixed layers as pending.
4. Obtain an explicit project-side decision on CC BY-SA 4.0 model training/derivatives and text use before downloading audio.
5. Only after rights are cleared, acquire selected audio through authorized path, compute local SHA-256, validate each full recording, then human-review the exact transcript without ASR suggestions.
6. Build all splits by full recording identity; no daf chunks from one original audio recording may cross Train/Validation/Test. Keep this candidate entirely in `gemara_reading`.

## 7. Local metadata sample

The attached `yerushalmi-meir-sample.csv` contains 13 individually inspected file-page entries and the fields visible from Commons. Its checksum column is intentionally blank where the exact Commons checksum was not present in inspected metadata. It contains no audio data or transcript text.

SHA-256 of the CSV: `3adc932a6c7ba40401cc294d018af58db32019b7606f057c10fabb07980f1bde`.

## Decision

**Keep candidate-only and rights-pending.** This is the strongest domain-matched public lead found so far after Portal Eval was disqualified. The category structure suggests the scale needed for a 20-recording set, but it is a single-author series, file entries are not deduplicated identities, source text pages are unreviewed, and CC BY-SA 4.0 model-use obligations are not decided. No audio, text import, inference, training, weight change, main/production edit, merge or deployment occurred.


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
