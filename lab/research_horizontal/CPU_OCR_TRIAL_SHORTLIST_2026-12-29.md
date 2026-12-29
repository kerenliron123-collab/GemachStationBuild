# CPU OCR trial shortlist and local runbook — 2026-12-29

## Scope

This is a horizontal-research deliverable only. No application code, training workflow, train/test data, model weights, central progress report, or torah-lab-stage-c was modified. No model training or inference was run in a paid cloud environment.

## 1. New targeted candidate: HeOCR oldprint-v1 (R7 arm)

Model: https://huggingface.co/HeOCR/heocr-tess-oldprint-r7

- File: heocr_oldprint_v1.traineddata, 3,628,595 bytes.
- SHA-256: f8090760b5b02d09cf4ddb435e7a5e34089f6f17cde9cfb6c67fd06c6f17ec02.
- Licence: Apache-2.0; retain LICENSE, NOTICE and NOTICE.r7 when redistributing.
- Intended domain: 19th- and early-20th-century square-script Hebrew books and rabbinic editions.
- Explicitly out of scope: Rashi script, handwriting, niqqud and cantillation. Tesseract performs page layout; the model performs line recognition.

### Training provenance checked from the model's JSON training record

76,946 training lines:
- 22,910 lines from four older printed books using Project Ben-Yehuda labels.
- 14,036 real lines from three rabbinic editions (18.2% of the round):
  - Machzor Vitry, Berlin 1889–1897;
  - Midrash Lekach Tov, Vilna 1884;
  - Bet Nekhot ha-Halakhot o Toratan shel Rishonim, Frankfurt 1881.
- 40,000 rendered lines from the official Israeli gazette/law booklets (52.0% of the round).

The training record explicitly states that these are not OCR-generated labels. The model continues HeOCR R7. The R7 parent record lists 30 source books/editions; exact title search found no Shulchan Aruch / Orach Chaim match in the inspected parent and oldprint-v1 source lists.

Important caveat: although this is the most specifically rabbinic old-print candidate found so far, the model card says it has not yet been scored on its own held-out old/rabbinic-print test. Its 38-page audit2 set was used to choose the model and is not a published accuracy score.

## 2. Candidate ranking for the first controlled CPU trial

| Priority | Engine | Why include it | Limits |
|---|---|---|---|
| 1 | Existing Tesseract heb | Local baseline already installed | General model, not tuned for old print |
| 2 | HeOCR heocr_oldprint_v1 (R7 oldprint) | Directly intended for square old/rabbinic print; 3 rabbinic editions in train | No held-out old-print score; unpointed only |
| 3 | HeOCR phist_v2 v1.1 | Published measured old-print reference; 14.33% CER on its registered 18-leaf set vs 33.02% for stock heb best | Small set; AI-produced/adjudicated references not yet human-proofread; not a guarantee on the target edition |
| 4 | HeOCR heocr-tess-oldprint-v1.2 | Current successor to measured v1.1; same task family | Held-out evaluation pending; do not inherit v1.1's score |
| Conditional | HeOCR heocr_pointed v1.1 / heocr-reader-literature | Use only if the selected scan genuinely prints niqqud and the goal includes preserving it | No public held-out score; different runtimes |

Do not include R8b in the first minimal run: it is broader printed Hebrew, has no held-out score, and its card records a regression on a small, dark, grainy development scan. It may be revisited only if the first candidates fail to handle the target's abbreviations.

## 3. Exact CPU commands (no HeOCR Python package required for Tesseract models)

The Tesseract traineddata candidates can be used directly with the Tesseract 5 executable already found in the working environment (5.5.0). Download the model files on a connected local computer from the immutable model paths below, then put each traineddata file in a folder such as C:\heocr-trial\tessdata.

- R7 old/rabbinic print: https://huggingface.co/HeOCR/heocr-tess-oldprint-r7/resolve/main/heocr_oldprint_v1.traineddata
- Measured P-hist v1.1 baseline: https://huggingface.co/HeOCR/heocr-tess-oldprint/resolve/v1.1/phist_v2.traineddata
- Current P-hist v1.2: https://huggingface.co/HeOCR/heocr-tess-oldprint/resolve/v1.2/heocr-tess-oldprint-v1.2.traineddata
- Pointed print (conditional only): https://huggingface.co/HeOCR/heocr-tess-pointed/resolve/main/heocr_pointed.traineddata

For one image, write each output to a separate file and keep the raw engine output:

    tesseract page.png stdout -l heb --oem 1 --psm 3
    tesseract page.png stdout --tessdata-dir C:\heocr-trial\tessdata -l heocr_oldprint_v1 --oem 1 --psm 3
    tesseract page.png stdout --tessdata-dir C:\heocr-trial\tessdata -l phist_v2 --oem 1 --psm 3
    tesseract page.png stdout --tessdata-dir C:\heocr-trial\tessdata -l heocr-tess-oldprint-v1.2 --oem 1 --psm 3

For a crop that contains exactly one printed line, change --psm 3 to --psm 7. For full pages, keep --psm 3 initially and do not vary the layout mode between models.

### Trial protocol

- Use the same 10–20 page images, resolution, preprocessing, and page-segmentation mode for all models.
- Choose pages from the actual target Orach Chaim scan, not the Slavuta Bavli sample. The Bavli sample is a smoke-test source only because of the known Vilna text-family overlap.
- Keep model outputs raw. Measure letter CER with niqqud removed, a separate mark-preservation metric if the page is pointed, WER, omissions/merged lines, and reading-order errors.
- Check each model separately on square base text and any Rashi/gloss regions. Do not score a Rashi-only crop with the square-only R7 oldprint model.
- Preserve scan SHA256, exact page numbers, model file SHA256, Tesseract version, command line, elapsed time and output file hash.

This is an inference-only comparison. It does not authorize training or the use of these sources as SFT/LoRA material.

## 4. Compute decision

The available Hugging Face CPU Basic sandbox is metered at USD 0.000167/minute. Since the user has not authorized paid cloud compute, no sandbox was created. The model files are small enough for CPU inference on a connected local machine; no GPU should be necessary for this first OCR pass.

The current research runtime has Tesseract 5.5.0 and the previous Slavuta smoke-test images, but it lacks external package-download access. It could not retrieve binary model weights from Hugging Face, so it did not run the newly selected weights. This is a runtime-network limitation, not a missing-model issue.

## 5. Decision and immediate next step

For a square-script, unpointed Orach Chaim scan, the minimal informative comparison is:

1. Tesseract heb (baseline);
2. HeOCR heocr_oldprint_v1 (closest domain fit);
3. HeOCR phist_v2 v1.1 (measured external reference);
4. HeOCR P-hist v1.2 (newer unmeasured candidate).

Use heocr_pointed only if the chosen printed page contains niqqud. Use heocr-reader-literature only if a subsequent line-reader evaluation is needed.

Do not claim a winner from model-card figures. The winner for this project is determined only by the same-page target-scan comparison and source-verified reference text.

## Sources

- R7 old/rabbinic print model: https://huggingface.co/HeOCR/heocr-tess-oldprint-r7
- R7 source/training record: https://huggingface.co/HeOCR/heocr-r7-tesseract-heb
- Measured P-hist old-print model: https://huggingface.co/HeOCR/heocr-tess-oldprint/tree/v1.1
- Current P-hist v1.2: https://huggingface.co/HeOCR/heocr-tess-oldprint/tree/v1.2
- Pointed-print model: https://huggingface.co/HeOCR/heocr-tess-pointed
- Square-script ONNX line reader: https://huggingface.co/HeOCR/heocr-reader-literature
- Previous segment-retrieval and OCR overlap report: lab/research_horizontal/SEGMENT_RETRIEVAL_AND_OCR_OVERLAP_2026-12-29.md
