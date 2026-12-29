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
