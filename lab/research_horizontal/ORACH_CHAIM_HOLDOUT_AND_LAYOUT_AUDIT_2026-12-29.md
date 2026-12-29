# Orach Chaim OCR hold-out and layout audit — 2026-12-29

## Decision

**The Lemberg 1893 Orach Chaim, volume I scan is a promising candidate for the next OCR benchmark, but it is not yet an approved or frozen hold-out.** The scan and a matching public-domain Sefaria text edition are identified. Physical-page-to-text alignment, model-train overlap, and page-level image acquisition still need to be closed.

Do not use the unreviewed Wikisource page text as Hebrew ground truth. Do not treat the Sefaria work-level version match as proof that its segmentation or pagination exactly matches every scanned page.

## Scan provenance

- Work: Shulchan Arukh, Orach Chaim, volume I; classic commentaries printed around the main text.
- Scan: Wikimedia Commons file `שולחן ערוך אורח חיים חלק ראשון.pdf`.
- Commons records a 325-page, 1,620 × 2,435 pixel PDF, approximately 110.45 MB.
- Commons describes the item as a Jerusalem 1958–1961 mechanical reprint of the Lemberg 1893 edition, scanned by Sefaria from NLI record `NNL_ALEPH001157672`.
- Commons licensing: Public Domain Mark 1.0; the Commons page reports SHA-1 `8a44ff43bfcc1b2b3e3bcc1f07e099bf91fd58fd`. This is the Commons-reported SHA-1, not a locally recomputed SHA-256.
- File page: https://commons.wikimedia.org/wiki/File:שולחן_ערוך_אורח_חיים_חלק_ראשון.pdf
- Wikisource index: https://en.wikisource.org/wiki/Index:שולחן_ערוך_אורח_חיים_חלק_ראשון.pdf

A page image preview was inspected (PDF page 50). It shows a dense multi-column page containing the main text and multiple commentaries. This confirms that a page-level score alone would mix recognition accuracy with layout, font/script and reading-order problems. The oldprint-v1 card explicitly excludes Rashi script; comparisons must separate square-script regions from non-square commentary regions.

## Candidate text ground truth

Sefaria's About record for Shulchan Arukh, Orach Chayim states that its current Hebrew text version is:
`Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893`,
with source NLI, digitization Sefaria, and license Public Domain.

- Example About page: https://www.sefaria.org/Shulchan_Arukh,_Orach_Chayim.51.1?lang=he&with=About
- Sefaria Texts API v3 documentation: https://developers.sefaria.org/reference/get-v3-texts
- The API permits selecting an exact version using `version=Hebrew|<exact versionTitle>`, and returns the selected text and version metadata.

This is a promising text source for a reference transcript. It is **not yet aligned to physical pages**, and the API response for the chosen version was not retrieved in this runtime. Keep the page-to-text alignment status `pending` until a sample is checked directly against the scan image.

## Wikisource transcription status

The corresponding Wikisource index reports the whole volume as “To be proofread” and “Index not transcluded or unreviewed”. The inspected page 50 has the status “This page needs to be proofread”; the text exposed on that page is English, not the Hebrew source text. It is therefore unsuitable as a Hebrew OCR ground truth at its current status.

- Index: https://en.wikisource.org/wiki/Index:שולחן_ערוך_אורח_חיים_חלק_ראשון.pdf
- Inspected page 50: https://en.wikisource.org/wiki/Page:שולחן_ערוך_אורח_חיים_חלק_ראשון.pdf/50

The page 50 image is still useful for visual layout inspection, but the page text is not accepted as transcription.

## Candidate-model contamination and score interpretation

### HeOCR oldprint-v1 (R7 arm)

The public training record lists 76,946 lines in total:
- 22,910 lines from four older books using Project Ben-Yehuda labels;
- 14,036 lines from three rabbinic editions (Machzor Vitry 1889–97, Midrash Lekach Tov 1884, and Bet Nekhot ha-Halakhot 1881);
- 40,000 lines rendered from Reshumot publications.

The named oldprint-v1 books do not include Shulchan Arukh / Orach Chaim. The card also credits R7's earlier 30-source training data. This is a useful negative title-level check, **not proof of zero text overlap** with the target. Run a normalized 6-gram overlap check against the complete target reference before claiming a clean hold-out.

The model is intended for unpointed square-script 19th/early-20th-century Hebrew and rabbinic print. It explicitly excludes Rashi script, handwriting, niqqud and cantillation. It has no held-out score on its own old/rabbinic domain yet.

Model card: https://huggingface.co/HeOCR/heocr-tess-oldprint-r7

### P-hist v1.1

The v1.1 card reports 14.33% page-level CER on 18 leaves from 18 layout families, 30 regions and 973 reference lines (45,131 reference characters), versus 33.02% for Tesseract `heb` best. However, its references were produced by two AI transcription passes with adjudication and had not yet been human-proofread. The set is small. This is an external reported result, not a measurement on the Orach Chaim scan.

The current v1.2 file is the latest revision but its held-out evaluation is pending; v1.1's score must not be assigned to v1.2. v1.2's card says training lines from the scanned pages in the Rivok benchmark were removed, but does not establish a clean overlap result for this Orach Chaim target.

- v1.1: https://huggingface.co/HeOCR/heocr-tess-oldprint/tree/v1.1
- current v1.2: https://huggingface.co/HeOCR/heocr-tess-oldprint

### Integrated HeOCR pipeline

PyPI's heocr 0.4.8.4 documentation exposes:
- the `old-print` route, linked to P-hist v1.1;
- `--ocr-layout v1` for scans with columns and mixed-direction lines;
- a shared line reader, and a separate model download for the old-print route.

This makes it a useful **pipeline/layout candidate**, not a substitute for a same-page controlled model comparison. Package documentation: https://pypi.org/project/heocr/0.4.8.4/

## Other possible corpus: pending

Hugging Face dataset `sivan22/orach-chaim` lists 42,608 records containing Shulchan Arukh and several commentaries, with fields `bookname`, `siman`, `sek`, `text`, `seif`, and `topic`. Its README does not declare a license, edition provenance, or page-level scan mapping. It is therefore **not approved for training or as ground truth**. It may be revisited only after those gaps are resolved.

Dataset: https://huggingface.co/datasets/sivan22/orach-chaim

## Proposed benchmark protocol

1. Obtain the actual Commons scan pages locally; record page IDs, file size, SHA-256 and source URL. The current runtime could inspect the Commons page and a web preview, but could not download the PDF or preview image into the local OCR environment.
2. Resolve the exact Sefaria version title and fetch its Hebrew text from API v3. Manually align a small number of printed pages to the digital text; record unmatched lines, commentary boundaries, and spelling/orthographic variants.
3. Freeze 10–20 physical pages after stratifying square-script body text, Rashi/commentary text, and page-layout complexity. Keep the Rashi stratum out of the square-only model score.
4. Run identical crops and settings against Tesseract `heb`, oldprint-v1, P-hist v1.1, P-hist v1.2, and (separately) the integrated HeOCR layout/line-reader pipeline when their weights are locally available.
5. Report separately: square-script CER, word error rate, omitted/merged lines, reading-order errors, and page/layout coverage. Do not collapse these into one number.
6. Before scoring, perform source-text overlap checks against each model's documented training bank; unresolved overlap remains `pending`.
7. Keep this benchmark as evaluation-only. No training permission is implied by the scan or text being public domain.

## Current blockers and boundaries

- Model weight binaries are not present in the local runtime. Hugging Face download via ordinary container networking was unavailable; no inference was performed for HeOCR weights.
- The scan PDF itself and the page preview could not be downloaded into the local OCR runtime during this turn.
- The exact Sefaria v3 API response and page-level mapping are still pending.
- No paid Hugging Face sandbox, GPU job, or cloud inference was started.
- No application code, training workflow, train/test data, model weights, central progress report or `torah-lab-stage-c` was changed.

## Next action

The next useful action is to obtain a small, reproducible local page set from the Commons PDF (or a direct NLI/Sefaria page image endpoint), then retrieve the exact Sefaria v3 version text and freeze only page/text pairs that can be visually aligned and overlap-checked.


## Exact Sefaria export index match — verified 2026-12-29

A new, stronger locator was verified through the official `Sefaria/Sefaria-Export` public repository.

- Repository README states the repository is a lightweight index for Sefaria's public Google Cloud Storage export; the text corpus itself is in that public bucket. The README documents the hierarchy `json/{categories}/{title}/{language}/{versionTitle}.json` and says `books.json` contains exact download URLs.
- `books.json` on the repository's `master` branch was fetched and parsed (21,838,585 bytes; 19,875 index entries).
- The exact base title/language pair exists:
  - `title`: `Shulchan Arukh, Orach Chayim`
  - `language`: `Hebrew`
  - **machine `versionTitle` (exact string):** `Maginei Eretz Shulchan Aruch Orach Chaim, Lemberg, 1893`
  - category: `Halakhah / Shulchan Arukh`
- This machine versionTitle has **no colon** after “Maginei Eretz”; the Sefaria site's About display includes a colon. API calls and export paths must use the exact machine string, not the display punctuation.

### Exact data URL

Base text JSON:
https://storage.googleapis.com/sefaria-export/json/Halakhah/Shulchan%20Arukh/Shulchan%20Arukh%2C%20Orach%20Chayim/Hebrew/Maginei%20Eretz%20Shulchan%20Aruch%20Orach%20Chaim%2C%20Lemberg%2C%201893.json

Base text TXT:
https://storage.googleapis.com/sefaria-export/txt/Halakhah/Shulchan%20Arukh/Shulchan%20Arukh%2C%20Orach%20Chayim/Hebrew/Maginei%20Eretz%20Shulchan%20Aruch%20Orach%20Chaim%2C%20Lemberg%2C%201893.txt

### Companion text files under the same versionTitle

The index contains **14 Hebrew Shulchan Arukh category entries** sharing this exact machine `versionTitle`: the base text plus 13 commentary entries:

1. Shulchan Arukh, Orach Chayim
2. Ateret Zekenim
3. Be'er HaGolah
4. Beur HaGra
5. Chatam Sofer
6. Chok Yaakov
7. Chokhmat Shlomo
8. Dagul MeRevava
9. Eshel Avraham
10. Levushei Serad
11. Rabbi Akiva Eiger
12. Sha'arei Teshuvah
13. Turei Zahav
14. Yad Ephraim

This is a material improvement over a single generic text source: page layout work can map the main text and individual commentary blocks to the corresponding independent Sefaria records, rather than scoring every column against one combined transcription.

### Page-level anchor

The Wikimedia/Wikisource scan page `Page:...pdf/51` exposes the page heading as Orach Chaim 25 and the scanned image itself visibly carries printed page number 23. The image includes the main text and several distinct commentary blocks. This is a **verified section-level anchor** (PDF/Wikisource page 51 → Orach Chaim 25 / printed page 23), but not yet a line-by-line page alignment.

- Page image: https://upload.wikimedia.org/wikipedia/commons/thumb/2/2a/שולחן_ערוך_אורח_חיים_חלק_ראשון.pdf/page51-1280px-שולחן_ערוך_אורח_חיים_חלק_ראשון.pdf.jpg
- Wikisource page record: https://en.wikisource.org/wiki/Page:שולחן_ערוך_אורח_חיים_חלק_ראשון.pdf/51

### Retrieval limitation

The index and exact URLs were successfully retrieved through GitHub, but direct access to the Google Cloud Storage object failed from this runtime because external DNS resolution is unavailable (`Temporary failure in name resolution`). The API and index identify the official source and exact version; **the text JSON bytes were not obtained here**, no hash for the content file was computed, and no line-level alignment is claimed.

The Wikisource transcription remains unsuitable as Hebrew ground truth: it is an English translation and is still marked “This page needs to be proofread.” Use its page heading only as a location anchor. Do not substitute it for the Sefaria Hebrew text.

### Revised status

- Scan edition and Commons rights metadata: identified.
- Sefaria site display version and Public Domain status: verified.
- Exact machine versionTitle and export URLs: verified from Sefaria's official export index.
- Main text + 13 matching commentary records: indexed and counted.
- PDF page 51 → Siman 25: verified at section level.
- Download of actual Sefaria text JSON/TXT: **pending network access**.
- Page-to-segment and commentary-region mapping: **pending**.
- Complete text overlap test against candidate model training banks: **pending**.
- Hold-out freeze and CER/WER: **not performed**.

## References for the export path

- Sefaria export repository and README: https://github.com/Sefaria/Sefaria-Export
- Exact index: https://github.com/Sefaria/Sefaria-Export/blob/master/books.json
- Sefaria API v3 documentation: https://developers.sefaria.org/reference/get-v3-texts

 
## Local reference retrieval utility

The exact index match is now converted into a reproducible local retrieval manifest and script:

- `lab/research_horizontal/ORACH_CHAIM_SOURCE_INDEX_2026-12-29.json` pins Sefaria-Export commit `b271cadec2cb978599a7742a7626eefc37a41cfa`, books.json Git blob `d838e3a90536a79afbef70d73a686fbf2c54b1ce`, exact machine `versionTitle`, and the 14 Hebrew records (base text plus 13 commentary entries).
- `lab/research_horizontal/tools/fetch_orach_chaim_reference.py` uses Python standard library only. It downloads the pinned index, verifies its Git blob SHA-1, asserts the exact record count and version string, offers a dry-run by default, and only downloads when `--download` is explicitly supplied. It JSON-validates each record, hashes every file, writes a download manifest, and refuses to overwrite a non-empty output directory.
- Downloaded texts are intended to remain outside Git. The utility does not approve training, rights, or physical-page mapping. It does not run OCR.
- The runtime's direct GCS and Sefaria API attempts remain inaccessible, so the script has not been able to download the files in this session.
 
Windows example:
```powershell
py -3 lab\research_horizontal\tools\fetch_orach_chaim_reference.py
py -3 lab\research_horizontal\tools\fetch_orach_chaim_reference.py --download --out D:\TorahLab\orach_chaim_1893_reference
```

## Latest source metadata cross-check — 2026-12-29

A more detailed NLI cross-check found three legacy identifiers in the provenance chain. Sefaria's version source points to `NNL_ALEPH002084080`, which the current NLI site redirects to a Public Domain record titled `זה שולחן הטהור`. The separate NLI record linked as `מגיני ארץ` currently displays copyright restrictions. Commons describes the physical scan as a Sefaria scan from `NNL_ALEPH001157672` and marks that scan Public Domain / PDM 1.0. The current relationship between these catalogue records is not established; do not transfer rights between them or treat scan/text identity as proven.

The pinned Sefaria export index and its JSON payload use slightly different versionTitle strings (index without colon; payload with colon). The downloader now checks the exact payload title, versionTitle, language and license before accepting each file, and records the NLI `versionSource` string in its local-only download manifest.

See [ORACH_CHAIM_SOURCE_METADATA_CROSSCHECK_2026-12-29.md](ORACH_CHAIM_SOURCE_METADATA_CROSSCHECK_2026-12-29.md) for the identifier details and independent source-hash lead. Current status remains **pending** for scan/text record identity, full metadata retrieval, page alignment, model overlap and OCR hold-out freeze.


## Superseding NLI provenance correction — 2026-12-29

This section supersedes the earlier provisional note about NLI identifiers and possible restrictive terms.

- Sefaria's digital text-source legacy identifier `NNL_ALEPH002084080` resolves to the current NLI page `NNL_ALEPH990020840800205171`, titled **זה שולחן הטהור**. Its tags include Shulchan Arukh, Orach Chayim, and its usage terms are **Public Domain – Free Use**, including commercial use (subject to the page's notice about other legal restrictions).
- Commons identifies the scan's source as a different legacy NLI identifier, `NNL_ALEPH001157672`, and the Commons PDF itself is labelled Public Domain / PDM 1.0.
- The previous reference to a similarly named, rights-restricted NLI item must not be treated as the Sefaria text-source record. It is a distinct catalogue item.
- The two exact source identifiers are not yet shown to be the same physical copy. Therefore scan/text copy identity remains `pending`, even though the rights status recorded for both relevant source objects is permissive.

The exact base JSON also has an independent, code-documented SHA-256 pin from `matanpaul/lean-shulchan-aruch`, commit `7850b1b2c4e2b8a931f136272da532404e4410bc`: `43674e34511a5634e5fdbdf6d4ed13d53c1873e4ad3cab7ebc7f1feb89fc62d7`. The downloader now rejects a downloaded base JSON that does not match it. This external pin still needs to be recomputed against downloaded bytes.


## Source downloader test result — 2026-12-29

The corrected downloader and test file were verified byte-for-byte against the files committed in the horizontal research branch. Their local Git blob SHA-1 values match the remote blobs. The command:

`python -m unittest discover -s /tmp/ocr-verify/lab/research_horizontal/tests -v`

completed with **10 tests passed**. The downloader's `--help` output also ran successfully.

This verifies the script's offline logic and file integrity only. It does not mean the source JSON files have been downloaded or that the external SHA-256 pin has been recomputed on local source bytes. Network retrieval, page mapping, overlap testing, and OCR hold-out freezing remain pending.


## Targeted API route for first page alignment

For a focused first alignment, Sefaria's Texts v3 API documentation supports an exact-version request to `Shulchan_Arukh,_Orach_Chayim.25` with `version=hebrew|Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893` and `fill_in_missing_segments=0`. This avoids silently filling missing text from another edition. The API route is documented but the response was not obtained in this runtime; the first sample remains pending. It is a page-alignment helper only, not the full 14-record corpus or an authorization for training.


## Scan-page visual review — 2026-12-29

The Commons file page and two rendered page previews were opened directly.

- **Cover preview (PDF page 1):** visually reads `מגיני ארץ`, `שולחן ערוך אורח חיים`, `חלק ראשון`, and `ירושלים`. This is consistent with a Lemberg/Maginei Eretz Orach Chaim volume, but it does not by itself identify which NLI physical-copy record supplied the scan.
- **Page preview (PDF page 51):** the thumbnail is a dense, multi-column page with the main text and surrounding commentary regions. It confirms that one page-level CER score would conflate distinct text blocks and layout/reading-order issues.
- Commons file details: 325 pages, 1,620 × 2,435 pixels, 110.45 MB, scanned by Sefaria from legacy NLI ID `NNL_ALEPH001157672`, described as a Jerusalem 1958–1961 mechanical reprint of Lemberg 1893; Commons labels the scan Public Domain / PDM 1.0.
- Wikisource page 51 labels the page `Orach Chaim 25 — Laws of tefillin`, shows printed page number `23`, and displays English text for sections 12–13. The page is explicitly marked **needs proofreading**. Its text is not Hebrew ground truth and cannot be used for CER/WER reference.
- The thumbnails were viewable in the browser but were **not downloaded into the local OCR environment**. No local crops, pixel coordinates, page hash or OCR result were created.

### Revised use

The page is now a stronger **visual navigation/layout-stratification anchor** for siman 25. The base text and commentary blocks must still be aligned separately to the exact Sefaria Hebrew payload (or another proven edition-equivalent witness). Keep the exact scan-to-text copy relationship, all 14 payload downloads, model overlap, and hold-out freeze pending.


## Sefaria Hebrew siman-25 sample now accessible — 2026-12-29

A search-indexed Sefaria result for [Shulchan Arukh, Orach Chayim 25:12](https://www.sefaria.org/Shulchan_Arukh,_Orach_Chayim.25.12?lang=he) exposed the Hebrew text of all 13 seifim in siman 25, including seifim 12 and 13. This is an important improvement over the previously available English Wikisource page.

Sefaria's [About view for the same Orach Chayim work](https://www.sefaria.org/Shulchan_Arukh,_Orach_Chayim.417.1?lang=bi&with=About) reports the current version as **Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893**, Source: NLI, Digitization: Sefaria, License: Public Domain. The search result was the default text view, not an API request with an explicit version parameter; therefore preserve this as a strong section-text candidate, not as a raw export verification.

### Proposed page 51 sample pairing

- Physical scan anchor: PDF page 51 / printed page 23 / Siman 25.
- Wikisource page 51 currently renders English text for seifim 12–13, but the page is marked **needs proofreading**.
- Candidate base-text segments for the first alignment pass: `25:12` and `25:13`.
- Printed commentary blocks on the same page must be identified and matched separately to their own Sefaria commentary records; do not compare every printed column to the base text.
- The Sefaria browser result is not the 14-file JSON export and has no local SHA-256. It does not remove the requirement to retrieve and verify the underlying raw payload before calling the hold-out frozen.

The Hebrew segment text is now available for manual alignment work. The page/text pair remains **pending** until the printed Hebrew lines are checked against the page image. No CER/WER or model comparison has yet been run on this page.


## External source-derived Hebrew witness for Siman 25 — 2026-12-29

A targeted read of the external repository [matanpaul/lean-shulchan-aruch](https://github.com/matanpaul/lean-shulchan-aruch/tree/7850b1b2c4e2b8a931f136272da532404e4410bc) produced a stronger Hebrew text reference for the page-51 candidate:

- Its [SOURCES.md](https://github.com/matanpaul/lean-shulchan-aruch/blob/7850b1b2c4e2b8a931f136272da532404e4410bc/SOURCES.md) identifies the Orach Chayim source as the Sefaria Hebrew export of **Maginei Eretz, Lemberg 1893**, and says the source file is a gzip-compressed JSON export whose Sefaria license field is Public Domain.
- Its [tools/corpus.py](https://github.com/matanpaul/lean-shulchan-aruch/blob/7850b1b2e4b8a931f136272da532404e4410bc/tools/corpus.py) pins SHA-256 `43674e34511a5634e5fdbdf6d4ed13d53c1873e4ad3cab7ebc7f1feb89fc62d7` for the **uncompressed** Orach Chayim JSON and checks exact title, versionTitle, language `he`, and license `Public Domain`. The code was inspected, but this raw SHA was not recomputed from source bytes in this runtime.
- Its [generator](https://github.com/matanpaul/lean-shulchan-aruch/blob/7850b1b2c4e2b8a931f136272da532404e4410bc/tools/generate.py) says the generated Lean text comes from Sefaria's Lemberg editions. Its generated file [From001.lean, lines 358–378](https://github.com/matanpaul/lean-shulchan-aruch/blob/7850b1b2c4e2b8a931f136272da532404e4410bc/ShulchanAruch/Books/OrachChayim/From001.lean#L358-L378) contains `oc025` and a kernel-checked theorem `oc025_checked` confirming **13 seifim**.
- Exact UTF-8 fingerprints were computed from the decoded generated text strings: **25:12** (560 characters) SHA-256 `80c069b0967f310448613920ee57b654393da1a60223978e32ef200ff6957f9f`; **25:13** (547 characters) SHA-256 `2dfae94c11bb041fa1501e0c7e45cc682f5d8064f10f4204f4e639a54cb408f3`. These are reference-text fingerprints, not OCR scores.

This strengthens the text side of the sample and gives exact Hebrew segment boundaries. It is **not an independent printed edition or independent transcription**: it is generated from the same Sefaria Lemberg export. The Wikisource page-51 transcription still identifies the page as Siman 25 and displays sections 12–13, but is explicitly marked **needs proofreading**; it remains a location anchor only. See the [page transcription](https://en.wikisource.org/wiki/Page:שולחן_ערוך_אורח_חיים_חלק_ראשון.pdf/51).

The Commons page-51 thumbnail was successfully opened in the browser at 1,280 px width. The visible scan confirms a dense right-to-left page with the Siman 25 heading and multiple separate printed text regions. It could not be downloaded to the local runtime. Therefore there are still no local crops, pixel coordinates, line-level visual matches, OCR inference, CER/WER results, or approved hold-out. The exact scan/text physical-copy identity remains pending.

### Next measurable gate

Obtain the page image and pinned source payload as local files; then segment the main text and each commentary region independently, align only the Hebrew base-text region to seifim 25:12–25:13, and calculate CER after a documented normalization profile. Do not score the full page as a single block and do not promote this pair to training or blind hold-out until source identity and model-overlap checks are complete.


## Successful browser opening of the actual page-51 scan image — 2026-12-29

The Commons file page was reopened and its linked [Wikisource page 51](https://en.wikisource.org/wiki/Page:שולחן_ערוך_אורח_חיים_חלק_ראשון.pdf/51) was opened. Clicking the page's **Image** link successfully displayed the actual page-51 scan thumbnail (nominal 1,280 px wide), not merely the cover or a generic PDF preview.

Visual confirmation:
- The printed page is right-to-left and has the Siman 25 heading.
- The page is composed of multiple physically distinct text blocks/columns, with the main Shulchan Aruch text and surrounding printed commentary regions. Reading order and text families must be segmented before scoring.
- The Wikisource page transcription is explicitly marked **needs proofreading** and its English translation of sections 12–13 remains a page-location anchor only.

A local image download was attempted through the direct Commons thumbnail, the upload.wikimedia original-PDF URL, the upload.wikimedia thumbnail host, and Commons Special:Redirect/file. These routes failed in this runtime. Thus the image was visually reviewed in-browser, but no local image file, crops, page hash, pixel coordinates, or automated OCR exists. This supersedes only the earlier statement that the page-51 thumbnail had not yet been opened; it does **not** supersede the pending statuses for line alignment, hold-out approval, or training permission.

### Current boundary

**Achieved:** actual page image opened; page/Siman anchor confirmed; external generated Hebrew sections 25:12–25:13 available with content fingerprints.

**Still pending:** local image acquisition; local source JSON download and recomputation of its raw-byte SHA-256; physical-copy identity between the Commons scan and Sefaria digital text; column segmentation and line-level alignment; any OCR/CER/WER result; model-overlap check; hold-out freeze.

No SFT/LoRA, paid compute, app/production, training workflow, or stage-c files were changed.


## Official scan-file integrity metadata and access-route check — 2026-12-29

The Hebrew Wikisource file page for [שולחן ערוך אורח חיים חלק ראשון.pdf](https://he.wikisource.org/wiki/קובץ:שולחן_ערוך_אורח_חיים_חלק_ראשון.pdf) exposes the complete mirrored Commons file metadata:

- PDF size: **115,817,770 bytes** (displayed as 110.45 MB).
- Original page dimensions: **1,620 × 2,435 px**.
- Page count: **325**.
- File SHA-1: **`8a44ff43bfcc1b2b3e3bcc1f07e099bf91fd58fd`**.
- Description: Jerusalem 1958–1961 mechanical reprint of Lemberg 1893.
- The associated [Wikisource index](https://en.wikisource.org/wiki/Index:שולחן_ערוך_אורח_חיים_חלק_ראשון.pdf) describes the work as Shulchan Aruch, Orach Chaim Volume 1, Lemberg, 1893; its transcription status is **To be proofread**, and the index is not transcluded/reviewed.

The page-51 scan image was successfully opened from Wikisource's **Image** link at nominal 1,280 px thumbnail width. It visibly carries the Siman כ״ה heading and printed page numeral כ״ג. Its multi-region layout remains a reason to segment the base text and each commentary block independently.

### Access attempts and current result

- The original 110.45 MB PDF link at Wikimedia was not accessible via the browser tool.
- The full page-51 thumbnail was displayed in-browser but could not be downloaded using either the `thumb.wikimedia.org` or `upload.wikimedia.org` host from the local runtime.
- The documented NLI IIIF Presentation API route was attempted for the legacy scan identifier but its host was unavailable through this runtime.
- Runtime DNS lookup for Wikimedia and general sites is failing, so this is an environment access limitation rather than evidence that the public file is absent.

The official SHA-1 is now recorded so that a future local PDF can be verified byte-for-byte before extracting page 51. **No local PDF/image, page crop, OCR output, CER/WER, or hold-out approval was produced.** The SHA-1 does not resolve the separate physical-copy identity question between the Commons scan record and Sefaria's digital-text source record.


## Direct scan image opened via Wikisource Page → Image — 2026-12-29

This turn successfully followed the **Image** action from the actual Wikisource [page 51](https://en.wikisource.org/wiki/Page:שולחן_ערוך_אורח_חיים_חלק_ראשון.pdf/51). The action returned the full page-51 scan thumbnail (1280px variant), rather than only a file-description page. The displayed image visibly confirms:

- Hebrew page heading **סימן כ״ה / הלכות תפילין** and printed page numeral **כ״ג**.
- A main Shulchan Aruch text area and multiple surrounding commentary regions, divided into separate columns/blocks. Do not score the whole page as one OCR text stream.
- The associated page transcription explicitly labels itself **needs proofreading** and lines 98–103 provide an English locator for sections 12–13 only.

The official NLI documentation specifies the manifest pattern `https://iiif.nli.org.il/IIIFv21/DOCID/{DOCID}/manifest` and says that the image identifier used for a page image is supplied by the manifest. The target manifest for `NNL_ALEPH001157672` was attempted but was not accessible in the current browser runtime.

The browser can display the page image, but the same thumbnail URL and the original PDF remain unavailable to the local container downloader. Therefore the image has not been materialized locally and no pixel coordinates, crops, OCR result, CER/WER, or hold-out approval are claimed. The page-to-seif anchor remains the previously documented candidate only.


## OCR evaluation harness hardening — 2026-12-29

The existing CPU OCR runner was reviewed before the target scan becomes available locally. Two reproducibility details have been improved in the **horizontal research branch only**:

1. Each per-image OCR result now records the exact reference transcription file's SHA-256, alongside the image and OCR-output hashes. A future CER/WER figure can therefore be tied to an immutable reference file.
2. Hebrew WER tokenization now splits on contiguous Hebrew-letter runs rather than whitespace alone. Maqaf, punctuation and other non-Hebrew separators are treated consistently as token boundaries.
3. The run manifest records the normalization profile: NFC; remove niqqud/taamim U+0591–U+05C7; count Hebrew letters U+05D0–U+05EA (including final forms) for CER; calculate WER over contiguous Hebrew-letter runs; retain exact model, image, output and reference hashes.

A new test file, [test_ocr_cpu_trial_metrics.py](tests/test_ocr_cpu_trial_metrics.py), contains nine unit tests covering mark/punctuation normalization, final-letter distinction, maqaf splitting, exact-match zero scores, substitution, insertion/deletion, empty references and content-based file hashing.

**Execution status:** the code and tests were committed, but no test runner result is claimed in this runtime because repository checkout/runtime network access is unavailable. These tests must be run on a connected checkout before treating them as passed. This is harness validation only; no Orach Chaim OCR was executed and no CER/WER score was created.

### Reference handling rule

For the eventual Siman 25 test, reference text must be separated into exact page regions before calculation: the base Shulchan Aruch block and each commentary block are distinct targets. The reference text file hash must be stored per region. The English Wikisource translation is not an accepted Hebrew reference. The generated Sefaria-derived Hebrew witness is a text candidate only until the printed page's physical-copy identity and line correspondence are verified.

No source rights, training permissions, or hold-out approval changed.


### WER token grouping correction — 2026-12-29

A logic-level check of the first WER normalization revision showed that using the single-character Hebrew regex would split every Hebrew character into an individual token. This was corrected before treating the harness as ready: the runner now uses a dedicated contiguous-run regex (`[\\ u05D0-\\ u05EA]+`, without spaces in the actual pattern) for WER tokens, while retaining the single-letter regex for CER. The nine unit tests cover words, maqaf separators, substitutions and empty references. The tests are still not recorded as executed on the repository checkout; only the logic was independently sanity-checked in this runtime.


### Final normalization sanity check — 2026-12-29

The corrected functions were checked with ten direct logic assertions in an isolated Python check, all passing: diacritics/punctuation filtering, preservation of final-letter distinctions, multi-letter word grouping, maqaf token separation, exact-match zero scores, letter substitution CER, word substitution WER, insertion/deletion edit distance, empty-reference behavior, and SHA-256 file hashing.

This is a **logic-level check of the normalization and metric functions**, not execution of the committed nine-test `unittest` module or the full OCR runner. The repository test module remains to be run on a connected checkout. The checked source revision uses:
- `HEBREW_RUN = re.compile(r"[\u05D0-\u05EA]+")`;
- `DIACRITICS = re.compile(r"[\u0591-\u05BD\u05BF-\u05C7]")`, deliberately excluding U+05BE maqaf so WER sees it as a separator;
- SHA-256 for each exact reference transcript file.

No images were processed and no OCR accuracy claim is made.


## Isolated horizontal-research CI — 2026-12-29

A dedicated GitHub Actions workflow was added on this research branch only:

- Workflow: [horizontal-ocr-research-ci.yml](https://github.com/kerenliron123-collab/GemachStationBuild/blob/torah-lab-horizontal-research/.github/workflows/horizontal-ocr-research-ci.yml)
- Trigger is restricted to pushes on `torah-lab-horizontal-research` that touch horizontal research tools/tests or this workflow file.
- It checks out `torah-lab-horizontal-research` explicitly, sets up Python 3.11, runs `compileall` on the research tool/test directories, and runs offline unit tests. It has read-only contents permission and no model/data download or inference step.
- Run [52613870524](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52613870524), for commit `6004b417ba6fe46e4981b86fa189a49cd97afe97`, completed with **success**.
- Both workflow steps succeeded: compile step and `unittest discover`.
- The logs confirm **19 tests passed** in 0.002 seconds: 10 source downloader/provenance utility tests and 9 Hebrew OCR metric tests.

This closes the code-level validation gate for the source-fetcher and metric harness. It does not establish source scan/text identity, OCR accuracy, model superiority, a blind hold-out, or training permission. No target scan was processed, no model was run, and no training workflow/weights were touched.
