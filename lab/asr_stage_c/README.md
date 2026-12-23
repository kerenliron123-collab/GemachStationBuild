# Torah ASR — Stage C experiment tools

This is an isolated research module. It does not modify the production editor or replace the selected models: **GigaAM-He CTC** remains the acoustic recognizer and **hebrew-gimmel-model** remains the text candidate-ranking layer. Existing Torah lexical layers/TalmudFix remain post-processing.

## Data preparation

The command below validates a local, authorized JSONL audio/transcript manifest and creates GigaAM-compatible train/validation TSV files, a held-out test JSONL and a manifest summary.

    python lab/asr_stage_c/stage_c.py prepare --input authorized.jsonl --audio-root ./audio --output ./stage_c --split-mode speaker_recording

Each record must contain:
- audio_path, transcript, duration_seconds
- domain: gemara_shiur, gemara_reading, or torah_reading
- dataset, license, rights_confirmed=true
- a stable original recording_id (mandatory), plus speaker_id when using the strict speaker_recording split

The tool rejects missing audio, missing/empty transcripts, clips outside 0.5–20 seconds, unknown domain, missing license/rights confirmation, known GigaAM-He pretraining sources (HebDB and ivrit.ai/crowd-transcribe-v5), flagged bad segments, and rows without a stable speaker or original-recording key. It does not infer permission from public visibility.

The default split_mode speaker_recording keeps both every speaker and each original recording inside one partition. For a single lecturer with several independent shiur recordings, split_mode recording is available: recording-level leakage is still prevented, but the same lecturer may appear in multiple partitions. The summary clearly reports whether speaker-disjoint evaluation is supported.

## Authorized Portal Gemara audio import

The first targeted source is the smaller **Citing of the Gemara** corpus:

[portal-daf-yomi/daf-yomi-whisper-talmud-reading-1](https://huggingface.co/datasets/portal-daf-yomi/daf-yomi-whisper-talmud-reading-1)

Its dataset card declares CC-BY-4.0 and describes 8,286 train rows plus 437 eval rows, MP3 audio at 16 kHz, Hebrew transcripts, source entry IDs, quality_score, bad_segments and golden_segments fields. The card lists Shai Engel as the dataset creator. An authenticated probe on 2026-12-23 confirmed that the existing HF_TOKEN can access this exact gated dataset. Three sample MP3 records were downloaded in memory and decoded successfully: all three had paired transcripts, decoded at 16 kHz, and were 30 seconds long; two were marked golden and one carried bad_segments>0. The quality scores of these three records were 0.478, 0.4375 and 0.2925. The probe saved only its aggregate JSON report; it did not commit or retain audio files in the repository.

After accepting the dataset conditions using the Hugging Face account whose read token is already configured as the repository secret, import a bounded sample:

    python lab/asr_stage_c/import_hf_audio.py --output ./portal_gemara_citations --limit 300 --rights-confirmed --min-quality 0.40

The importer defaults to this 8.29k-row citation corpus and tags it as gemara_reading. It converts MP3 clips to mono 16 kHz WAV, keeps entry_id as the original recording ID, stores creator separately (it is not assumed to be the lecturer), uses only an explicit speaker/name field as a speaker hint, and preserves quality_score, golden_segments and bad_segments. Rows explicitly marked golden_segments=true can pass the label-quality gate; bad_segments>0 and non-golden rows are rejected unless the operator explicitly verifies them. For manually checked rows, pass --labels-verified. Review the underlying audio/source rights before using --rights-confirmed.

Prepare recording-disjoint splits:

    python lab/asr_stage_c/stage_c.py prepare --input ./portal_gemara_citations/portal_gemara.jsonl --output ./stage_c --split-mode recording --min-quality 0.40

The dataset schema does not expose a reliable speaker ID for every row, so original recording separation is guaranteed; speaker-disjoint separation cannot be claimed. The larger 101k-row shiur corpus remains a separate source and still requires its own accepted access and label-quality review.

## Fine-tuning the selected acoustic model

The INT8 ONNX package already used by the editor is for inference, not fine-tuning. The selected GigaAM-He publisher provides a full checkpoint at [asfberlin/fast-hebrew-asr](https://huggingface.co/asfberlin/fast-hebrew-asr), pinned to revision `f374969f14a6c7b9d5a829f8bfb80de041931f8b`, under an MIT model license. The model card documents the earlier Hebrew adaptation. The upstream [GigaAM project](https://github.com/salute-developers/GigaAM) provides `train_utils/train.py` and supports loading a local GigaAM CTC checkpoint.

Install the upstream training dependencies and fetch the exact checkpoint revision:

    pip install -e ".[train,torch]"
    hf download asfberlin/fast-hebrew-asr gigaam-he-twostage.ckpt --revision f374969f14a6c7b9d5a829f8bfb80de041931f8b --local-dir /models/fast-hebrew-asr

Proposed conservative first experiment, after authorized Torah audio and a CUDA GPU are available:

    python train_utils/train.py --model_name /models/fast-hebrew-asr/gigaam-he-twostage.ckpt --train_manifest ./stage_c/train.tsv --val_manifest ./stage_c/val.tsv --raw_text --max_epochs 4 --freeze_encoder_epochs 1 --lr 1e-5 --batch_size 8 --eval_batch_size 8 --accumulate_grad_batches 4 --precision 16-mixed --accelerator gpu --devices 1 --activation_checkpointing --output_dir ./runs/torah --exp_name gigaam_he_torah_stage_c

This is a reproducible proposed recipe, not a completed training run. The held-out test set is never passed to train.py. Do not replace the chosen model or fine-tune on the test partition.

After training, evaluate the original and adapted acoustic weights on exactly the same test recordings:

    python lab/asr_stage_c/infer_gigaam_pair.py --test ./stage_c/test.jsonl --base-checkpoint /models/fast-hebrew-asr/gigaam-he-twostage.ckpt --adapted-checkpoint ./runs/torah/models/gigaam_he_torah_stage_c/PUT_BEST_CHECKPOINT_HERE.ckpt --output-predictions ./stage_c/acoustic_predictions.jsonl --output-report ./stage_c/acoustic_report.json --device cuda

The paired runner writes base_raw and adapted_raw predictions and micro WER/CER overall and by domain. It deliberately does not apply Gimmel or TorahLex, so it measures acoustic-weight change alone. The exact best-checkpoint filename should be taken from the Best: path printed by the GigaAM training run.

## Eight-way paired evaluation

For every ID in test.jsonl, create one predictions row with the exact reference and the eight prediction keys:
base_raw, base_lexicon, base_gimmel, base_combined, adapted_raw, adapted_lexicon, adapted_gimmel, adapted_combined.

Then run:

    python lab/asr_stage_c/stage_c.py score --test stage_c/test.jsonl --predictions paired_predictions.jsonl --output paired_report.json

All eight variants are scored against identical held-out IDs. The report includes micro WER/CER, substitutions/deletions/insertions, results by domain and deltas versus base_raw. The adapted_* variants measure the effect of changed acoustic weights; Gimmel and lexicon variants are post-processing only.

The scorer removes Hebrew combining marks without deleting Hebrew letters, checks reference equality, and rejects missing/extra IDs.

## Findings and current limits

The previously successful Actions run named “Torah audio benchmark” actually evaluated one 7.44-second generic Hebrew FLEURS clip, not Torah/Gemara: WER 36.36%, CER 16.67%. It is a smoke test only.

Important training constraint: this corpus's first three decoded clips were 30 seconds each. The current importer and Stage-C validation allow clips up to 20 seconds, and upstream GigaAM fine-tuning also defaults to --max_duration=20.0. These records therefore cannot enter the current training manifest unchanged. The next data-preparation change must either split longer recordings at reliable transcript timestamps into <=20-second aligned examples, or explicitly validate a safe larger duration setting against the pinned GigaAM checkpoint. The has_timestamps flag and source entry metadata must be audited before choosing the split strategy. The larger 101k-row shiur corpus and the separate evaluation datasets remain distinct sources with their own access/quality checks; anonymous probes for those slugs still fail.

The latest authenticated sample-decode workflow and Stage-C code validation both completed successfully on the research branch. The sample read is a connectivity/format check, not a Torah ASR accuracy benchmark. No audio has been committed to the repository, no train/validation/test corpus has yet been imported, and no acoustic weights have been fine-tuned. The selected model stack remains unchanged. A real training run still requires a quality-filtered recording-disjoint dataset and a CUDA-capable runner.
