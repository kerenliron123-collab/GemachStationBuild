# DictaLM GPU / blind-20 retry status — 2026-12-31

## Current state
**Prepared and locally validated; not yet submitted to Kaggle from this assistant runtime.**

The previous Kaggle version 3 run ended in `ERROR` after approximately 38 minutes. Per the run record, the 20-source authorization manifest, DictaLM environment/dependencies, and all 310 model-weight shards loaded. The first failure was recorded only as `ValueError`; the underlying first source/arm failure was not preserved. The leading explanation is that no source completed both Baseline and Memory arms, after which the old wrapper attempted to open an empty reviewer packet. This remains a hypothesis until the new diagnostics record the first exception classes.

## Corrected private retry notebook
Private notebook: `blind20_retry.ipynb` (prepared from `blind20_tanach_kaggle_diagfix.ipynb`).

Changes included:
- Malformed/non-object JSON from DictaLM becomes a strict-fidelity abstention, not an exception that terminates the whole run.
- Source/arm failures retain exception classes and aggregate counts only; raw prompts, generated responses, source text and source-to-arm mapping are not written to the diagnostic summary.
- A zero-pair run writes `blind-run-summary.json` with status `failed_no_completed_pairs` and exits normally.
- The notebook wrapper now treats that diagnostic-only outcome as a valid run result. It does not assert that encrypted reviewer/mapping files exist when no pair was completed, and it defaults metrics that are absent in the zero-pair summary.
- The normal completed/partial path still requires the encrypted reviewer page, encrypted owner mapping, and owner-only credentials.

## Authorization and data boundaries
- A fresh one-time inference authorization is embedded privately for this retry. The exact same 20 source records, source text, text hashes, source snapshot, attribution, model ID/revision, and strict-fidelity requirements are retained.
- Only authorization metadata/record approval IDs and approval date were renewed for this retry.
- Inference/evaluation only. This manifest does **not** authorize SFT, LoRA, training, product retrieval, or model-weight updates.
- The experiment uses `cuda:0` (one Tesla T4); the second T4 remains unused. The existing T4x2 hardware preflight and base-load smoke are not repeated.

## Local validation completed
- Notebook JSON and nbformat validation passed.
- Embedded notebook code and embedded experiment runner passed Python AST syntax validation.
- The renewed manifest passed the actual runner's source-bound validator: 20 records, all source text hashes, distinct records/books, license/attribution/source-check gates and prohibited-scope flags validated.
- A test with malformed model output returned a safe abstention.
- A simulated all-sources-fail run wrote only the aggregate diagnostic summary, with 20 exception-class counts and no reviewer/mapping artifacts.
- The notebook output gate passed for both `failed_no_completed_pairs` and completed review outcomes.

## Execution blocker
The assistant execution environment has no Kaggle CLI, Kaggle API credentials, or connected Kaggle action. Therefore no new GPU allocation or inference run has been submitted from here. The previous GPU load evidence is not proof that a new retry has started. The private notebook and Kaggle metadata are ready for the existing private kernel `kerenavigdor/blind-20`.

## Next action
From the user's authenticated Windows environment, place `blind20_retry.ipynb` and `kernel-metadata.json` in one folder and run:
```powershell
$KaggleExe = "$HOME\kaggle312\Scripts\kaggle.exe"
& $KaggleExe kernels push -p "$HOME\Downloads\blind20_retry_kaggle"
```
Then inspect the kernel status/logs and retrieve only the aggregate summary or encrypted review artifacts. Do not publish the notebook, manifest, plaintext sources, prompts, model outputs, mapping, or passphrases.


## Packaging and final pre-submit checks — 2026-12-31
- Corrected the Kaggle package layout: `blind20_retry.ipynb` and `kernel-metadata.json` now exist together in the same local directory `/mnt/data/blind20_retry_kaggle/`; `code_file` resolves to the notebook filename.
- Metadata verified: private kernel `kerenavigdor/blind-20`, notebook, Python, GPU enabled, internet enabled.
- Notebook JSON/nbformat and embedded Python AST checks passed; the compressed runner embedded in the notebook also passes AST parsing.
- The embedded manifest SHA-256 equals the notebook's pinned expected value. It contains 20 distinct source records.
- Compared with the prior private notebook: all 20 source IDs and all source texts, approved text, source text hashes, XML hashes, source archive/index hashes, references, editions, licenses, attribution, source checks, and training/model-weight permission flags are unchanged. Only per-record approval IDs and approval dates changed to correspond with the retry authorization metadata.
- No Kaggle CLI, Kaggle credentials/configuration, or Kaggle-connected execution action is available in this assistant runtime. The notebook has **not** been pushed and no second GPU inference run has started.
- The Kaggle push must be submitted from the user's authenticated Windows environment, with both package files in the same directory. The private notebook must remain private and must not be committed to GitHub.
