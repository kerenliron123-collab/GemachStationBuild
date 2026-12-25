# Torah / Gemara ASR — next-phase research memo

**Prepared:** 2026-12-23  
**Scope:** Research-only planning for the isolated `torah-lab-stage-c` branch. This memo does not alter model weights, production files, or the selected model stack.

## Fixed project constraints

- Acoustic recognizer: selected GigaAM-He CTC checkpoint.
- Text candidate reranker: selected `hebrew-gimmel-model`.
- Existing VAD and post-processing layers remain unchanged.
- No production editor or `main` branch changes.
- Text corpora are for the requested Torah, Gemara and Shulchan Aruch domains, subject to source attribution and rights checks.
- A model-training claim requires a saved checkpoint and a paired before/after evaluation on identical, held-out recordings.

## Findings that matter for this implementation

### 1. GigaAM's current CTC decoding leaves a meaningful language-model opportunity

The pinned upstream implementation in `gigaam/decoding.py` exposes `CTCGreedyDecoding`: it applies framewise `argmax`, removes blanks and repeated labels, and decodes the resulting token sequence. The CTC head produces per-frame log probabilities. This means the current recognizer can be evaluated with a second decoding route without replacing or retraining the acoustic model.

**Recommended experiment:** add an isolated CTC prefix-beam decoder that consumes the same frame log probabilities. Add two optional scoring variants:

1. Shallow fusion: acoustic CTC score plus a weighted target-domain language-model score.
2. Density-ratio adaptation (DRA): target-domain LM score minus a weighted background-LM score, alongside the acoustic score.

Build the target LM only from approved Torah/Gemara/Shulchan Aruch text and audited training transcripts. Keep text normalisation, word-boundary handling and final-form letters explicit. Keep the language-model component replaceable so a failed experiment can be disabled without touching GigaAM or the editor.

The direct CTC text-only adaptation reference is Takagi et al., Interspeech 2024, DOI [10.21437/Interspeech.2024-2222](https://doi.org/10.21437/Interspeech.2024-2222). It adapts CTC decoding with a beam-search/DRA method using unpaired target-domain text. A related 2025 study combines target-domain text adaptation with additional target-domain self-supervised speech pretraining; its wav2vec 2.0/XLS-R recipe is not a drop-in for GigaAM, but supports the broader finding that acoustic and linguistic adaptation can be complementary: [Speech Communication 174 (2025), 103303](https://doi.org/10.1016/j.specom.2025.103303).

A newer CTC implementation worth a bounded compatibility check is [FlexCTC (arXiv:2508.07315)](https://arxiv.org/abs/2508.07315), accepted to ASRU 2025. It describes GPU beam decoding, n-gram fusion and phrase-level boosting. Treat it as an optional acceleration/reference implementation, not a required dependency; the current pilot is CPU-based and compatibility with GigaAM's character vocabulary must be proven first.

### 2. More data is useful only when its domain and labels are appropriate

A 2025 low-resource ASR overview reports that pretraining followed by in-domain fine-tuning is more useful than merely adding unrelated-domain data, and that larger/deeper models are not automatically efficient in low-resource settings: [Speech Communication 167 (2025), 103151](https://doi.org/10.1016/j.specom.2024.103151).

A peer-reviewed Hebrew ASR study used 314.2 hours of annotated Hebrew speech and introduced a dedicated evaluation set; it reports up to 29% error-rate reduction against the compared Whisper systems. This is evidence for the value of careful data collection and evaluation in Hebrew, not a prediction of the gain achievable on Gemara: [Marmor et al., Interspeech 2025](https://doi.org/10.21437/Interspeech.2025-460).

The current Stage-C import has 2.2526 hours across 694 clips from 434 source recordings, with recording-disjoint partitions. The source's `golden` flag and automated timestamp checks are useful filters, but the manifest still says `labels_verified_by_operator=false`. Golden metadata is not equivalent to a human hearing every clip and verifying every word. Speaker IDs are also absent, so the current split does not prove speaker-disjoint evaluation.

**Recommended data gate before a larger training round:**

- Human-audit every clip in the existing held-out test split before using it as a quality reference, and audit a stratified sample of train/validation clips. Record corrections and reviewer identity/date separately from the original source transcript.
- Build a *new* untouched test set from independent recordings, preferably with speaker IDs, different sessions and multiple lecturers. Do not reuse a test partition after tuning decoding thresholds or text correction on it.
- Preserve source recording IDs, speaker IDs, source timestamps, rights/license provenance and exact transcript versions.
- Reject any external audio whose rights for model training and redistribution cannot be established. A dataset-card license does not automatically prove that every underlying recording has been cleared for the intended use.
- Avoid possible overlap with data already used to train the selected Hebrew checkpoint. Keep known pretraining-source exclusions and document every new source.

### 3. Pseudo-labeling must be incremental and filtered

Interspeech 2025 work on ASR data selection uses multiple filters, including predicted WER, CER-based analysis and entity-aware checks, to select high-quality pseudo-labelled segments; it reports similar results with a small filtered portion of a much larger pseudo-labelled pool: [Rangappa et al., arXiv:2506.03681](https://arxiv.org/abs/2506.03681). A companion study finds incremental re-labelling and multi-model consensus preferable to adding a large noisy pseudo-labelled pool in one step: [Carofilis et al., arXiv:2506.04981](https://arxiv.org/abs/2506.04981).

**Adaptation to this project:** only consider authorized, previously unused recordings. Generate candidate transcripts with the original and adapted GigaAM checkpoints; use agreement, token/frame confidence and stability under mild audio perturbations as filters. Because two versions of the same recognizer are correlated, agreement is a screening signal, not proof of correctness. Human-audit a stratified sample and all high-impact/low-confidence disagreements before including pseudo-labels. Add accepted segments in small rounds, re-decode after each round, and retain a fixed independent test set.

### 4. Evaluation must account for recording dependence and text normalization

WER and CER should be reported together, with substitutions/deletions/insertions and a per-recording breakdown. Do not approve a correction method solely because WER improves if CER worsens materially; the existing Gimmel pilot already demonstrates why both measures matter.

Use paired blockwise bootstrap over recording groups (or speakers when speaker IDs are available) to estimate a confidence interval for the change in WER/CER. Resampling individual clips as if independent can understate uncertainty when several clips originate from the same recording or speaker. See Liu and Peng, Interspeech 2020, [Statistical Testing on ASR Performance via Blockwise Bootstrap](https://ai.meta.com/research/publications/statistical-testing-on-asr-performance-via-blockwise-bootstrap/). The earlier bootstrap method for ASR comparisons is described in [Kemp and Waibel, ICASSP 2004, DOI 10.1109/ICASSP.2004.1326009](https://doi.org/10.1109/ICASSP.2004.1326009).

Keep two scoring views:
- **Strict text view:** preserve the intended spelling distinctions and report CER and WER.
- **Declared normalized view:** apply a published, fixed normalization policy only (for example, punctuation/spacing rules). Never silently normalize away a real lexical difference.

The current 73-clip pilot test has already been inspected during earlier diagnostics. Its numbers are useful for development, but the next confirmatory claim should use a new independently sourced and manually verified test set.

## Proposed execution order

### Stage D — finish and audit the acoustic pilot
1. Archive the current training log, selected checkpoint and paired base/adapted report.
2. Verify both WER and CER on identical test IDs; inspect changes by recording group and domain.
3. If either metric regresses, do not deploy the checkpoint. Keep it as an experiment and analyse validation curves and error types.
4. Human-audit the old test labels and commission a new independent test set before a final improvement claim.

### Stage E — text-only CTC decoding experiment
1. Export frame log probabilities from the same GigaAM checkpoint; do not change its weights.
2. Implement greedy (existing control), CTC prefix beam without LM, CTC beam + Torah/Gemara/Shulchan-Aruch character/word n-gram LM, and DRA with a background LM.
3. Tune beam width, LM weight, insertion bonus and DRA weight on validation only.
4. Score WER, CER, insertion/deletion/substitution counts, term accuracy and decoding latency. Compare against the existing Gimmel layer as a separate variant.
5. Only keep a decoder variant if it improves validation and later confirms on the new locked test without unacceptable CER regression.

### Stage F — controlled data expansion
1. Locate additional authorized recordings with known source and speaker/recording IDs.
2. Run VAD/segmentation and preserve source timestamps.
3. Create candidate transcripts, apply conservative confidence/consistency filters and human-audit a sample.
4. Add only approved segments in small rounds; retrain from a saved checkpoint and evaluate each round on the same validation set.
5. Do not merge pseudo-labels into the locked test set.

### Stage G — robust training and deployment gate
1. Compare the current full-encoder recipe with a conservative partial-unfreeze recipe, keeping seeds, train/validation data and total step budget controlled.
2. Keep SpecAugment as a separately logged setting; test any additional speed/noise augmentation as a one-variable ablation, not as an untracked bundle of changes.
3. Repeat with more than one seed if compute allows; consider weight averaging/model merging only after individual runs are measured.
4. Require an independent, manually verified test, recording-level confidence intervals, and no meaningful loss in CER before considering deployment.
5. Keep production model files untouched until an explicit, evidence-based acceptance step.

## Research references

- Takagi et al. (2024), CTC text-only adaptation using DRA and beam search. [DOI](https://doi.org/10.21437/Interspeech.2024-2222).
- Marmor et al. (2025), Hebrew ASR corpus and evaluation methodology. [DOI](https://doi.org/10.21437/Interspeech.2025-460).
- Rangappa et al. (2025), pseudo-label filtering for domain adaptation. [arXiv](https://arxiv.org/abs/2506.03681).
- Carofilis et al. (2025), incremental semi-supervised ASR and consensus filtering. [arXiv](https://arxiv.org/abs/2506.04981).
- Grigoryan et al. (2025), FlexCTC beam decoding and contextual scoring. [arXiv](https://arxiv.org/abs/2508.07315).
- Liu & Peng (2020), blockwise bootstrap for correlated ASR utterances. [Meta Research](https://ai.meta.com/research/publications/statistical-testing-on-asr-performance-via-blockwise-bootstrap/).
- Speech Communication (2025), high-resource ASR methods evaluated in low-resource environments. [DOI](https://doi.org/10.1016/j.specom.2024.103151).
- Speech Communication (2025), domain adaptation using non-parallel target-domain data. [DOI](https://doi.org/10.1016/j.specom.2025.103303).

---
This is a research plan, not evidence that these next-stage experiments have been run or that any model improvement has been achieved.


## Confirmed CTC prefix-beam pilot (2026-12-23)

Run \`51314317007\` completed successfully. The selected setup was beam width 16, token top-k 24, character 4-gram alpha 0.1 and LM weight 0.3, selected on validation only.

Validation (72 clips / 43 recording groups): greedy WER/CER 59.9375% / 21.6191%; beam with LM weight 0.3 WER/CER 50.6250% / 19.5914%. The adjacent tested weight 0.4 was worse, so 0.3 was locked.

Locked test (73 clips / 43 recording groups): adapted acoustic greedy WER/CER 58.2295% / 21.5056% (888 word errors, 1,317 character errors); beam + LM 0.3 WER/CER 49.1148% / 19.6604% (749 word errors, 1,204 character errors). Thus the decoder-only layer reduced errors by 139 words and 113 characters on the same test clips without changing acoustic weights.

This remains a development pilot: the test clips had already been inspected in earlier diagnostics, and the source transcripts are not fully human-audited. Confirmatory claims require new, independent, manually checked recordings.

## Canonical text corpus licensing plan

The Sefaria export index is updated monthly and its documentation states that every text version has a separate license field. The importer now limits its selection to Hebrew primary-text paths and checks the actual JSON license on every accepted edition. Public Domain, CC0 and CC-BY are the default allowlist. CC-BY-NC and unknown licenses are excluded. CC-BY-SA Gemara sources require an explicit importer flag and are attributed, with share-alike obligations noted in the output manifest.

The Sefaria library identifies a public-domain Lemberg edition of Shulchan Arukh and a public-domain Torat Emet Hebrew Mishneh Torah edition; the Hebrew Wikisource Talmud Bavli version is listed as CC-BY-SA, while the William Davidson edition is CC-BY-NC and is excluded by default. Mechon Mamre explicitly restricts its site's digital files to private study/teaching and requires written permission for other uses, so those files are not used by this importer.


---

## 2026-12-23 — verified pilot results and safety gates

This section records completed GitHub Actions experiments on `torah-lab-stage-c`.
They do not modify the production editor or `main`.

### 1. Acoustic fine-tuning did occur

Workflow: `Fine-tune selected GigaAM-He on Gemara audio (CPU pilot)`
Run: `51302813354`
Artifact: `gemara-gigaam-he-cpu-finetune-pilot` (artifact ID `17653637235`).

- The selected GigaAM-He checkpoint was fine-tuned for 80 optimizer steps.
- Training used the recording-disjoint Stage-C split: 549 training chunks, 72 validation clips, and 73 locked-test clips; the training split contains about 1.785 hours of audio.
- A new checkpoint was saved: `gigaam-gigaam-he-twostage.ckpt-epoch=01-step=000080-val_wer=0.5994.ckpt`.
- Paired locked-test comparison, acoustic model only:
  - Original checkpoint: WER 79.6721%, CER (no spaces) 32.7237%; 1,215 word errors and 2,004 character errors.
  - Fine-tuned checkpoint: WER 58.2295%, CER (no spaces) 21.5056%; 888 word errors and 1,317 character errors.
  - Difference: 327 fewer word errors and 687 fewer character errors on the 73 clips.
- This is a bounded pilot, not a deployment approval. The recordings are source-disjoint, but the held-out transcripts were not all independently re-audited by a human and the small set has already been inspected.

### 2. Canonical Torah text improved CTC decoding

Workflow: `Torah CTC beam with expanded canonical text corpus`
Run: `51326550071`
Artifact: `torah-ctc-expanded-corpus-pilot` (artifact ID `17659814753`).

The licensed Sefaria-Export corpus contains 207 selected works and 145,588 text segments (about 4.41 million whitespace-delimited words and 26.27 million characters):
- Tanakh: 39 works, 22,892 segments.
- Gemara Bavli: 37 works, 81,303 segments.
- Gemara Yerushalmi: 39 works, 12,239 segments.
- Rambam: 88 works, 15,603 segments.
- Shulchan Aruch: 4 works, 13,551 segments.

The importer selected 39 CC-BY works, 160 CC-BY-SA works, and 8 Public Domain works. Non-primary/non-Hebrew candidates and license-rejected candidates were excluded. The artifact includes a detailed attribution file and a SHA-256 of the exact text file. Keep the attribution file with any redistribution. CC-BY-SA material remains subject to its share-alike terms.

The same 73 test clips / 43 recording groups were decoded using the same fine-tuned acoustic checkpoint:
- Greedy acoustic output: WER 58.2295%, CER 21.5056%.
- CTC beam with transcript-only LM (549 training sentences): WER 49.1148%, CER 19.6277%.
- CTC beam with canonical text corpus (145,588 sentences; selected LM weight 0.4): WER 47.4754%, CER 18.7622%.
- Compared with transcript-only beam decoding, the canonical text corpus produced 25 fewer word errors and 53 fewer character errors.

This is a decoder/language-model improvement, not another acoustic-weight update. The exact corpus hash is `66cb2cba10cc3363aba6d3c6257f24b20c3593a10a84f3ad5392a8c49a555d11`; validation selected the decoder configuration, and the same locked configuration was used on the test split.

### 3. Gimmel requires a fail-closed validation gate

The previous GigaAM CTC beam + Gimmel experiment used the transcript-only beam output:
- On validation, the WER-selected margin 4.0 slightly improved WER (50.625% to 50.25%) but worsened CER (19.5914% to 20.9026%).
- On the locked test, WER worsened from 49.1148% to 49.7049%, and CER worsened from 19.6604% to 21.5219%.

Accordingly, `select_gimmel_margin.py` now enables Gimmel only when a margin is non-regressing on BOTH validation WER and CER. If no margin qualifies, the workflow records a bypass and preserves the CTC output. This is tested by `test_gimmel_gate.py`; the complete Stage-C suite passed 41 tests in run `51330983075`.

The CTC-to-Gimmel adapter now verifies both the training-manifest hash and, when present, the exact external-corpus hash. This prevents a Gimmel comparison from silently using a different text corpus than the one used to select the CTC decoder.

### 4. Current experiment and next acceptance criteria

The cooperation workflow is being rerun against the canonical-text CTC artifact (run `51326550071`) with the new dual-metric gate. Do not treat its result as complete until its workflow report is inspected.

Next work should prioritise:
1. Inspect the canonical-CTC + Gimmel paired result; retain bypass unless both validation metrics pass.
2. Build a larger, independently audited Gemara/Torah audio evaluation set with source- and speaker-disjoint partitions. Separate reading, shiur, and other speech styles; do not mix them without reporting per-domain metrics.
3. Run a longer acoustic fine-tuning experiment only after transcript audits, source-overlap checks against the pretrained model, and validation selection are documented. Compare original and adapted checkpoints on a new, untouched test set.
4. Keep decoder, acoustic checkpoint, and Gimmel corrections as separately measurable layers. Report WER and CER together, with per-recording and per-domain breakdowns.

No production editor files, selected-model identity, or `main` branch were changed by these experiments.


---

## 2026-12-23 — parallel sentence construction and approved-variant memory

A separate research package was added under `lab/sentence_learning/`. It is isolated from the production editor and from the acoustic ASR pipeline.

### Purpose and model roles

- **Generator:** DICTA's Hebrew-focused `DictaLM-3.0-1.7B-Instruct` is the default candidate generator. A local GGUF build can be served through llama.cpp using an OpenAI-compatible localhost endpoint. The original DICTA model card describes a Hebrew/English 1.7B instruction model and Apache 2.0 license.
- **Optional second reviewer:** a separately configured chat model can inspect each candidate against the supplied source for additions, omissions, or changes to important terms. If the same model is used for both roles, the result is explicitly marked as self-review, not independent verification.
- **Existing Gimmel:** optional masked pseudo-likelihood score for sentence fluency. This score is not a semantic verifier and cannot approve any candidate.
- **Human approval:** every proposed version begins in `pending`. Only a human decision moves it to `approved` or `rejected`.
- **Persistent memory:** an SQLite store retains all versions for the same source and context. New variants do not overwrite previous ones. Previously approved variants from the exact same source group may be supplied as phrasing examples, not as additional facts.
- **Future learning data:** only approved variants are exported to JSONL. This forms a curated dataset for a separately evaluated fine-tuning experiment; it does not change model weights by itself.

### Methods transferred into the editor workflow

The module applies the following repeatable steps:
1. Keep a stable source identity and record the domain/reference/context.
2. Generate several constrained candidates instead of taking the first answer.
3. Run a separate critique pass and record explicit risk flags.
4. Add optional Gimmel fluency scores as a distinct signal.
5. Require a human decision and record who made it and why.
6. Preserve all approved alternatives and their versions.
7. Export a reproducible approved-only dataset for later training/evaluation.

The generator prompt forbids introducing new facts, conclusions, citations, or completing missing material. It only rewrites user-supplied text. Model review remains advisory; it is not proof that meaning was preserved.

### Validation status

- Sentence-memory / approval test workflow passed 10 unit tests, including separate-reviewer metadata.
- The tests cover stable source identity, candidate de-duplication, pending-by-default behavior, human approval and rejection, non-overwrite version memory, approved-only export, and remote-endpoint opt-in.
- A separate GitHub Actions smoke workflow was added to download a quantized DICTA Instruct model, run it locally with llama.cpp, generate candidate sentences, run the review pass, and confirm that candidates are saved as pending. Its result must be checked before claiming the real model integration passed.

### Latest canonical-CTC + Gimmel cooperation result

Run `51331513253` completed successfully using the expanded canonical Torah text corpus. On validation, CTC beam alone scored WER 49.75% and CER 19.04%. The Gimmel margin 4.0 improved validation WER to 48.875% but worsened CER to 20.38%; every other tested margin worsened both metrics. The new safety gate correctly disabled Gimmel and preserved the original CTC output for the test split. This is why Gimmel remains optional fluency/correction assistance, not a final arbiter of sentence meaning.

No production editor files, selected-model identity, acoustic weights, or the `main` branch were changed by the sentence-learning experiment.


## סדר עדיפויות מחייב להמשך העבודה — 2026-12-23

הסדר נקבע לפי בקשת בעל התוכנה, והוא גובר על סדר הנושאים הטכני הקודם:

### עדיפות 1 — הוכחת למידה מצטברת במעבדה
1. להריץ סבב יצירה על מקור מזוהה.
2. להציג את החלופות לביקורת מודל נוספת ולאישור אנושי.
3. לשמור גרסאות מאושרות בזיכרון, ללא דריסת גרסאות קודמות.
4. להריץ סבב חוזר על אותו מקור, ולוודא שהמודל מקבל את הדוגמאות שאושרו.
5. להשוות מול מסלול בסיס ללא זיכרון בעזרת הערכה עיוורת ומדדים קבועים.
6. לדווח בנפרד על הוכחת זרימת הזיכרון, איכות הניסוח, ושינוי משקולות מודל. אלה שלוש טענות שונות.

### עדיפות 2 — שילוב בעורך
רק לאחר שיש ראיה איכותית ללמידה מצטברת, לשלב את המעבדה בממשק העורך, עם אזורי תורה, גמרא ושולחן ערוך, מקור/הפניה, גרסאות, תיעוד אישורים והפרדה בין מקורות.

### עדיפות 3 — בדיקת מוצר מלאה
לבצע בדיקות רגרסיה, דיוק, יציבות, ביצועים, שמירה ושחזור נתונים, ונוחות שימוש. אין לשחרר גרסה לפני מעבר שערי הקבלה.

חיבור הממשק אינו יעד השלב הראשון. בשלב הראשון אין שינוי ב-`main` או בקובצי הייצור.
