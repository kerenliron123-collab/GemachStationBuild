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

## Fine-tuning the selected acoustic model

The INT8 ONNX package already used by the editor is for inference, not fine-tuning. The selected GigaAM-He publisher provides a full 883 MB model checkpoint at [asfberlin/fast-hebrew-asr](https://huggingface.co/asfberlin/fast-hebrew-asr), pinned to revision f374969f14a6c7b9d5a829f8bfb80de041931f8b, under an MIT model license. The model card documents the earlier Hebrew adaptation. The upstream [GigaAM project](https://github.com/salute-developers/GigaAM) provides train_utils/train.py and supports loading a local GigaAM checkpoint.

Proposed conservative first experiment, after authorized Torah audio and a CUDA GPU are available:

    python train_utils/train.py --model_name /models/gigaam-he-twostage.ckpt --train_manifest stage_c/train.tsv --val_manifest stage_c/val.tsv --raw_text --max_epochs 4 --freeze_encoder_epochs 1 --lr 1e-5 --batch_size 8 --eval_batch_size 8 --accumulate_grad_batches 4 --precision 16-mixed --accelerator gpu --devices 1 --activation_checkpointing --output_dir runs/torah --exp_name gigaam_he_torah_stage_c

This is a proposed recipe, not a completed training run. The held-out test set is never passed to train.py. Do not replace the chosen model or fine-tune on the test partition.

## Eight-way paired evaluation

For every ID in test.jsonl, create one predictions row with the exact reference and the eight prediction keys:
base_raw, base_lexicon, base_gimmel, base_combined, adapted_raw, adapted_lexicon, adapted_gimmel, adapted_combined.

Then run:

    python lab/asr_stage_c/stage_c.py score --test stage_c/test.jsonl --predictions paired_predictions.jsonl --output paired_report.json

All eight variants are scored against identical held-out IDs. The report includes micro WER/CER, substitutions/deletions/insertions, results by domain and deltas versus base_raw. The adapted_* variants measure the effect of changed acoustic weights; Gimmel and lexicon variants are post-processing only.

The scorer removes Hebrew combining marks without deleting Hebrew letters, checks reference equality, and rejects missing/extra IDs.

## Findings and current limits

The previously successful Actions run named “Torah audio benchmark” actually evaluated one 7.44-second generic Hebrew FLEURS clip, not Torah/Gemara: WER 36.36%, CER 16.67%. It is a smoke test only.

Portal Daf Yomi dataset pages show directly relevant audio/text data, but GitHub Actions attempts to download them—including an authenticated attempt with the configured secret—received a gated-dataset access error. No Portal audio was copied or used.

This branch provides data validation/splitting, paired scoring and the verified full-checkpoint fine-tuning path. No acoustic weights have yet been fine-tuned on Torah/Gemara. A real run requires (1) access explicitly granted by the dataset owner or another authorized audio/transcript source and (2) a CUDA-capable runner.
