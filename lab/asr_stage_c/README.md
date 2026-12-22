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

## Authorized Portal audio import

A bounded importer is provided for the Portal dataset's published audio/transcript schema:

    python lab/asr_stage_c/import_hf_audio.py --output ./portal_gemara --limit 300 --rights-confirmed

It uses standard Hugging Face authentication only if an approved HF_TOKEN is present in the environment. It does not bypass dataset gating. It converts MP3 clips to mono 16 kHz WAV, keeps the source entry_id as the original recording ID, preserves previous-context/timestamp flags, and records the declared license and operator confirmation. It filters clips to 0.5–20 seconds.

Important: the dataset card describes transcripts and timestamps, but does not state that every transcript was human-verified against the audio. Imported rows are therefore marked unverified by default; Stage-C prepare rejects them as training data. Only after checking each included transcript against its recording should the operator pass --labels-verified. For a verified subset, use:

    python lab/asr_stage_c/import_hf_audio.py --output ./portal_gemara_verified --limit 300 --rights-confirmed --labels-verified

Then prepare leakage-safe splits:

    python lab/asr_stage_c/stage_c.py prepare --input ./portal_gemara/portal_gemara.jsonl --output ./stage_c --split-mode recording

No speaker ID is declared by the Portal schema, so recording-level separation is the strongest currently available split. The importer requires the operator to review the dataset's license and underlying source terms before passing `--rights-confirmed`.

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

Portal Daf Yomi dataset cards show Hebrew audio/text collections with about 101k–109k segments and declare CC-BY-4.0. However, anonymous streaming probes of the exact larger dataset slugs returned DatasetNotFoundError; a previous attempt to access the separate evaluation-il dataset with the configured HF secret explicitly returned a gated-dataset error. This means the audio files are not currently available to this project; no Portal audio was copied or used.

This branch provides data validation/splitting, paired scoring and the verified full-checkpoint fine-tuning path. No acoustic weights have yet been fine-tuned on Torah/Gemara. A real run requires (1) access explicitly granted by the dataset owner or another authorized audio/transcript source and (2) a CUDA-capable runner.
