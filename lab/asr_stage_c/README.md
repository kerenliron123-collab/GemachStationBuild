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

After accepting the dataset conditions using the Hugging Face account whose read token is already configured as the repository secret, scan the complete published training split (8,286 source rows) with the same conservative quality and label filters:

    python lab/asr_stage_c/import_hf_audio.py --output ./portal_gemara_citations --limit 8286 --rights-confirmed --min-quality 0.40

The importer defaults to this citation corpus and tags it as gemara_reading. It decodes MP3 to mono 16 kHz WAV, extracts each non-empty text span between consecutive timestamp tokens, and verifies the extracted span count against metadata number_of_segments. Adjacent spans separated by at most 1.25 seconds are merged while the resulting chunk remains <=20 seconds. The same timestamp boundaries crop the audio, so the emitted Hebrew text remains aligned to its audio. Invalid, non-monotonic, out-of-range or count-mismatched timestamp rows are rejected rather than guessed. A >20-second clip without usable timestamps is also rejected. The original source field is used as recording_id (conservatively grouping all rows from the same source), while entry_id is preserved as source_entry_id; this prevents source-level leakage between train/validation/test. The creator field is kept as source_creator and is never mistaken for a lecturer/speaker. Speaker-disjoint evaluation is not claimed unless an explicit speaker ID exists. The importer preserves quality_score, golden_segments, bad_segments, source seek position and previous-context metadata. By default it requires quality_score >=0.40, golden_segments=true and bad_segments=0. For manually verified non-golden rows, pass --labels-verified after checking every transcript against the audio. Review the dataset's stated CC-BY-4.0 license and the underlying source terms before using --rights-confirmed.

Prepare recording-disjoint splits:

    python lab/asr_stage_c/stage_c.py prepare --input ./portal_gemara_citations/portal_gemara.jsonl --output ./stage_c --split-mode recording --min-quality 0.40

On 2026-12-23, the authenticated Stage-C run scanned 300 source rows, accepted 32, and wrote 55 timestamp-aligned chunks from 32 source recordings (0.1839 hours of audio). The remaining rows were rejected by the quality threshold, source bad-segment flags, non-golden labels, or duplicate-entry protection. The recording-disjoint split contained 44 train chunks from 26 recordings, 6 validation chunks from 3 recordings, and 5 held-out test chunks from 3 recordings. Explicit lecturer IDs were unavailable, so speaker-disjoint evaluation is not claimed. This confirms the import/split pipeline, but the small sample is not sufficient for robust fine-tuning or a meaningful accuracy estimate. The next run scans all 8,286 declared training rows while retaining the >=0.40 quality threshold, golden labels and bad_segments=0 filter. The larger 101k-row shiur corpus remains a separate source and still requires its own access and label-quality review.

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

The Portal sample-decode and timestamp audit completed successfully. All three inspected records were 30-second, 16 kHz MP3 clips with monotonic timestamp tokens; their 8, 6 and 7 non-empty text intervals exactly matched metadata number_of_segments. The bounded importer then decoded these MP3 files and wrote four <=20-second timestamp-aligned WAV chunks from the two golden, quality-qualified rows. The low-quality third row was correctly rejected. The audio was created only on the ephemeral Actions runner and was not committed to the repository.

The successful 300-row run is a pipeline smoke test only: it contains 0.1839 hours of audio and only 32 source recordings. The next data step is a full scan of the 8,286-row training split, preserving source-level recording-disjoint partitions and the attribution notice. The importer does not manually verify the dataset's golden transcripts; the report records labels_verified_by_operator=false. A bounded 80-step CPU fine-tuning pilot subsequently completed and produced a measured paired improvement on the same 73 held-out clips; this remains a pilot, not a final independent confirmation. The selected GigaAM-He + hebrew-gimmel-model stack remains unchanged. Fine-tuning will start only after the larger corpus is checked for size, label quality, independent recordings, and CUDA-runner availability.


## Unadapted acoustic baseline evaluation

The complete Stage-C import is stored as a GitHub Actions artifact. Before any fine-tuning, run the original selected acoustic checkpoint on every sealed test clip:

    python lab/asr_stage_c/eval_gigaam_baseline.py --test ./portal-gemara-stage-c/splits/test.jsonl --audio-root ./portal-gemara-stage-c/audio --base-checkpoint ./models/fast-hebrew-asr/gigaam-he-twostage.ckpt --output-predictions ./baseline/gemara_test_predictions.jsonl --output-report ./baseline/gemara_baseline_report.json --device cpu

This tool remaps the temporary runner paths by hashed audio filename, checks all held-out audio is present, evaluates base_raw only, and reports WER/CER overall, by domain and by recording group. It does not apply Gimmel/TorahLex/TalmudFix and does not use held-out references for training. The pinned Actions workflow downloads the previously prepared data artifact and the exact selected base checkpoint to perform this evaluation.

Current full-scan result (2026-12-23): 8,286 source rows scanned; 434 accepted source rows; 694 timestamp-aligned chunks; 2.2526 audio hours. Recording-disjoint split: 549 train chunks (1.7852 h), 72 validation chunks (0.2341 h), 73 held-out test chunks (0.2333 h). There are 434 unique source recordings and 43 recording groups in each split. Rejections: 4,061 below quality threshold, 633 source-flagged bad segments, 99 not marked golden, 3,045 duplicate entry IDs, and 14 invalid timestamp alignments. Labels are still marked labels_verified_by_operator=false; this is not a human re-audit of every utterance.

The 80-step CPU acoustic pilot has now completed, with the paired results documented above. The next decision depends on a manual audit of sample labels, a larger amount of independent Torah audio, and a new locked test set. The 2.25-hour corpus is a useful pilot, not a sufficient basis for claiming reliable improvement.


## Selected Gimmel model: held-out post-processing test

The text-correction layer is evaluated separately from the acoustic model. The workflow loads the already-selected `hebrew-gimmel-model` ONNX package and applies editor-compatible masked pseudo-log-likelihood candidate scoring to the raw GigaAM predictions for the same 73 held-out clips. Candidate words come only from the recording-disjoint Stage-C `train.tsv` transcript vocabulary (minimum frequency 2), using Hebrew bigram retrieval and bounded edit distance. The held-out reference text is not exposed to candidate generation or Gimmel scoring; it is used only by the final WER/CER scorer. Multiple score margins are reported as diagnostics, not selected as a production threshold. This is a post-processing test and does not retrain or alter GigaAM-He or Gimmel weights.

The initial acoustic baseline on 73 held-out Gemara clips completed on 2026-12-23 with GigaAM-He base_raw WER 79.67% and CER 32.72%. This is the untouched acoustic starting point. The Gimmel workflow tests whether the selected text model can reduce errors on top of that same baseline; any reported reduction must be evaluated on identical IDs and without using the test references as candidates.

Reproduce the correction comparison after downloading the Stage-C and baseline artifacts:

    python lab/asr_stage_c/eval_gimmel_postprocess.py --train-manifest data/splits/train.tsv --baseline-predictions baseline/gemara_test_predictions.jsonl --gimmel-dir gimmel --output-dir gimmel-report


## Gimmel scoring correction: match the editor exactly

The first held-out text-correction run used the mean masked-token log probability per word. That did not match the existing editor implementation: `lab/torah_model_integration.py` sums each subword's `cand_logp` in `score_candidates()`. The evaluator has therefore been corrected to rank candidates by the same sum. The previous mean-scored result (WER 84.20% at margin 0.00; 83.80% at margin 0.25 versus 79.67% raw) is retained as a diagnostic and must not be treated as the editor's actual Gimmel behaviour. The corrected score-sum implementation is checked by a regression test that distinguishes sum from mean ranking.

Threshold selection will be performed on the recording-disjoint validation split only. The test split is not used to select the score margin. The earlier test has already been inspected during implementation, so it remains a pilot set rather than a pristine final confirmatory benchmark.


## Experimental acoustic fine-tuning pilot (CPU)

The Stage-C training manifests were created on an ephemeral runner, so their absolute audio paths must be relocated to the downloaded artifact before training. Use `lab/asr_stage_c/relocate_stage_c_tsv.py` to verify and rewrite every `train.tsv`/`val.tsv` path against the local `audio/` folder. The paired acoustic evaluator similarly accepts `--audio-root` to remap test audio paths by their stable hashed filenames.

The first corrected CPU fine-tuning pilot used the selected GigaAM-He checkpoint, 549 training chunks (1.7852 hours), and the separate 72-row validation manifest. It completed exactly 80 optimizer steps with the full encoder trainable from the start, at learning rate 1e-5. The pinned GigaAM rotary-position cache was patched at runner setup to clone inference-mode tensors before autograd use; a targeted gradient regression test passed. Run 51302813354 completed successfully. On the same 73 held-out clips, base_raw WER/CER changed from 79.6721% / 32.7237% to adapted_raw 58.2295% / 21.5056%: 327 fewer word errors (1,215 to 888) and 687 fewer character errors (2,004 to 1,317). Validation WER at step 80 was 59.94%. The checkpoint and paired report are retained in the Actions artifact. This is a promising pilot only: this test set had already been inspected in earlier Gimmel diagnostics, the transcript labels were not fully re-audited by a human, and an independent manually checked test is still required. No editor/production file is changed.


## Validation-locked Gimmel test

The editor-compatible score-sum Gimmel method is first scored on the 72-row validation split. `select_gimmel_margin.py` selects the lowest validation WER (ties prefer the larger margin) and writes a locked margin record. The selected margin is then applied unchanged to the independent 73-row test prediction set. The test references are used only for final scoring, never to choose the margin. Because the test set was previously inspected during the initial mean-scoring diagnostic, this result is reported as a pilot, not a pristine confirmatory benchmark.

Validation score-sum results (2026-12-23): raw GigaAM WER 80.44%, CER 32.81%; selected margin 4.0 gave validation WER 77.06%, CER 32.98%. The validation-selected threshold is not approved for production unless the independent test confirms the improvement and the character metric is acceptable.


## Validation-locked Gimmel pilot result (2026-12-23)

Using the exact editor-compatible sum of subword masked-token log probabilities and a margin of 4.0 selected on the 72-row validation split only, the sealed 73-clip Gemara test pilot scored GigaAM base_raw WER 79.6721% / CER-no-spaces 32.7237%, versus GigaAM + Gimmel WER 75.8033% / CER-no-spaces 33.0666%. This is 59 fewer word errors (1,215 to 1,156) but 21 more character errors (2,004 to 2,025). The text layer improves word-level score in this pilot, but character error rises slightly; it is not approved for automatic production use. The same test set was previously inspected in an earlier diagnostic run with a non-editor-equivalent mean scoring method, so this is not a pristine independent confirmatory benchmark. Do not use this result to choose or tune the margin.

The first bounded CPU fine-tuning attempt reached GigaAM validation but failed because Torchaudio 2.10 required TorchCodec for WAV decoding. A retry now includes `torchcodec==0.10`; no acoustic weight update has yet completed.


## GigaAM TSV field compatibility

The Stage-C audit manifest retains `transcription_raw`. Upstream GigaAM `AudioDataset` reads the label only from a TSV column literally named `transcription`. The relocation helper now writes both: `transcription` is an exact copy of `transcription_raw`, while all original audit fields remain intact. A regression test verifies the alias. This prevents `AudioDatasetSample.tokens` from being left `None` during CTC fine-tuning.


## Experimental CTC prefix beam + domain text LM

The selected GigaAM-He CTC head emits frame-level class log probabilities. The pinned upstream greedy decoder chooses one highest-scoring class per frame; it does not search multiple candidate output prefixes. The isolated ctc_beam.py module implements standard CTC prefix beam search and an add-alpha-smoothed character n-gram language model. The companion decode_gigaam_ctc.py script reads acoustic probabilities directly from the already selected checkpoint and leaves its weights unchanged.

The experiment has two explicit modes:

1. Validation mode evaluates a fixed beam/token-pruning configuration over an LM-weight grid and writes one selected configuration based on validation WER (then CER, then the smaller LM weight).
2. Locked-test mode requires that configuration. It refuses to run if the train manifest or optional extra text corpus differs from the exact sources used during validation.

Example validation command:

    python lab/asr_stage_c/decode_gigaam_ctc.py --purpose validation \
      --checkpoint ./models/fast-hebrew-asr/gigaam-he-twostage.ckpt \
      --train-manifest ./training_manifests/train.tsv \
      --manifest ./training_manifests/val.tsv --audio-root ./data/audio \
      --output-predictions ./ctc_validation_predictions.jsonl \
      --output-report ./ctc_validation_report.json \
      --selected-config ./ctc_selected_config.json --beam-width 16 --token-topk 24 \
      --lm-order 4 --lm-weights 0,0.05,0.1,0.2,0.3,0.4

After reviewing validation, use only the resulting locked config for a test run:

    python lab/asr_stage_c/decode_gigaam_ctc.py --purpose locked-test \
      --checkpoint ./models/fast-hebrew-asr/gigaam-he-twostage.ckpt \
      --train-manifest ./training_manifests/train.tsv \
      --manifest ./data/splits/test.jsonl --audio-root ./data/audio \
      --locked-config ./ctc_selected_config.json \
      --output-predictions ./ctc_test_predictions.jsonl \
      --output-report ./ctc_test_report.json

The initial character LM is intentionally trained only from the Stage-C training transcripts, optionally augmented with a separately supplied, rights-cleared text corpus using --extra-text. It is not yet the full Torah/Gemara/Shulchan-Aruch language model. Any additional corpus needs documented provenance and permission. The test split is never used to build the LM or select its weight. The beam module has synthetic tests for blank handling, repeated labels, LM re-scoring, SentencePiece word boundaries and Hebrew niqqud normalization.

This implementation is a research prototype, not a production decoder. Its output must be compared with the existing greedy decode, acoustic-only beam and the validation-locked LM beam on identical IDs. Do not enable it in the editor unless both WER and CER improve acceptably on a new independent test set and decoding latency is acceptable.


## Sefaria Hebrew canonical text corpus

\`build_sefaria_domain_corpus.py\` downloads the current Sefaria-Export index and selects only exact canonical primary-text category paths: Tanakh, Bavli/Yerushalmi tractates under Seder categories, Shulchan Arukh sections and Mishneh Torah. Commentaries and translations are excluded.

Each individual Hebrew version JSON is checked for its own \`license\` value before its text is accepted. Public Domain, CC0 and CC-BY are enabled by default. CC-BY-NC and unknown/missing licenses are rejected. CC-BY-SA is included only with the explicit \`--allow-cc-by-sa\` option; its attribution and share-alike notice is written to \`ATTRIBUTION.txt\`.

Example:

    python lab/asr_stage_c/build_sefaria_domain_corpus.py --output-dir ./licensed_torah_corpus --allow-cc-by-sa

Outputs are \`extra_text.txt\`, \`import_report.json\` and \`ATTRIBUTION.txt\`. The corpus is written to a separate folder, not to Git. The importer prefers identified base editions (Masorah Tanakh, Wikisource Gemara, Lemberg Shulchan Arukh, Torat Emet Mishneh Torah) but only after checking each version's individual license.

Sources:
- Sefaria-Export index and data: https://github.com/Sefaria/Sefaria-Export
- Copyright and data-use guidance: https://developers.sefaria.org/docs/usage-of-our-name-and-logo
- License details for each version: https://help.sefaria.org/hc/en-us/articles/18490043237148-How-to-Find-and-Understand-Licensing-or-Copyright-Information

Do not treat the corpus as human-verified speech labels. It is additional text-only data for the CTC language model; its value must be measured on the same validation and locked-test protocol.


## GigaAM + Gimmel cooperative pilot

The selected models have complementary roles:
- GigaAM-He CTC converts the audio into candidate Hebrew text.
- The CTC prefix beam + transcript-derived character LM searches for a better sequence than greedy decoding.
- The already-selected \`hebrew-gimmel-model\` is then used as a masked-language-model text reranker. For each uncertain word, it compares the ASR token with nearby words drawn only from the Stage-C training-transcript vocabulary and scores them in the sentence context using the exact editor-compatible sum of subword log probabilities.

\`combine_ctc_gimmel_predictions.py\` selects only the CTC beam weight stored in the validation-selected decoder configuration. It verifies the train-manifest SHA-256 before converting the predictions, so a changed vocabulary source or a test-selected CTC configuration is rejected.

Run \`.github/workflows/torah-gigaam-gimmel-cooperation.yml\` to:
1. Evaluate Gimmel after the validation-selected GigaAM CTC beam on validation.
2. Select the Gimmel edit margin on validation only.
3. Apply the unchanged CTC configuration and Gimmel margin once to the same held-out test clips.
4. Compare CTC beam alone with CTC beam + Gimmel using WER and CER.

This is an evaluation of sequential cooperation, not joint neural training. Gimmel never receives audio, and GigaAM weights are not changed. The test clips were already used in earlier pilot diagnostics, so this remains an engineering pilot. Enable neither model for production based on this set alone; require a new, human-verified test set and acceptable improvement in both WER and CER.


## Recovered Stage-C split-integrity preflight

Before comparing a newly authorized Portal source with the previous Stage-C data, verify the integrity of the recovered baseline itself:

    python lab/asr_stage_c/verify_stagec_split_integrity.py --train old-stage-c/splits/train.tsv --validation old-stage-c/splits/val.tsv --test old-stage-c/splits/test.jsonl --import-manifest old-stage-c/portal_gemara.jsonl --audio-root old-stage-c/audio --output old-stage-c/integrity_report.json

The verifier requires all three old split manifests and the complete original import manifest. It maps each split chunk to the import by unique audio basename, checks one-to-one coverage and identity agreement, recomputes the original recording hash, and checks split collisions by recording ID/hash, dataset+source, source-entry ID, original source-audio SHA-256 and exact WAV SHA-256 when audio files are supplied. It fails closed on missing files, duplicated paths, mismatched identities or cross-split collisions. The report includes input manifest hashes.

Recovered artifact integrity was independently verified on 30 December 2026: all 694 import chunks mapped one-to-one to Train 549 / Validation 72 / Test 73; all 694 WAVs were hashed and unique; 434 recording IDs, source-entry IDs and source-audio hashes were present; no cross-split collision was found. Speaker independence is unknown because the original import does not contain speaker IDs. This audit does not approve human labels, underlying source rights, a new blind test, or model quality. The machine-readable result is in `recovered_stagec_integrity_report_2026-12-30.json`.



## Alternative Hebrew audio sources

The source review and current rights/access decisions are tracked in `AUDIO_SOURCE_ALTERNATIVES_2026-12-30.md`. Google FLEURS `he_il` is a public CC-BY-4.0 read-speech candidate (3,242 train / 328 validation / 792 test), but it is not Torah-domain audio and remains pending row acquisition, model-training overlap checks and the human-review gate. Campus IL, KAN and Coursera are not imported because their dataset cards do not establish clear usage rights. YodaLingua is manually gated. The Portal Daf Yomi candidate remains preferred for a domain-specific test.



### FLEURS license caution

Although the FLEURS dataset card declares CC-BY-4.0, FLEURS is built on FLoRes dev/devtest sentence material; the upstream FLoRes-101 source identifies its text corpus as CC-BY-SA-4.0. Treat audio and reference text as separate rights layers. The complete audio/reference pair remains `pending_rights_review`; do not set `rights_confirmed=true`, train on it or publish a derived paired corpus until the applicable terms for the intended use are resolved. No FLEURS rows or audio have been imported. See `AUDIO_SOURCE_ALTERNATIVES_2026-12-30.md`.



### New source leads — rights and provenance are gates

See `AUDIO_SOURCE_ALTERNATIVES_2026-12-30.md` for full evidence. `yaacovgg/shiur-clips-flac` is directly relevant but has no visible license, README/LICENSE or transcript/audio mapping; do not use until the uploader supplies rights and provenance. Knesset panel-hq is general Hebrew (CC-BY-SA-4.0), not Torah-domain, and still requires overlap and human-review checks. YodaLingua-preview has 100 Hebrew clips with 63 speaker IDs, but its labels are ASR-generated and the card's attribution wording conflicts with CC-BY-4.0; it is not gold data. These sources do not unblock the gated Portal Torah corpus.



### `shiur-clips-flac` audit correction

A read-only recheck found a `manifest.csv` with `shiurid,wav_path,text` and a separate 50-ID `test_shiurim.txt`. The sampled WAV basename/index pattern aligns with hosted FLAC filenames, but exact audio identity and full split coverage are not verified. The sample transcript is English-led with Hebrew insertions. Rights and provenance remain unresolved; do not use this corpus. See `SHIUR_CLIPS_CORPUS_AUDIT_2026-12-30.md`.
### Torah text corpora and adjacent ASR leads

New source review is recorded in `TORAH_TEXT_CORPUS_CANDIDATES_2026-12-30.md`. The Bavli source library is gated and still requires per-source rights review; Otzar HaTorah declares CC-BY-4.0 but aggregates multi-author source documents without a verified document-level rights ledger. Its second HF copy is a duplicate mirror. The Torah-reading alignment repository is a code pipeline without a released audio corpus or visible root license. The English Yeshivish `whisper-torah` package is not a Hebrew-script ASR model. None of these changes the fresh Hebrew-shiur audio/test blocker. Do not ingest any of these candidates yet.
### Otzar HaTorah source-rights correction

The upstream `NHLOCAL/The-Digital-Genizah` README expressly limits Apache-2.0 to its code/scripts and says every external text source retains its own copyright/license. It names Gmach Otzar HaTorah as one such source. The Gmach conversion script expects a separate archive directory; no original files or item-level permission ledger were found in the inspected subtree. Do not treat the HF card's aggregate CC-BY-4.0 tag as proof of rights for every document. Keep `NHLOCAL/otzar-hatorah` and its mirror `blocked_pending_original_rights` until authoritative source-level permissions are available.
### Dafyomi.org auxiliary audio lead

Dafyomi.org makes an English Daf Yomi audio archive available for free download and sharing with acknowledgement (Rav Dovid Grossman recordings, 1985–1992; one amud per file). Its public FAQ does not explicitly authorize ML training or model derivatives, and no machine-readable human transcripts were found. Keep `pending_training_permission_and_transcripts`; it is only an auxiliary English/Yeshivish diagnostic candidate and not Hebrew blind-test data.
### Minimum independent recording count for the new blind test

The operational human-review gate now defaults to `--min-test-recordings 20`, in addition to `--min-test-clips 20`. The recording minimum counts unique `recording_hash` groups in Test; splitting one long shiur into many clips does not increase the independent source count. See `HUMAN_REVIEW_TEST_PROTOCOL_2026-12-30.md`.
CI status for the minimum independent-recording gate: [Stage-C run 52845865609](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52845865609) succeeded on the updated WS4 branch (full Stage-C tests and compileall).
### Source-indexed Torah cantillation candidate

See `WIKIMEDIA_TORAH_CANTILLATION_AUDIO_REVIEW_2026-12-30.md`. The Commons category `Torah and Haftarah cantillation by Asael` reports 1,124 file entries; Vayavinu Bamikra index pages map linked recordings to reader, melody, pronunciation and exact verse ranges. Sample file licenses vary, and the index page has its own CC BY-SA 4.0 license. Keep pending per-file licensing and model-derivative review; do not ingest yet. This is a separate Tanakh-cantillation domain, not Gemara shiur speech.
### Completed source-indexed Tanakh cantillation inventory

The expanded metadata-only scan succeeded on [run 52849733739](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849733739): 96 Vayavinu pages, 2,051 audio mapping rows, 1,867 unique mapped file titles, and 2,000 Commons/category assets. It includes weekly parashot, calendar readings, Neviim, Ketuvim, combined parashot and smaller text selections. 1,913 mapping rows lack explicit verse ranges; 52 mapped files lack Commons metadata; 84 duplicate SHA-1 groups contain 108 excess filenames. 13 file pages with CC0/Public Domain notices were individually checked as candidate-only; zero project training approvals have been issued. See the full inventory and per-file shortlist in the two `WIKIMEDIA_TORAH_CANTILLATION_...` reports.
Machine-readable 13-file candidate queue: `WIKIMEDIA_TORAH_CANTILLATION_CANDIDATE_QUEUE_2026-12-30.jsonl`. Not approved for training; each row carries source/license and split-group metadata with all approval flags false.
### Reference-field correction

The Vayavinu template's fifth field is general detail text, not guaranteed verse-range data. The corrected inventory distinguishes explicit spans from chapter labels and notes: 34/2,051 rows contain verse spans (43 spans total); 51 are chapter labels, 11 descriptive boundaries, and 42 other notes. Do not treat all 138 nonempty fields as precise references. See the correction section in `WIKIMEDIA_TORAH_CANTILLATION_INVENTORY_RESULTS_2026-12-30.md`.
### Additional candidate audio tracks

The corrected inventory found 67 CC BY 2.5 assets (67 distinct SHA-1s, 69 mappings across 13 index pages), mostly uploaded by Nevuchadnezzar. Only seven include explicit verse spans, all sequential Bereshit aliyot under one reader label; per-file rights/authorship review remains pending. The Dovi Samuel series adds 10 CC BY-SA 4.0 files with detailed single-/multi-span reference notes, but it is one reader and one reading sequence; share-alike implications remain unresolved. Neither candidate set is approved or sufficient alone for the blind test.


### Meirushuli Bavli/Tosafot candidate inventory — metadata only

A new Commons candidate lane is tracked in `MEIRUSHULI_BAVLI_TOSAFOT_AUDIO_AUDIT_2026-12-31.md`. A manual scan found at least 374 Pesachim Tosafot filename entries across eight uploader-list pages; additional examples from Shabbat, Berakhot and Eruvin were individually surfaced. This is a candidate source for a separate `gemara_reading` / `tosafot_reading` lane, not spontaneous `gemara_shiur` audio. Some Wikisource user subpages have per-passage `תמלול` markers whose titles match Commons audio filenames, but the pages are unreviewed and CC BY-SA 4.0; exact spoken alignment and text rights remain pending.

The reproducible metadata-only crawler is:
- `inventory_meirushuli_commons.py`
- `test_inventory_meirushuli_commons.py`
- workflow `.github/workflows/meirushuli-commons-metadata-inventory.yml`

The crawler enumerates the user's latest-uploaded files via Commons `allimages`, records inexpensive listing metadata and SHA-1 for the full set, and requests individual `extmetadata` only for audio candidates with Tosafot filename markers. It writes:
- `uploader_media_metadata.jsonl`
- `tosafot_audio_candidates.jsonl`
- `inventory_report.json`

This query scope is the latest-version uploader filter, not the user's full historical upload log. Every candidate remains `rights_review_status=pending_manual_per_file_review`, `training_approval=not_approved`, and `audio_payload_downloaded=false`. No audio is downloaded. Do not treat CC0 metadata as blanket project approval or assume that the linked Wikisource CC BY-SA text is covered by the audio license. The metadata artifact and report must be reviewed before designing an audio-level pilot.


**Corrected full metadata run (31 Dec 2026):** [run 52922720369](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52922720369), artifact `18313180025`. The result includes 5,706 latest-version uploader files, 5,300 audio items and 3,457 Tosafot filename candidates. All 3,457 candidate file pages returned CC0 1.0 metadata, author מאירושולי, credit Own work and AttributionRequired=false; no candidate metadata was missing and no duplicate Commons SHA-1 groups were found. Filename tractate hints: Shabbat 1,610, Eruvin 898, Pesachim 618, Berakhot 322 and 9 unparsed/ambiguous. These are Commons metadata statements, not final project approval; no audio was downloaded or trained. The `aiuser` filter is latest-version uploader only, not complete historical contributions. See the Meirushuli audit for full caveats. The earlier run `52921778651` had a title-normalization join bug and is superseded for license analysis.
