# HeOCR CPU deployment and training-data provenance audit — 2026-12-29

## Scope and safety boundary

Horizontal research only. This audit reads public model and dataset metadata and checks whether an isolated local CPU inference setup is available. It does not edit application code, training workflows, existing train/test files, model weights, or the central progress report. No training, GPU allocation, paid Hugging Face Job, or paid sandbox was started.

## 1. HeOCR reader: verified deployment facts

Repository: https://huggingface.co/HeOCR/heocr-reader-print  
Inspected model revision: `0670b7c5d5b5a9feb6c5b0cb877e0af62f2890be` (last modified 2026-12-21).

- The current published reader is v1.1, an int8 ONNX model, 16,630,109 bytes; the card gives SHA-256 `5575f751902fc9095c83d5ea8aaff2692ae770585e180a789f901690e8b9796d`.
- The model card lists Apache-2.0 for the weights, about 15.3 million parameters, and CPU inference with ONNX Runtime.
- The card says v1.1 is bundled in the `heocr` package from version 0.4.10; no separate weight download should be necessary once that package is installed.
- It is a one-line reader for historical printed Hebrew, including niqqud and square/Rashi scripts. It is not a handwriting model. The card identifies faded print and certain visually similar worn letters as weak points.
- The published model file has no standalone held-out accuracy result. The figures linked from HeOCR are for complete HeOCR system configurations on registered sets, not a direct score for this ONNX file.

Suggested isolated CPU trial, once the package is available:
    pip install "heocr>=0.4.10"
    heocr input.pdf --ocr-model old-print --force-ocr

For a clearly pointed sample, run a separate `pointed` mode comparison. Preserve the raw output and do not normalize the source image or transcription before scoring.

## 2. Training-data overlap audit

### Explicit, published overlap

The model card says it was trained in December 2026 on approximately 16 million line samples. It explicitly identifies:

- Rivok Labs' Hebrew print line data: 24,643 real printed lines from 14 books, with additional synthetic lines in the training recipe. The listed book directories include historical Hebrew works such as Tosefta Moed, Seder Tefilot, Sifre de-Agadeta, and works on Tannaim and Amoraim. The reviewed 14-book directory list did not show a Shulchan Aruch / Orach Chaim title.
- HeOCR's Hebrew print line-pairs dataset, including the pinned revision `cf599a26514a03d57f844448e1e17fc49b09fcfd`.
- A specifically disclosed Vilna/Romm Talmud component: 123,032 lines in the model card's cited data revision, comprising 21,007 Gemara lines and 102,025 Rashi/Rashbam/Tosafot lines.

That last component is a direct corpus-overlap warning: the Slavuta Bavli pages previously used for a smoke test are not a clean independent accuracy benchmark for this model family. They remain an operational test only.

### Pinned dataset inspection

The cited `cf599...` dataset revision contains the v2 book-level parts and their source lists. The p5 and p7 source tables were read in full:

- p5: 409 title records.
- p7: 226 title records.
- Exact title search over both tables for שולחן ערוך, אורח חיים, חושן משפט, משנה תורה / רמב"ם, and ארבעה טורים returned zero matches.

This is useful negative evidence for those two source lists only. It is not proof that every model-training input or every book in the dataset is free of related material.

The current public dataset card (revision `e3ffbe140b918547edc18fd355a4363830aad7b7`, last modified 2026-12-23) describes 575,920 line crops across the legacy and edition configurations. It also contains newer `lines100` configurations that are not named explicitly in the model card's training-source list. A sample row in `lines100_ia_commons` identifies a scan titled `משנה תורה דפוס ווארשא-ווילנא כרך ראשון 1.pdf`.

This is an unresolved provenance edge, not evidence that this specific configuration was used to train v1.1. The model card does not pin the complete configuration list and data-manifest combination used for every one of its 16 million samples. Dataset Viewer full-text/filter queries timed out during this audit, so a row-complete scan-source audit could not be completed.

### Consequence for the proposed Orach Chaim scan

The two Commons/Sefaria scans of Shulchan Aruch, Orach Chaim, Lemberg 1893 (mechanical reprints dated 1958–1961) remain promising OCR candidates. The scan pages describe the images as public domain / PDM 1.0; image rights, transcription rights, and metadata rights must still be tracked separately.

However, the candidate is **not yet certified as an independent held-out benchmark**. The published title checks are incomplete for all data configurations and exact image/work overlap has not been resolved. Use it for exploratory OCR comparison only until the full training source inventory and work-level exclusion check are available.

## 3. Local execution check

The current isolated runtime has Tesseract 5.5.0, but it does not have `heocr`, `onnxruntime`, or `onnx` installed. A temporary `pip install heocr>=0.4.10` attempt failed because DNS/network access from this runtime is unavailable (`Temporary failure in name resolution`). No package was installed, no model weights were downloaded, and no inference was run.

This is an environment/network blocker, not evidence that the package or model is unavailable. Do not use a paid cloud Job or GPU merely to work around it. The user's own connected local machine can run the above CPU command in a separate virtual environment when package access is available.

## 4. Next decisive experiment

1. Obtain the published HeOCR package in an isolated local environment with ONNX Runtime CPU.
2. Select 20–30 Orach Chaim pages only after recording page IDs, scan hash, edition, and a manually checked reference transcription.
3. Run Tesseract and HeOCR on the same images, keeping layout and preprocessing identical.
4. Score character error rate (with and without niqqud), word error rate, reading order, line omissions/merges, and human correction time. Keep per-page outputs and aggregate scores.
5. Do not call this a clean holdout until the complete training-config list has been checked against the scan and work. If this cannot be established, report it as a diagnostic OCR comparison, not an independent benchmark.

## References

- Model card and file hashes: https://huggingface.co/HeOCR/heocr-reader-print
- Training line-pairs dataset and version history: https://huggingface.co/datasets/HeOCR/hebrew-print-line-pairs
- Rivok line-pairs dataset: https://huggingface.co/datasets/Rivok/tesseract-heb-rivok-v2-lines
- Orach Chaim, part one: https://commons.wikimedia.org/wiki/File:שולחן_ערוך_אורח_חיים_חלק_ראשון.pdf
- Orach Chaim, part two: https://commons.wikimedia.org/wiki/File:שולחן_ערוך_אורח_חיים_חלק_שני.pdf
