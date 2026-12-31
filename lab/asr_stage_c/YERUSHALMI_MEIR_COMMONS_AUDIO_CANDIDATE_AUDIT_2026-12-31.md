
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

**Counting caveat:** 1,686 is a category file-entry count only. It is not a count of audio files, unique recordings, speakers, or eligible training examples. It may include non-audio media and duplicate/variant files. The empty `בכורים` subcategory is counted as zero. No recording-level SHA1 deduplication has yet been completed across these 39 categories.

A 39-row category-count CSV is now stored at `lab/asr_stage_c/yerushalmi_meir_categories_2026-12-31.csv`. The earlier 13-file individually inspected sample remains a separate sample and does not represent the whole series. The previously observed duplicate/variant signals (including two Sheviit daf א entries) remain pending exact file-page and checksum comparison.

**Updated status:** 39/39 category counts inventoried; 1,686 raw file entries; 13 Ogg pages individually checked; full per-file metadata export and SHA1 dedup still incomplete; rights-approved examples 0; audio acquired 0; transcript alignment 0; blind-review candidates admitted 0. Keep this source candidate-only and `gemara_reading`-only. Do not use it for training, inference, or blind evaluation until rights, recording identity, transcript, and split isolation are cleared.
