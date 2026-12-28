# DictaLM environment preflight — 27 December 2026

## Purpose

This preflight checks whether a machine is ready for the guarded DictaLM LoRA-SFT path **before any model weight tensors are downloaded**. It does not create a training dataset, start training, or alter weights.

## Checks performed

1. Python package presence and exact installed versions for `torch`, `transformers`, `datasets`, `peft`, `trl`, `accelerate`, `safetensors`, and `huggingface-hub`.
2. Runtime API compatibility for the specific TRL `SFTConfig` and `SFTTrainer` constructor arguments used by this trainer.
3. CUDA availability, active device, compute capability, CUDA build, BF16 support, total VRAM, and **currently free VRAM**. The minimum free VRAM defaults to 8 GiB and can be changed explicitly.
4. Writable output location and available disk space. The report is written atomically to `environment-preflight.json`.
5. Optional resolution of the Hugging Face model repository to an immutable 40-character commit SHA.
6. When `--inspect-model` is enabled, the exact pinned model config and tokenizer are loaded with `trust_remote_code=False`. The check confirms a causal-LM config, declared architecture, tokenizer chat template, and config revision. It downloads configuration/tokenizer files only; it does **not** load model weight tensors.

## Note for Dell Latitude E7470

Published E7470 configurations generally use integrated Intel HD graphics (commonly HD Graphics 520; some Dell documentation lists an Intel HD UMA controller). The local probe now reports Windows display adapters, CPU model, and installed RAM through Windows CIM, in addition to NVIDIA SMI. It distinguishes these states:

- An Intel integrated adapter is successfully detected as a display device.
- It is **not** reported as a CUDA-capable GPU for this LoRA trainer.
- In an E7470 configuration with Intel graphics only, the hardware-only check should therefore report the graphics adapter but block CUDA training readiness. That is expected, not a broken installation.

The E7470 exact CPU, RAM and installed display driver are read from the individual Windows machine, not inferred from the model name. See Dell's [E7470 Owner's Manual](https://dl.dell.com/topicspdf/latitude-e7470-ultrabook_Owners-Manual_en-us.pdf) and model-specific E7470 graphics reports for the configuration variation.

## Run a local hardware-only probe on Windows

No training packages are required for this first check. From the repository root, open PowerShell and run:

```powershell
powershell -ExecutionPolicy Bypass -File .\\lab\\sentence_learning\\run_dictalm_hardware_probe.ps1
```

The launcher searches for `nvidia-smi` on `PATH` and in the standard Windows NVIDIA NVSMI folder. It records the NVIDIA device name, driver version, compute capability, total VRAM, and free VRAM. It also checks CUDA through PyTorch when PyTorch is already installed; missing PyTorch does not prevent the NVIDIA hardware-only probe from reporting the card.

The JSON report is written to:

`artifacts\\dictalm-hardware-preflight\\environment-preflight.json`

The hardware-only command returns success only when it detects an NVIDIA/CUDA GPU with at least the requested free VRAM (8 GiB by default). This is a hardware check only; `ready_for_training` intentionally remains false because it does not validate training packages, model metadata, rights approval, dataset readiness, or the blind quality gate. It never downloads model weights or starts training.

## Run the environment-only check

From the repository root:

```bash
python lab/sentence_learning/dictalm_environment_preflight.py \
  --output-dir artifacts/dictalm-preflight \
  --require-cuda \
  --resolve-model-revision \
  --require-model-revision \
  --inspect-model \
  --min-free-vram-gb 8
```

The command returns exit code 0 only when the required dependencies, API contract, pinned model metadata, CUDA device, free VRAM threshold, and output storage checks pass. It saves the full report at:

`artifacts/dictalm-preflight/environment-preflight.json`

The report records the immutable model revision and all installed package versions. For a fully repeatable later run, use the recorded SHA with `--model-revision <40-character-sha>` instead of resolving the moving default branch again.

A CPU-only CI runner is expected to report that the environment is not training-ready. The unit tests mock hardware and library metadata to test pass/fail behavior without requiring an actual GPU.

## Integration with the trainer

`train_dictalm_lora.py` now runs the same checks before loading model weights. Actual execution requires either:

- `--model-revision <40-character-commit-sha>`, or
- `--resolve-model-revision`, which resolves the current model commit once and then loads tokenizer and model from that exact SHA.

The trainer passes the same revision to both `AutoTokenizer.from_pretrained` and `AutoModelForCausalLM.from_pretrained`, checks the loaded config revision, confirms that the tokenizer has a chat template, checks the required LoRA module names before moving the base model to CUDA, and rechecks free VRAM immediately before loading onto the GPU.

Training state and final report JSON are written atomically. The training report records the model revision, base-model revision, environment-report path, dataset fingerprints, split seed, GPU identity, total/free VRAM, precision, optimizer steps, and train/validation metrics.

## Safety and quality gates remain unchanged

- All 14 active source records remain pending separate training authorization.
- Existing exact-text preservation approvals are not promoted to training permission.
- No SFT dataset is currently eligible or created.
- Training still requires the existing positive blind-quality gate with at least 20 paired sources and a positive lower 95% confidence bound.
- The blind test partition remains unopened by the training pipeline; only manifest metadata and file presence are checked during preflight.
- No model weights have been downloaded by this preflight, no LoRA training has run, and no base or adapter weights have been changed.

## Files

- `dictalm_environment_preflight.py` — reusable environment and GPU diagnostic.
- `test_dictalm_environment_preflight.py` — mocked tests for dependency, GPU, revision, metadata, and storage gate behavior.
- `train_dictalm_lora.py` — pinned-revision and preflight integration, atomic run-state/report output.
- `test_train_dictalm_lora.py` — trainer guards and atomic report tests.

CI validation for this change is recorded in the project progress report after the workflow completes.


## CI validation

- [Latest GitHub Actions run 52079749612](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52079749612) completed successfully: 243 Python tests and 17 Node tests.
- The tests directly verify that config and tokenizer fetches use the same immutable SHA, reject a missing chat template, and do not load weight tensors. Other environment tests use mocked CUDA/library metadata to exercise pass/fail logic.
- The CI runner does not provide the physical GPU required for a real hardware preflight; no physical-GPU availability claim is made.
- An earlier attempt exposed three incorrect mock patch targets; the mocks were corrected and the final CI run above passed.

A physical-GPU preflight remains to be run on the intended training host. The command above checks the device and pinned model artifacts without downloading model weight tensors.


## אימות חומרה בפועל — Dell Latitude E7470 — 27 בדצמבר 2026

התקבל פלט ישיר ממחשב היעד באמצעות Windows PowerShell / CIM:

- דגם: Dell Latitude E7470.
- CPU: Intel Core i5-6300U @ 2.40GHz.
- RAM מותקן: 7.89 GiB (כ-8GB).
- מתאם תצוגה יחיד שדווח: Intel HD Graphics 520; מנהל התקן 30.0.101.1338.
- NVIDIA: לא זוהה (NVIDIA_Detected=false).

פירוש מעשי:
- זו בדיקת חומרה מקומית מאומתת של מחשב היעד, לא סימולציה ולא mock.
- Intel HD Graphics 520 הוא מתאם משולב ואינו CUDA GPU. הערך AdapterRAM=1073741824 שמופיע ב-Windows CIM אינו מוכיח שקיימת למתאם VRAM ייעודית של 1 GiB; אין לפרש אותו כזיכרון NVIDIA.
- לכן מסלול DictaLM LoRA הנוכחי, שדורש CUDA ולפחות 8 GiB VRAM פנויים, חסום להרצה מקומית במחשב זה.
- עם 8GB RAM ומעבד i5-6300U, אימון מודל 1.7B על CPU אינו מסלול מעשי/נתמך בתצורה הנוכחית. אין לעקוף את שערי ה-preflight או להציג הרצת CPU כאילו היא תחליף שקול.
- המסלול המעשי לאימון עצמו הוא סביבת GPU מרוחקת/שרת עם CUDA ו-VRAM מספק, בעוד שמחשב זה יכול לשמש להכנת נתונים, בדיקות קוד וניהול הפרויקט.
- לא הופעל אימון, לא הורדו משקולות ולא שונו משקולות בעקבות הבדיקה.

הבדיקה הזו סוגרת את אי-הוודאות לגבי חומרת מחשב היעד; היא אינה משנה את חסם ההרשאות (14/14 מקורות עדיין דורשים אישור אימון נפרד) או את שער האיכות העיוור.


## אימות פיזי במחשב היעד — 27 בדצמבר 2026

התקבל פלט PowerShell ישיר מ-Dell Latitude E7470: Intel Core i5-6300U @ 2.40GHz, RAM מותקן 7.89GB, Intel HD Graphics 520 (Driver 30.0.101.1338), ו-NVIDIA_Detected=false.

המחשב זוהה בהצלחה, אך אינו CUDA-capable ואינו מתאים להרצת מסלול LoRA-SFT הנוכחי, הדורש לפחות 8 GiB VRAM פנויים. ערך AdapterRAM=1GB שמופיע ב-Windows CIM הוא דיווח זיכרון מתאם/מערכת ואינו הוכחה ל-VRAM ייעודית או ל-CUDA. אין לבצע אימון CPU במחשב זה; יש להשתמש בו להכנת קורפוס ובדיקות, ולהעביר אימון עתידי למארח GPU מתאים.

הבדיקה הפיזית הושלמה; אין צורך בהרצה נוספת של hardware probe על E7470 אלא אם החומרה משתנה. לא הורדו משקולות, לא נוצר dataset ולא הופעל אימון.


## אימות סביבת תוכנה בפועל — 28 בדצמבר 2026

נוסף workflow ייעודי להתקנה ולבדיקת תאימות של סביבת DictaLM: [run 52378430635](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52378430635).

### מה עבר
- התקנת PyTorch CPU לצורך בדיקות תוכנה בלבד.
- התקנת stack האימון: Transformers 5.27.1, Datasets 5.2.0, PEFT 0.22.0, TRL 1.20.0, Accelerate 1.16.0, Safetensors 0.8.0, SentencePiece 0.2.1 ו-Hugging Face Hub 2.8.0.
- `pip check` הסתיים ב-"No broken requirements found".

### מה נכשל ומה לא נבדק
- בדיקת חתימת API מצאה `trl_SFTConfig_missing_parameters:warmup_ratio`.
- המאמן עדיין משתמש ב-`warmup_ratio=0.05`, והפרמטר אינו מופיע בחתימת `SFTConfig` של ה-stack שהותקן.
- ה-workflow עצר בבדיקת החוזה לפני בדיקת revision של DictaLM, config/tokenizer/chat template והקמת Trainer smoke.
- לא נטענו משקולות DictaLM, לא נקרא `trainer.train()`, לא התחיל אימון ולא השתנו משקולות.

### הפעולה הבאה
לבדוק את ממשק `SFTConfig` בגרסאות הנעולות ולבחור הגדרת warmup נתמכת, לעדכן את המאמן ואת בדיקות היחידה, ולהריץ מחדש את workflow. רק אחרי הצלחה יש לנעול revision ולבדוק config/tokenizer; סביבת GPU אמיתית תיבדק בנפרד. אין להסיר או להחליש את שער התאימות.


## תיקון תאימות TRL warmup — 28 בדצמבר 2026
- נבדקה חתימת `SFTConfig` של TRL 1.20.0 מול התיעוד לגרסה זו: השדה הנתמך הוא `warmup_steps`, לא `warmup_ratio`.
- בגרסת Transformers הנעולה, ערך `warmup_steps` מסוג float בתחום `[0,1)` מתפרש כיחס מתוך כלל צעדי האימון. לכן `warmup_steps=0.05` משמר את warmup של 5% שתוכנן; אין כאן שינוי בהיפר־פרמטר עצמו.
- המאמן, בדיקת API וה-smoke test הקטן עודכנו לשדה הנתמך. בדיקת היחידה מוודאת שהחוזה דורש `warmup_steps` ולא `warmup_ratio`; ה-smoke מאמת גם שהערך נשאר 0.05.
- השינוי מחכה לאימות CI. אין לסמן את סביבת התוכנה כמוכנה עד שהתקנת החבילות, בדיקת חתימת API, בדיקת metadata/tokenizer ויצירת SFTTrainer זעיר יעברו.
- לא בוצע אימון, לא נטענו משקולות DictaLM ולא השתנו משקולות. שער איכות עיוור ואישור הרצת הפרויקט נותרים סגורים.


## תוצאת CI מאומתת — מעבר שער סביבת התוכנה (28.12.2026)
- [DictaLM training software and model metadata preflight — run 52380499716](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52380499716) הסתיים SUCCESS.
- התקנת החבילות ו-`pip check` עברו. גרסאות: PyTorch ‏2.16.0+cpu, Transformers ‏5.27.1, Datasets ‏5.2.0, PEFT ‏0.22.0, TRL ‏1.20.0, Accelerate ‏1.16.0, Safetensors ‏0.8.0, Hugging Face Hub ‏2.8.0.
- נבדק snapshot קבוע של DictaLM: revision `5add44d6941d6ffb9eb6cc6b516f9fb4fd472494`; model type ‏`qwen3`; tokenizer class ‏`Qwen2Tokenizer`; chat-template SHA-256 ‏`00d3026f698ff7f844f9b489b1491b5423ed872b2e5bd7e68b0596c53f7ed784`.
- ה-smoke test יצר בהצלחה `SFTConfig`, ‏`LoraConfig` ו-`SFTTrainer` על מודל GPT-2 זעיר אקראי; אומת שכל הפרמטרים trainable הם LoRA בלבד והמודל הבסיסי קפוא.
- warmup אומת כ-`warmup_steps=0.05` (5% מכלל הצעדים). לא נקרא `trainer.train()`, לא נטענו משקולות DictaLM, ולא השתנו משקולות.
- ארטיפקט דוח+נעילת חבילות: [18086405629](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52380499716/artifacts/18086405629), ‏2,272 bytes, digest ‏`sha256:79098df340e1d53c2e2161c7f391878cb3f2e8a246515932d79443dbd9506f57`.
- תוצאת שער: `software_environment_ready=true`; ‏`gpu_training_ready=false`; ‏`training_started=false`; ‏`model_weights_changed=false`.
- משמעות ההצלחה: ממשק הספריות והגדרות המאמן מתאימים במבחן זעיר. היא אינה מוכיחה עדיין שהמודל האמיתי וה-GPU מוכנים לאימון מלא; בפרט, התאמת שמות מודולי LoRA למבנה המשקולות בפועל תידרש בבדיקת מארח GPU לפני האימון.

## הצלחת בדיקה חוזרת — 28 בדצמבר 2026
- Workflow run 52381144699 הסתיים SUCCESS גם בהרצה חוזרת.
- אותו DictaLM revision קבוע נבדק: 5add44d6941d6ffb9eb6cc6b516f9fb4fd472494; model_type=qwen3; tokenizer_class=Qwen2Tokenizer; chat-template SHA-256 00d3026f698ff7f844f9b489b1491b5423ed872b2e5bd7e68b0596c53f7ed784.
- SFTConfig, LoraConfig ו-SFTTrainer נוצרו במודל זעיר; ה-base model הוקפא; warmup נשאר 5%; לא הופעל train ולא שונו weights.
- artifact: 18085717321, digest sha256:ff9b0c088551be1f2118940c9a17eb98bc2f392d9fe9551fa90bc4cdee135ac5.
- הוספנו בדיקה נוספת של מודולי LoRA מול שלד Qwen3 שנבנה על meta device מתוך config בלבד; run 52381466079 בתהליך. אין שימוש במשקולות.

## בדיקת מבנה Qwen3 ויעדי LoRA — 28 בדצמבר 2026
- run 52381466079 הסתיים SUCCESS.
- נבנה מודל Qwen3 ריק מתוך config בלבד, באמצעות meta device, תחת revision 5add44d6941d6ffb9eb6cc6b516f9fb4fd472494.
- כל יעדי LoRA נמצאו 28 פעמים כל אחד: q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj.
- אומת שכל הפרמטרים על meta device; לא הורדו משקולות DictaLM, לא הופעל trainer.train(), ולא השתנו weights.
- artifact 18086541547, digest sha256:ef5d17c9532c080aa0eabbcef01a0d104c337c24a3feb7b8f78f85e094334ea0.
- זו בדיקת ארכיטקטורה ללא GPU; בדיקת טעינת checkpoint ו-memory footprint אמיתיים נשארת פתוחה.
