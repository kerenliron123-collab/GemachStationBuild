# Meirushuli — Bavli/Tosafot audio source audit
Date: 31 December 2026
Status: `candidate_only_metadata_reviewed_audio_not_inspected`
Research branch: `torah-ws4-asr-editor-quality-20261230`

## Executive result

A potentially high-value, Talmud-domain read-speech collection was found in the Wikimedia Commons uploads of `מאירושולי`.

A manual scan of the first eight consecutive 50-entry pages in the uploader's Commons file list found **at least 374 file-list entries whose filenames identify audio recordings of Tosafot in tractate Pesachim**. The list spans many folio-side references and named Tosafot incipits, approximately Pesachim 26a–67b. This is a count of listed filenames, not a deduplicated count of unique recordings or a count of files whose licenses have all been checked.

The files look like short, source-specific readings of individual Tosafot paragraphs, rather than spontaneous Gemara shiur recordings. They belong in a separate `gemara_reading` / `tosafot_reading` lane. They must not be mixed into the spontaneous Gemara-shiur benchmark or Tanakh-cantillation lane.

## How the 374 minimum was counted

The uploader's file list presents 50 entries per page. The first eight consecutive pages were inspected manually:

| Upload-list page | Tosafot/Pesachim filename entries |
|---|---:|
| Newest page (mixed uploads, 23 non-Talmud items among the 50) | 27 |
| Next page | 50 |
| Next page | 50 |
| Next page (one Maimonides audio item) | 49 |
| Next page (one Maimonides audio item) | 49 |
| Next page | 50 |
| Next page (one Maimonides audio item) | 49 |
| Next page | 50 |
| **Total minimum** | **374** |

The filenames encode tractate, daf/side, and usually the beginning of the Tosafot passage. Examples span Pesachim 26 through 67. The uploader list marks the audio entries “Uploaded own work with UploadWizard”; that upload-list message alone does not establish the exact file license or confirm the identity of the recorded voice.

The inspected list includes apparent duplicate/variant names, e.g. entries with and without a leading dot and near-identical passage names with different file sizes. Therefore:
- 374 is a minimum count of matching file-list entries.
- It is not 374 verified unique recordings.
- Commons SHA-1 and, after authorized acquisition, local SHA-256 must be used for deduplication.
- Same-title variants must remain grouped until audio and checksums clarify whether they are duplicates, re-recordings, or alternate takes.

Primary list: [Commons uploads by מאירושולי](https://commons.wikimedia.org/wiki/Special:ListFiles/%D7%9E%D7%90%D7%99%D7%A8%D7%95%D7%A9%D7%95%D7%9C%D7%99).

## File-page spot checks

Four representative pages from different dates in the series were inspected. All four say Source = Own work, Author = מאירושולי, and declare CC0 1.0 on the individual file page:

1. [Tosafot Berakhot 35a — כיצד מברכין](https://commons.wikimedia.org/wiki/File:%D7%AA%D7%95%D7%A1_%D7%91%D7%A8%D7%9B%D7%95%D7%AA_%D7%9C%D7%94_%D7%90_%D7%9B%D7%99%D7%A6%D7%93_%D7%9E%D7%91%D7%A8%D7%9B%D7%99%D7%9F.ogg): 3:06; Commons SHA-1 `55e059a0ac43fa0af6ad7e6c12e42b05295ad2e8`; uploaded 9 July 2025.
2. [Tosafot Pesachim 5, 62a — מאי שנא טומאה](https://commons.wikimedia.org/wiki/File:%D7%AA%D7%95%D7%A1_%D7%A4%D7%A1%D7%97%D7%99%D7%9D_5_%D7%A1%D7%91_%D7%90_%D7%9E%D7%90%D7%99_%D7%A9%D7%A0%D7%90_%D7%98%D7%95%D7%9E%D7%90%D7%94_%D7%93%D7%A4%D7%A9%D7%99%D7%98%D7%90_%D7%9C%D7%99%D7%94_%D7%95%D7%9E%D7%90%D7%99_%D7%A9%D7%A0%D7%90_%D7%A2%D7%A8%D7%9C%D7%94_%D7%93%D7%9E%D7%A1%D7%A4%D7%A7%D7%90_%D7%9C%D7%99%D7%94.ogg): 15:27; uploaded 10 July 2026.
3. [Tosafot Pesachim 4, 56b — מוכן לעורבים](https://commons.wikimedia.org/wiki/File:%D7%AA%D7%95%D7%A1_%D7%A4%D7%A1%D7%97%D7%99%D7%9D_4_%D7%A0%D7%95_%D7%91_%D7%9E%D7%95%D7%9B%D7%9F_%D7%9C%D7%A2%D7%95%D7%A8%D7%91%D7%99%D7%9D.ogg): 5:54; Commons SHA-1 `a414a74e1a3a3fe913a5daeaa234a1f921d5b3a3`; uploaded 5 July 2026.
4. [Tosafot Pesachim 3, 49a — ושורפו לפני הבירה](https://commons.wikimedia.org/wiki/File:%D7%AA%D7%95%D7%A1_%D7%A4%D7%A1%D7%97%D7%99%D7%9D_3_%D7%9E%D7%98_%D7%90_%D7%95%D7%A9%D7%95%D7%A8%D7%A4%D7%95_%D7%9C%D7%A4%D7%A0%D7%99_%D7%94%D7%91%D7%99%D7%A8%D7%94.ogg): 1:51; uploaded 30 June 2026.

These spot checks demonstrate a consistent file-page pattern, not blanket approval for the 374 entries. Every candidate must still have its own page-level author, source, license, file history and checksum captured. The uploader's name is not yet a verified acoustic speaker ID.

## Text crosswalk — a useful example, not yet an audio-verified transcript

The file page for Pesachim 3, 49a links to:
- [Wikisource: ביאור:הל״מ פסחים מט א](https://he.wikisource.org/wiki/%D7%91%D7%99%D7%90%D7%95%D7%A8:%D7%94%D7%9C%22%D7%9E_%D7%A4%D7%A1%D7%97%D7%99%D7%9D_%D7%9E%D7%98_%D7%90)
- [User subpage: משתמש:מאירושולי/ביאור:הל״מ פסחים מט א](https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%AA%D7%9E%D7%A9:%D7%9E%D7%90%D7%99%D7%A8%D7%95%D7%A9%D7%95%D7%9C%D7%99/%D7%91%D7%99%D7%90%D7%95%D7%A8:%D7%94%D7%9C%22%D7%9E_%D7%A4%D7%A1%D7%97%D7%99%D7%9D_%D7%9E%D7%98_%D7%90)

On the Wikisource page, the `תוספות` section includes a separate entry named for the file, `תוס_פסחים_3_מט_א_ושורפו לפני הבירה`, marked `תמלול`, followed by the corresponding original Tosafot text. This is a promising text-side crosswalk: file naming, folio reference, Tosafot incipit and source-page transcript label align. It has **not** yet been proven that every spoken word in the Ogg file matches that text; full playback and word-level reconciliation remain mandatory.

Important source-page caveats:
- The Wikisource page is marked `לא בדוק` / unreviewed.
- It contains multiple layers: Bavli text, Rashi, Tosafot, and additional Rishonim, plus modern Hebrew explanatory material.
- The Wikisource page text declares CC BY-SA 4.0. The CC0 notice on an audio file page applies to that audio file, not automatically to the page's text, modern explanations, or other embedded works.
- Use an independently pinned public-domain edition of the classical Tosafot text as the reference source where possible; otherwise obtain legal review of the page-text license and any modern annotations before using its transcription.
- Do not turn the entire folio into the reference transcript for an audio file whose title names one Tosafot paragraph.

## Suitability for the editor

Potential value:
- Dense Hebrew/Aramaic rabbinic vocabulary and characteristic Tosafot phrasing.
- Short, named segments with a daf/side and passage-incpit in the filename.
- Multiple samples in one consistent commentary-reading lane, useful for lexical/acoustic adaptation after alignment validation.
- Candidate training material for a distinct `gemara_reading` / `tosafot_reading` domain if each file's rights and transcript pass.

Limitations:
- This is not spontaneous shiur speech. It does not replace the primary Gemara-shiur benchmark.
- The same Commons author appears across the spot-checked pages; speaker identity and voice consistency have not been confirmed by listening. Do not claim speaker-disjoint data.
- Hundreds of short files from a single reader cannot alone demonstrate generalization across speakers or shiur styles.
- The file-list count is not a recording count until hashes, near-duplicates and takes are reconciled.

## Fail-closed status

No audio payload was downloaded or played. No local SHA-256, duration/codec validation, VAD, ASR inference, exact transcript alignment or acoustic speaker review has been performed. No transcript row is approved. No file is authorized for model training yet. No weights changed.

For all not-yet-reviewed files, keep:
- `rights_approved=false`
- `training_approval=not_approved`
- `audio_payload_downloaded=false`
- `local_sha256=null`
- `speaker_id=unknown`
- `transcript_approval=pending`
- `source_text_edition=pending`

## Next gates

1. Build a deterministic per-file inventory of the complete relevant uploads, capturing Commons file title, canonical page URL, author/source fields, selected license text, date, duration, size, SHA-1, source-wiki page and revision ID. Do not infer CC0 from the four spot checks.
2. Deduplicate by Commons SHA-1, then by local SHA-256 after rights clearance. Preserve near-duplicate takes as linked variants.
3. For a small pilot only, request/confirm permission for project ML use if any file's page is ambiguous; retain CC0 evidence and attribution record. Review the underlying text independently.
4. After rights clearance, download only a bounded sample, compute SHA-256, validate Ogg codec/duration, listen to the whole clip, and compare it against the exact Tosafot text in a pinned edition. Mark errors and incomplete readings pending rather than repairing them silently.
5. Keep this lane separate from `gemara_shiur`, Tanakh cantillation, and the held-out blind test. If used for training, split by source recording and keep all variants of the same passage/recording together.
6. Require separate readers and fresh recordings before claiming speaker-generalization or using this lane as a blind test.

## Evidence links

- [Commons uploads by מאירושולי](https://commons.wikimedia.org/wiki/Special:ListFiles/%D7%9E%D7%90%D7%99%D7%A8%D7%95%D7%A9%D7%95%D7%9C%D7%99)
- [Sample file — CC0 Berakhot 35a](https://commons.wikimedia.org/wiki/File:%D7%AA%D7%95%D7%A1_%D7%91%D7%A8%D7%9B%D7%95%D7%AA_%D7%9C%D7%94_%D7%90_%D7%9B%D7%99%D7%A6%D7%93_%D7%9E%D7%91%D7%A8%D7%9B%D7%99%D7%9F.ogg)
- [Sample file — CC0 Pesachim 5 62a](https://commons.wikimedia.org/wiki/File:%D7%AA%D7%95%D7%A1_%D7%A4%D7%A1%D7%97%D7%99%D7%9D_5_%D7%A1%D7%91_%D7%90_%D7%9E%D7%90%D7%99_%D7%A9%D7%A0%D7%90_%D7%98%D7%95%D7%9E%D7%90%D7%94_%D7%93%D7%A4%D7%A9%D7%99%D7%98%D7%90_%D7%9C%D7%99%D7%94_%D7%95%D7%9E%D7%90%D7%99_%D7%A9%D7%A0%D7%90_%D7%A2%D7%A8%D7%9C%D7%94_%D7%93%D7%9E%D7%A1%D7%A4%D7%A7%D7%90_%D7%9C%D7%99%D7%94.ogg)
- [Sample file — CC0 Pesachim 4 56b](https://commons.wikimedia.org/wiki/File:%D7%AA%D7%95%D7%A1_%D7%A4%D7%A1%D7%97%D7%99%D7%9D_4_%D7%A0%D7%95_%D7%91_%D7%9E%D7%95%D7%9B%D7%9F_%D7%9C%D7%A2%D7%95%D7%A8%D7%91%D7%99%D7%9D.ogg)
- [Sample file — CC0 Pesachim 3 49a](https://commons.wikimedia.org/wiki/File:%D7%AA%D7%95%D7%A1_%D7%A4%D7%A1%D7%97%D7%99%D7%9D_3_%D7%9E%D7%98_%D7%90_%D7%95%D7%A9%D7%95%D7%A8%D7%A4%D7%95_%D7%9C%D7%A4%D7%A0%D7%99_%D7%94%D7%91%D7%99%D7%A8%D7%94.ogg)
- [Wikisource text page — Pesachim 49a](https://he.wikisource.org/wiki/%D7%91%D7%99%D7%90%D7%95%D7%A8:%D7%94%D7%9C%22%D7%9E_%D7%A4%D7%A1%D7%97%D7%99%D7%9D_%D7%9E%D7%98_%D7%90)

## Decision

**Promising new Gemara-domain candidate; not yet approved data.** Prioritize deterministic per-file metadata capture and reference/license analysis next. Do not download or train until the relevant file rights and reference-text rights are cleared and the selected audio is fully checked.


## Expansion check — further tractates found on Commons

A separate Commons-indexed search found additional files by the same uploader/author under three more tractates: Shabbat, Berakhot and Eruvin. Search-index excerpts of the individual file pages consistently report Source = Own work, Author = `מאירושולי`, and CC0 1.0. These are additional spot checks, not a complete rights audit and not part of the 374 Pesachim count.

| Tractate / reference | Tosafot incipit | Duration | Commons metadata |
|---|---|---:|---|
| Shabbat 119a | בתליסר עיליתא דדינרי | 2:35 | Uploaded 3 Jan 2026; SHA-1 `b52cacf980467564192220440b5da5a4042268e7` |
| Shabbat 45b | דאית ביה ביצת אפרוח | 3:09 | Uploaded 16 Sep 2025 |
| Shabbat 11a | כגון רבי שמעון בן יוחי וחבריו | 5:54 | Uploaded 10 Aug 2025 |
| Shabbat 72b | באומר מותר | 6:56 | Uploaded 14 Oct 2025 |
| Berakhot 54b | ואימא בי עשרה ותרי רבנן | 2:21 | Uploaded 20 Jul 2025 |
| Eruvin 92a | אף גג דקא דרסי לה רבים | 4:19 | Uploaded 2 May 2026 |
| Eruvin 67b | ומאי טעמא דלמא אמרי רה״י גמורה היא | 5:13 | Uploaded 7 Apr 2026 |
| Eruvin 24b | טלטולי ברחבה גופיה שרי | 4:50 | Uploaded 27 Feb 2026 |
| Eruvin 7a | כגון שדרה וגולגולת | 9:19 | Uploaded 8 Feb 2026 |

The uploader's corpus therefore spans at least four tractates in the inspected examples (Pesachim, Shabbat, Berakhot, Eruvin). Do not extrapolate this to a full corpus count or assume full coverage of any tractate. Search results are evidence of individual candidate pages only.

### Additional individual file-page examples

- [Shabbat 119a](https://commons.wikimedia.org/wiki/File:תוס_שבת_16_קיט_א_בתליסר_עיליתא_דדינרי.ogg) — file page exposes CC0, author, date, exact duration, and SHA-1.
- [Shabbat 45b](https://commons.wikimedia.org/wiki/File:תוספות_שבת_3_מה_ב_דאית_ביה_ביצת_אפרוח.ogg) — file page exposes CC0, author and source.
- [Shabbat 11a](https://commons.wikimedia.org/wiki/File:תוס_שבת_יא_א_כגון_רבי_שמעון_בן_יוחי_וחבריו.ogg) — CC0, author and source.
- [Shabbat 72b](https://commons.wikimedia.org/wiki/File:תוס_שבת_7_עב_ב_באומר_מותר.ogg) — CC0, author and source.
- [Berakhot 54b](https://commons.wikimedia.org/wiki/File:תוס_ברכות_נד_ב_ואימא_בי_עשרה_ותרי_רבנן.ogg) — CC0, author and source.
- [Eruvin 92a](https://commons.wikimedia.org/wiki/File:תוס_עירובין_9_צב_א_אף_גג_דקא_דרסי_לה_רבים.ogg) — CC0, author and source.
- [Eruvin 67b](https://commons.wikimedia.org/wiki/File:תוס_עירובין_6_סז_ב_ומאי_טעמא_דלמא_אמרי_רה%22י_גמורה_היא.ogg) — CC0, author and source.
- [Eruvin 24b](https://commons.wikimedia.org/wiki/File:תוס_עירובין_2_כד_ב_טלטולי_ברחבה_גופיה_שרי.ogg) — CC0, author and source.
- [Eruvin 7a](https://commons.wikimedia.org/wiki/File:תוס_עירובין_1_ז_א_כגון_שדרה_וגולגולת.ogg) — CC0, author and source.

The prior Pesachim count remains **at least 374 matching upload-list entries from eight inspected list pages only**. It is deliberately not combined with these additional file pages. The next inventory should use a single metadata export over the uploader's full file list, then group by tractate, canonical daf, file-page title and SHA-1; do not add counts from web search results to the page-list count.


## Transcript crosswalk spot-checks on two additional tractate pages

### Shabbat 119a

The Commons page for [Shabbat 119a, בתליסר עיליתא דדינרי](https://commons.wikimedia.org/wiki/File:תוס_שבת_16_קיט_א_בתליסר_עיליתא_דדינרי.ogg) identifies the same author, Own work, CC0 1.0, a duration of 2:35, and Commons SHA-1 `b52cacf980467564192220440b5da5a4042268e7`. Its file usage links both to the public Wikisource page and to the author's user subpage.

On the [user subpage](https://he.wikisource.org/wiki/משתמש:מאירושולי/ביאור:הל%22מ_שבת_קיט_%D7%90), the Tosafot section contains two separate entries with filename-like identifiers followed by `תמלול`:
- `תוס_שבת_16_קיט_א_בתליסר עיליתא דדינרי` — matching the Commons audio title.
- `תוס_שבת_16_קיט_א_רב אמר להקדים ושמואל אמר לאחר` — a second segment.

The first entry is followed by the classical Tosafot text; the page also includes a lengthy modern Hebrew explanatory rendering. The page is marked `לא בדוק` and declares CC BY-SA 4.0. This is a promising per-segment text locator, not proof that the audio reads only the classical Tosafot text or that its spoken words match the page exactly.

### Eruvin 92a

The Commons page for [Eruvin 92a, אף גג דקא דרסי לה רבים](https://commons.wikimedia.org/wiki/File:תוס_עירובין_9_צב_א_אף_גג_דקא_דרסי_לה_רבים.ogg) identifies Own work / author מאירושולי / CC0 1.0, 4:19 duration, and SHA-1 `0d60597d6335e2258eeb8f820bf1cc71f34a1b62`. It links to [the author's Wikisource user subpage](https://he.wikisource.org/wiki/משתמש:מאירושולי/ביאור:הל%22מ_עירובין_צב_א).

The user subpage's Tosafot section contains **five separate filename-like entries marked `תמלול`**, including the exact incipit `תוס_עירובין_9_צב_א_אף גג דקא דרסי לה רבים`, which matches the Commons audio filename. Each entry is followed by a classical Tosafot passage and a corresponding modern Hebrew explanatory section. The user page declares CC BY-SA 4.0. Its public status is not evidence of human review or verified word-level audio alignment.

### What this adds — and what it does not

These pages show a repeatable page-level pattern: individual audio filenames, separate `תמלול` labels, classical Tosafot paragraphs, and modern Hebrew explanation sections. This can support an automated candidate crosswalk between Commons filenames and Wikisource user-page entries, and may make a supervised pilot much more practical.

It does **not** establish:
- that every audio file has a transcript page;
- that the recording contains only the classical paragraph rather than a modern explanation as well;
- that the `תמלול` label is complete or accurate;
- that audio and transcription are word-for-word identical;
- that CC0 audio licensing applies to the CC BY-SA 4.0 page text.

The next alignment step, after legal review, should listen to a small sample of full recordings and align the spoken sequence against the separately identified classical text and explanatory text. Keep two candidate text tracks rather than silently merging them: `classical_tosafot_text` and `modern_explanation_or_translation`.


## Full metadata-only Commons inventory — corrected run

**Successful inventory run:** [GitHub Actions run 52922720369](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52922720369)  
**Metadata artifact:** `meirushuli-commons-metadata-52922720369`, artifact ID `18313180025`, SHA-256 `5036a1b185f176d5ee4396a5e2efd381a84a6de99db543444ad011e4a8e2d76b`, size 1,206,542 bytes. Retention through 30 January 2027.

The corrected full inventory reports:

| Measure | Result |
|---|---:|
| Files whose latest version uploader is מאירושולי | 5,706 |
| Audio media files | 5,300 |
| Tosafot filename/audio candidates | 3,457 |
| Candidate file pages with metadata returned | 3,457 / 3,457 |
| Candidate pages with CC0 metadata | 3,457 / 3,457 |
| Candidate pages author = מאירושולי | 3,457 / 3,457 |
| Candidate pages credit = Own work | 3,457 / 3,457 |
| Candidate pages AttributionRequired = false | 3,457 / 3,457 |
| Candidate pages with missing metadata | 0 |
| Unique Commons SHA-1 values across all 5,706 assets | 5,706 |
| Duplicate SHA-1 groups | 0 |
| Total listed size of Tosafot candidates | 7,538,529,010 bytes (~7.54 GB) |

Candidate file MIME types: 3,454 `application/ogg`, 3 `audio/wav`. Commons `LicenseShortName` is `CC0` for every candidate; `LicenseUrl` points to CC0 1.0; `UsageTerms` is “Creative Commons Zero, Public Domain Dedication”. Every candidate page returned an author field `מאירושולי` and credit field `Own work`.

### Candidate counts by explicit filename tractate hint

| Tractate hint | Candidate files |
|---|---:|
| שבת | 1,610 |
| עירובין | 898 |
| פסחים | 618 |
| ברכות | 322 |
| Unparsed/typo/ambiguous | 9 |
| **Total** | **3,457** |

Nine filenames have apparent typographical or abbreviated tractate markers; do not assign them automatically:
- `פבחים` (likely typo for פסחים);
- `עירובחן` (2 files), `עירובי`, `עירוביו`;
- `בת` (likely partial שבת);
- one file has no tractate token;
- `בראכות`, `נרכות` (likely misspellings around ברכות).
They remain in an unparsed/needs-review group rather than being silently corrected.

### Interpretation and limitations

This is a full page-metadata pass for the 3,457 filename candidates, not a legal guarantee. Commons' structured fields consistently assert the same author, Own work and CC0 1.0 terms for every file. The project still records zero formally approved training assets until a bounded rights and audio/reference review is completed. In particular, the CC0 audio metadata does not license the distinct Wikisource transcript pages, which declare CC BY-SA 4.0.

The `allimages aiuser` query returns files whose **latest version** was uploaded by this account. It is not a complete historical upload/contribution log and can omit files whose later version was uploaded by another user. Therefore, 5,706 is the complete result for that query scope, not a claim about every historical file ever uploaded by the account.

The first artifact from run 52921778651 is superseded and must not be used for license counts: underscore/space title normalization caused the imageinfo data not to join with file-list entries. The corrected crawler normalizes MediaWiki titles, adds regression coverage for that case, and produced 0 missing candidate metadata records in run 52922720369.

No audio payload was downloaded or listened to. No local SHA-256 was computed. No transcript/reference was approved. No training or benchmark import was done.


## Complete uploader metadata plus global-usage crosswalk — 31 December 2026

Latest successful metadata-only run: [GitHub Actions 52961133668](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52961133668), artifact ID `18328137625`, artifact SHA-256 `bdded40d25e2d7181e9d0ede32bafcb3fa68e0ade546b629e6626ebb96df9993`. This run supersedes the earlier corrected-inventory counts above.

Parsed `inventory_report.json` from the artifact; no audio payload was downloaded or opened:

| Measure | Result |
|---|---:|
| Files returned by latest-uploader filter | 5,706 |
| Audio files | 5,300 |
| Tosafot filename/audio candidates | 3,457 |
| Candidate file pages with imageinfo metadata | 3,457 / 3,457 |
| Candidate pages with CC0 metadata label | 3,457 / 3,457 |
| Candidate files with any Commons global usage | 3,350 |
| Candidate files used on Hebrew Wikisource | 3,350 |
| Distinct Hebrew Wikisource candidate pages | 1,471 |
| Hebrew Wikisource global-usage rows | 6,665 |
| Duplicate Commons SHA-1 groups among all 5,706 listed files | 0 |
| Candidate pages without imageinfo metadata | 0 |
| Rights approvals / training approvals | 0 / 0 |
| Audio payloads downloaded / local SHA-256 values | 0 / 0 |

All 3,457 filename candidates carry a Commons page metadata label of CC0; the inventory also recorded author `מאירושולי`, credit `Own work` and no stated attribution requirement. The uploader query is explicitly limited to files whose **latest version** was uploaded by that account; it is not a complete historical contribution list. The Commons SHA-1 uniqueness result is metadata-level duplicate detection, not a local decoded-audio hash or a human review of recording identity.

The global-usage map is useful: 3,350 candidate files point to Hebrew Wikisource pages, with 6,665 use rows across 1,471 distinct page URLs. It is a candidate crosswalk only. It does **not** prove that a page's transcription is the spoken text, that the passage begins/ends at the displayed boundaries, or that modern explanations and translations are absent. The page text has a separate rights status; all candidate text pages remain `pending_separate_text_rights_review`. The audio status remains `cc0_metadata_observed_pending_project_review`, not project training approval.

**Decision remains fail-closed:** do not download/import/train on these items yet. Review the mapped text pages and chosen classical edition separately; then, only after rights clearance, listen to candidate audio, verify exact alignment, and compute local audio SHA-256 values. This is a `tosafot_reading` collection, not spontaneous `gemara_shiur` audio and not Tanakh reading.


## Filename tractate-hint breakdown — latest complete metadata report

The latest artifact's filename parser returned the following hints among the 3,457 Tosafot audio candidates. These are **filename-derived hints**, not independently verified tractate/text classifications:

| Filename hint | Candidate count |
|---|---:|
| Shabbat | 1,784 |
| Eruvin | 977 |
| Pesachim | 701 |
| Berakhot | 402 |
| Gittin | 63 |
| Yevamot | 101 |
| Ketubot | 86 |
| Megillah | 39 |
| Makkot | 12 |
| Nedarim | 52 |
| Nazir | 57 |
| Sotah | 57 |
| Sukkah | 32 |
| Sanhedrin | 69 |
| Shevuot | 53 |
| Beitzah | 28 |
| Chagigah | 26 |
| Horayot | 23 |
| Ta'anit | 31 |
| Kiddushin | 53 |
| Unparsed / ambiguous | 1,060 |

The candidate set crosses several tractates, not only Pesachim. The earlier manual count of 374 was limited to eight inspected Pesachim uploader-list pages and is superseded as a broad inventory count; it remains a historical minimum from that bounded scan only. The parser's tractate hints must be verified against individual file pages and audio before use.
