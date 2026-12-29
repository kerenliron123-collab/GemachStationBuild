# External OCR benchmark and HeOCR model selection — 2026-12-29

## Scope

Horizontal research only. No training, no GPU/paid inference, no edits to app code, workflows, datasets, weights, the central progress report, or `torah-lab-stage-c`.

## 1. External Hebrew print benchmark discovered

Dataset: https://huggingface.co/datasets/moshe-kraft/historical-hebrew-print-ocr  
Leaderboard: https://huggingface.co/spaces/moshe-kraft/historical-hebrew-print-ocr  
Code: https://github.com/moshe-kraft/historical-hebrew-print-ocr

Published dataset details inspected on 2026-12-29:

- 31 scanned pages from 16 rabbinic books printed 1794–1935.
- 16 pages in Rashi script, 15 in square script; 16 pages have two columns.
- Proofread reference text plus outputs from 29 OCR/VLM runs.
- The benchmark author updated seven ground-truth pages on 2026-12-27 and recomputed scores.
- One directly relevant example is *Be'er Yitzchak, Orach Chaim* (1857/58?, Königsberg), two Rashi-script, two-column pages. This is similar old rabbinic print, **not** a page from Shulchan Aruch itself.

The benchmark README states pages 01–20 are based on Dicta Library text, manually proofread against the scans; pages 21–31 were transcribed from scans and compared with digital editions. The benchmark is a useful external reference, but not a replacement for the project's own blind set.

### Scoring limitations

The headline score is CER on Hebrew letters only. It removes whitespace, punctuation, digits and diacritics. Thus it does not test niqqud fidelity, punctuation, abbreviations, or full transcription fidelity.

The secondary "column-aligned CER" uses the reference to correct column order on two-column pages. It is diagnostic only, not an end-to-end score.

There is one run per model on 31 pages. The benchmark itself warns that small rank differences are not significant. DictaRashi's published 4.35% aggregate CER is explicitly flagged as likely optimistic because its training-book inventory is not public and 20 benchmark pages come from Dicta's library. Do not treat that number as a clean independent baseline.

### Rights and use restriction

The dataset separates rights:
- Reference text, metadata and scores: CC BY-SA 4.0.
- Scans: mostly marked public domain by the National Library of Israel, but twelve books are restricted to non-commercial use; three are marked free use. One title has no scan URL/terms in the metadata.
- Model outputs can carry additional provider restrictions.

The dataset README expressly says: **do not train on this data**. Keep this benchmark outside every training/LoRA/SFT corpus. Given the mixed scan terms, do not copy or redistribute its images in the product. Any image-based evaluation should be limited to an expressly permitted non-commercial research use and retain the stated credit.

## 2. Direct check of benchmark-book overlap with disclosed OCR training sources

The HeOCR print-reader card identifies the HeOCR line-pairs training revision `cf599a26514a03d57f844448e1e17fc49b09fcfd` and the Rivok dataset revision `62ce5c18badf325f0d71f91579e506f4fb145f33`.

Against the 16 benchmark book titles:

- Full title search in HeOCR v2 part 5 and part 7 source tables: 409 + 226 records; zero title matches.
- Rivok `training/v2/books.tsv`: 14 scanned-book records; zero title matches.
- HeOCR p1 manifest names its 21 source/work records; p3 is four historic-periodical scan groups; p2 and p6 are Vilna Talmud material.
- HeOCR p4 manifest reports 79 PBY pairs across 30 Internet Archive items, but the pinned public release does not expose a complete per-item source table alongside that manifest. It is therefore not possible to close every title/text-overlap check using only the public source inventory inspected here.

**Assessment:** No direct book-title match was found in the fully inspected p5/p7 and Rivok book lists. This is useful but incomplete negative evidence. Do not certify all 31 benchmark pages as a clean HeOCR holdout. The unresolved p4 inventory and possible text overlap remain explicit caveats.

## 3. Better-fitting HeOCR candidates for square/unpointed old print

### A. HeOCR Tesseract old-print recognizer

Repository: https://huggingface.co/HeOCR/heocr-tess-oldprint

- Current v1.2 is a 5.68 MB Tesseract `.traineddata` model, Apache-2.0, for unpointed historical printed Hebrew. It is fine-tuned from Rivok Full.
- v1.2 is marked latest, but its held-out evaluation is pending. It retrained after removing lines cut from scanned pages that make up the Rivok benchmark and removing a group of uncertain-rights sources.
- Previous v1.1 has a published held-out result on C2 P-hist-open v0.1: 18 leaves from 18 layout families, 30 regions, 973 reference lines (45,131 reference characters); the model had zero exact image-page/crop hits in its training set.
- On all eligible lines, v1.1 CER was 14.33%, compared with 16.59% for Rivok Full, 17.42% for Rivok Lite, and 33.02% for Tesseract `heb` best. On the text-overlap-filtered subset: 14.07% vs 16.37%, 17.21%, and 33.06%.
- All reported one-sided 97.5% upper bounds cleared the pre-registered -3% relative-CER margin.
- Caveats: the held-out set has only 18 layout families; the published references were produced by two independent AI passes with adjudication, not human proofreading, and a human-proofread re-score was still pending in the inspected card. Results cover unpointed Hebrew only.

**Recommendation:** use v1.1 as the measured baseline/control for the first square, unpointed print comparison; record v1.2 separately as a newer but not-yet-measured candidate. Do not call either one the winner on the project's target scan until tested side-by-side there.

### B. HeOCR line reader for square script

Repository: https://huggingface.co/HeOCR/heocr-reader-literature

- v1.0 is a 61.18 MB ONNX line reader; Apache-2.0; 15.3 million parameters; runs on CPU with ONNX Runtime.
- It is explicitly intended for late-19th/early-20th-century square-script book/periodical print, with and without niqqud.
- It is not intended for Rashi script (the card says the model saw very little Rashi; use the print reader there).
- No held-out result for this model is published.

**Recommendation:** a second square-script candidate if niqqud is important. Its line-order integration and accuracy still require evaluation; the intended use description is not proof of quality on this specific edition.

### C. HeOCR print line reader

Repository: https://huggingface.co/HeOCR/heocr-reader-print

This v1.1 ONNX model handles old print in both square and Rashi scripts. It is a sensible mixed-script candidate; the reader-literature model is a more targeted option for square-script pages. There is no published held-out score for the ONNX file itself.

## 4. Practical CPU setup and current blocker

The HeOCR package documentation says its print model files are bundled in the `heocr-models-print` package at a pinned version; installing `heocr` installs the exact model package, so model weights do not need a separate download during normal use. The resulting model files can run offline on CPU.

The current isolated runtime has Tesseract 5.5.0 and the standard `heb` language data, but not `heocr` or ONNX Runtime. Installing the package was attempted and failed because this runtime cannot resolve external package hosts (DNS/network unavailable). No model was downloaded and no new OCR score was generated. No paid Hugging Face Job or GPU was started.

## 5. Recommended next experiment

In a connected local environment, run the same 10–20 pages from a rights-cleared Shulchan Aruch / Orach Chaim scan through:

1. Existing Tesseract `heb` baseline.
2. HeOCR Tesseract old-print v1.1 (measured reference).
3. HeOCR Tesseract old-print v1.2 (newer, evaluation pending).
4. HeOCR line-reader-literature v1.0 (square-script/niqqud candidate).
5. HeOCR print line-reader v1.1 only where Rashi/mixed script is present.

Keep page image, preprocessing, page segmentation and column order identical. Measure separate CER with marks removed, CER with niqqud preserved, WER, omission/merge rate, reading-order errors and human correction time. Report each engine and mode separately. This remains inference/evaluation only; no training or weight update.

Do not use the 31-page external benchmark as training material. Treat it as a published reference only until rights and the incomplete HeOCR p4 overlap check are resolved.

## Sources inspected

- HeOCR print reader: https://huggingface.co/HeOCR/heocr-reader-print
- HeOCR square-script literature reader: https://huggingface.co/HeOCR/heocr-reader-literature
- HeOCR Tesseract old-print model and versions: https://huggingface.co/HeOCR/heocr-tess-oldprint
- HeOCR measured v1.1 evaluation: https://huggingface.co/HeOCR/heocr-tess-oldprint/tree/v1.1
- External historical Hebrew print benchmark: https://huggingface.co/datasets/moshe-kraft/historical-hebrew-print-ocr
- External benchmark scoring code: https://github.com/moshe-kraft/historical-hebrew-print-ocr/blob/main/score.py
- Rivok v2 book inventory: https://github.com/RivoksLab/tesseract-heb-rivok/blob/main/training/v2/books.tsv
- HeOCR cited training dataset revision: https://huggingface.co/datasets/HeOCR/hebrew-print-line-pairs/tree/cf599a26514a03d57f844448e1e17fc49b09fcfd
