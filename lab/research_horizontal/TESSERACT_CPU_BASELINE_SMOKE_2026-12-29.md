# Tesseract CPU baseline smoke run — 2026-12-29

## Scope and boundary

This is a local operational smoke test using only the already-installed Tesseract 5.5.0 and its standard Hebrew model (`heb`). It uses the three central-column PNG crops from the previously handled Slavuta Talmud scan.

It is **not** the requested Orach Chaim comparison, not a clean independent accuracy benchmark, and not a training experiment. No aligned, manually checked reference transcription was available, so no CER or WER is claimed. The source is retained only as an operational test; it is not promoted to an approved source or training example.

No application code, training workflow, train/test data, model weights, central progress report, or `torah-lab-stage-c` was modified. No cloud sandbox, paid inference, or GPU was used.

## Run configuration

- Tesseract: 5.5.0
- Language/model: `heb` (system-installed Hebrew model)
- OEM: 1
- Page segmentation: PSM 6 (single uniform text block; the images are already cropped to the central column)
- All three images were run separately with the same settings.
- Total measured OCR time: 44.2714 seconds.
- All 3/3 pages returned successfully.
- Total output length: 7,929 Unicode characters.

| Input crop | Image SHA-256 | Output characters | Runtime |
|---|---|---:|---:|
| central-column.png | `7eba17170e32404640fdbd46cfdde8e1e40357c52d2141038baec80056088131` | 993 | 13.6933 s |
| central-column-2.png | `333cb593aba3917a6dab2626899984875df44f8dcf84e9a9bb2b9dc1dcb5769d` | 2,760 | 15.3450 s |
| central-column-3.png | `2a3ca5fcd12019239e6b51e7f42d49c124633612f3a3d6f149b40863f32b85d2` | 4,176 | 15.2331 s |

The raw OCR outputs and their SHA-256 values are recorded in the companion JSON manifest generated locally at `/mnt/data/slavuta_ocr_trial_heb_psm6_complete/run.json`. The script stores output text separately for each model and image.

## Interpretation

This run proves the local baseline runner works and completes the three already-available images in about 44 seconds. It does not establish recognition quality because there is no independent, source-verified page transcription aligned to these crops.

An initial PSM 3 full-page segmentation pass exceeded the execution limit. PSM 6 succeeded when the pages were executed individually. This is useful evidence for the trial harness: process pages individually or with a conservative per-image timeout rather than launching a long batch.

## HeOCR model comparison blocker

The HeOCR Tesseract weights are not present in this runtime. The Hugging Face host is not resolvable from the environment (DNS lookup failure for huggingface.co). The CPU Tesseract runtime itself is available, but the missing traineddata files prevent running the oldprint-v1 and P-hist candidates here.

The next controlled comparison remains:
1. Tesseract `heb` baseline;
2. HeOCR `heocr_oldprint_v1`;
3. P-hist v1.1 (`phist_v2`);
4. P-hist v1.2.

Do not create a paid sandbox or use GPU inference without explicit authorization. The portable runner is now committed under this research branch; once the four model files are available locally, the same image directory and PSM can be used for all models.

## Companion tool

`lab/research_horizontal/tools/ocr_cpu_trial.py`

The runner:
- records Tesseract version, model label, command settings, per-image runtime, input/output SHA-256;
- preserves raw outputs;
- optionally computes Hebrew-letter CER and word-level WER when matching reference text files are supplied;
- fails closed when the output directory already contains files;
- does not download models or alter source images.

Example command with model files installed in one tessdata folder (including a copy of the base `heb.traineddata`):

```bash
python ocr_cpu_trial.py --images pages --output run-01 --tessdata-dir tessdata \
  --model heb=heb \
  --model oldprint=heocr_oldprint_v1 \
  --model phist11=phist_v1_1 \
  --model phist12=phist_v1_2 \
  --psm 6
```

The filenames in the model directory should be `heb.traineddata`, `heocr_oldprint_v1.traineddata`, `phist_v1_1.traineddata`, and `phist_v1_2.traineddata`, so the Tesseract language aliases above resolve exactly.

