# Parallel workstreams and verified status — 30 December 2026

Repository: `kerenliron123-collab/GemachStationBuild`
Scope: research branches only. No merge to main and no production-code change authorized by this coordination note.

## Verified snapshot

- `torah-lab-stage-c`: `1195a3085685682f894152191ca2d813678689ff`.
- Private blind evaluation branch: 8 split-clean, separately permissioned sources out of 20 required; 12 more needed. Fourteen older approvals are blocked by split overlap. Thirteen candidate sources remain pending. Private blind CI Run #88 (52821758359) passed 40/40 tests; `evaluation_gate_passed=false`.
- Training-rights branch: 15 active source decisions, 15 pending, 0 training-authorized (CI Run #14, 52817433236). Exact-source preservation permission is not training permission.
- Tanach.us UXLC 2.6 build 27.7: publisher's written confirmation covers SFT, LoRA, model-weight updates and model/weight distribution (including commercial use) subject to attribution, for the exact direct archive SHA-256 `423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3` only. The indexed snapshot contains 39 unmarked book XML files, 929 chapters and 23,213 verses; five DH-marked files are excluded. Historical Sefaria snapshots, fonts and website files are out of scope.
- A separate user instruction authorizes preparing and validating an SFT dataset from that exact Tanach.us snapshot only; it does not authorize a training run, LoRA run, or model-weight update. Reconcile any stale/conflicting status flags so dataset-preparation permission and training-execution permission remain separate. The blind quality gate remains mandatory before training.
- Kaggle hardware preflight passed on the exact existing Fresh notebook in Run #12 (52821161079): two NVIDIA Tesla T4 devices, PyTorch 2.11.0+cu130 / CUDA 13.0, memory allocation and compute verified, `gpu_preflight_passed`. Hardware report artifact: 18270023088. This is a hardware-only test, not a DictaLM environment preflight or training run.
- ASR pilot: 8,286 source rows scanned; 434 accepted; 694 audio chunks (2.2526 h). The 80-step CPU fine-tuning pilot reported WER/CER improvement from 79.6721%/32.7237% to 58.2295%/21.5056% on the same 73 clips, but that test set had already been inspected and transcript labels were not fully human-re-audited. Do not present it as confirmatory. Validation-locked Gimmel alone improved WER 79.6721% to 75.8033% while CER worsened 32.7237% to 33.0666%; not approved for production.
- Editor retrieval integration is partial. The UI panels and selected exact retrieval path were checked, but full end-to-end proof for both Tanach and the additional approved-source panel (including exact copy and no document mutation) remains open.

## Parallel branches created

| Workstream | Branch | Exact starting commit | Base |
|---|---|---|---|
| 1 — authorized Tanach corpus | `torah-ws1-training-corpus-20261230` | `aeda83a684ae3ad5071d18e423a598c6ace165ed` | `torah-training-rights` |
| 2 — blind evaluation | `torah-ws2-blind-evaluation-20261230` | `4b1f20749fa7626a7de9070e3a9e21636bf51d8c` | `torah-blind-evaluation` |
| 3 — GPU / runtime preflight | `torah-ws3-gpu-runtime-20261230` | `140d3e9259974162be5d73a4fdc2a0be151faa52` | `torah-gpu-readiness` |
| 4 — ASR / editor quality | `torah-ws4-asr-editor-quality-20261230` | `1195a3085685682f894152191ca2d813678689ff` | `torah-lab-stage-c` |

Each branch is isolated. Workstreams must not merge one another or update `main`. Cherry-pick only reviewed commits after the relevant gate passes; do not merge entire divergent branches.

## Workstream boundaries and exit criteria

### 1. Authorized Tanach training-corpus preparation
- Work only from the exact direct Tanach.us UXLC 2.6 build 27.7 snapshot/hash above.
- Resolve the dataset-preparation status-flag discrepancy without broadening permission.
- Build and validate a dataset from the 39 unmarked book XML files only; exclude five DH files, fonts, site assets, and historic Sefaria versions.
- Preserve exact Hebrew/XML, Ketiv/Keri distinctions, source IDs, verse hashes, attribution and provenance. Create explicit train/validation splits and prove no overlap with the blind holdout.
- Produce a reproducible dataset manifest, quality report and artifact. Do not run SFT/LoRA, change weights, or authorize training.

### 2. Blind evaluation source closure
- Start from 8/20 split-clean permitted sources; target 20/20.
- Audit the 13 pending candidates for exact source, edition, source authority, scan/page alignment, text hash and independent split status.
- Keep source preservation, private blind permission, runtime retrieval and training permission as separate scopes.
- Do not open/download the answer key, generate a new packet, run inference or score until the 20-source gate and its exact permission/split checks pass.
- Leave unresolved candidates pending; do not infer approval from scan evidence or another permission type.

### 3. GPU / DictaLM runtime readiness
- Treat Kaggle Fresh T4 x2 hardware as verified by Run #12. Do not repeat the GPU smoke test.
- Run a software/environment preflight for the pinned DictaLM/LoRA toolchain, package compatibility and disk/VRAM sizing, without loading project datasets or starting optimization.
- A single read-only base-checkpoint load on each T4 separately is permitted to prove model-loading feasibility; it may download/load the pinned public pretrained base checkpoint, but must not instantiate Trainer/optimizer/adapter, run forward/train, write checkpoints or change weights.
- Record a reproducible environment manifest and an explicit go/no-go for a later separately authorized run.
- No project train/validation/blind data, no answer key, no training, no weight update, purchase, account creation or extra paid compute.

### 4. ASR and editor quality
- Audit current GigaAM-He + CTC + Gimmel pipeline and baseline; use the selected `hebrew-gimmel-model`, do not reopen model selection.
- Select decoder thresholds/configuration on validation only. Build a fresh recording-disjoint, independently human-checked audio test before confirmatory claims.
- Compare identical audio IDs, WER and CER, subgroup results and latency. No test-set tuning.
- Run end-to-end editor checks for source search, exact display/copy, missing-source behavior and no unintended document changes.
- No production activation, model-weight update or use of blind text answer material.

## Coordination rule

Each workstream reports: files/commits changed, tests and artifacts, verified results, unresolved blockers, and exact next step. Any change affecting another workstream must be documented and reviewed before cherry-picking. Main/production remains untouched unless the user separately authorizes a specific change.


## Live orchestration checkpoint — 30 December 2026, 19:45 UTC

This checkpoint supersedes the earlier initial-snapshot figures above. Branches remain isolated research branches.

### Current branch heads

| Workstream | Current branch | HEAD |
|---|---|---|
| WS1 — Tanach corpus | `torah-ws1-training-corpus-20261230` | `f9a768f99dd34d3ce8df7ccd11cec09aa704a7d5` |
| WS2 — blind evaluation | `torah-ws2-blind-evaluation-20261230` | `85f831cb0d0fb639019cd1da07029a91b04de1fa` |
| WS3 — GPU/runtime | `torah-ws3-gpu-runtime-20261230` | `421786a0113d92242a95739865b2f9445ed2d016` |
| WS4 — ASR/editor | `torah-ws4-asr-editor-quality-20261230` | `4a27e338038d29446549c09b0ffc320d36551b1a` |
| Main (read-only reference) | `main` | `87ade0f988e725881e3b2f0e16c33061d462707e` |

### WS1 — corpus preparation: PASS, twice reproducible

- Canonical no-training corpus workflow: [run 52825229528](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825229528) and [run 52825568839](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825568839) both succeeded.
- Exact dataset: 45,074 examples (38,444 train; 6,630 validation), sourced from 22,537 verses. Train/validation contain 770/135 whole book-chapter groups.
- Four separately authorized Tanakh blind references were fully reserved, with duplicate XML target expansion: 24 chapter groups and 111 XML target hashes excluded; 676 source verses excluded. No test partition was created and no blind text was opened.
- Both runs produced identical inner data/provenance/manifest/audit/attribution files. The outer ZIP digest differs only due to repackaging.
- Artifacts: [run #9 artifact 18271418983](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825229528/artifacts/18271418983), [run #10 artifact 18271618763](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825568839/artifacts/18271618763).
- No training, SFT/LoRA, optimizer step, adapter, checkpoint or weight update. User authorization remains preparation-only; project training execution remains locked.

### WS2 — blind evaluation: CI PASS, quality gate BLOCKED

- Latest work-branch CI [run 52824728021](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52824728021) succeeded (40/40 tests).
- 8/20 sources are split-clean and separately authorized; 12 more are required. Of 22 registered permissions, 14 are blocked by split overlap.
- Thirteen additional candidate excerpts are individually split-clean in the current snapshot, but all remain pending source-page/authority review and separate explicit blind permission. Their scan/transcription issues are not resolved by text fingerprints alone.
- Global normalized audit still reports 18 collision pairs (10 Train/Validation, 7 Train/Blind, 1 Validation/Blind); eight excerpt question IDs are excluded from independent held-out excerpt metrics using the versioned sidecar. Original artifacts remain unchanged.
- `evaluation_gate_passed=false`. No answer key opened/downloaded, no new packet, inference or scoring, no training. Do not promote candidates without source review and separate permission.

### WS3 — hardware/API PASS; base-checkpoint load still pending

- Real Kaggle hardware preflight [run 52821161079](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52821161079) passed: two NVIDIA Tesla T4 devices, CUDA 13.0, memory allocation and compute verified. Do not repeat this hardware probe.
- DictaLM software/API/metadata preflight passed on [run 52824771862](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52824771862); it was rerun successfully on [run 52825812142](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825812142).
- One guarded read-only base-checkpoint load was submitted to the exact existing private Kaggle kernel by [run 52825701632](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825701632). At this checkpoint it is still waiting for Kaggle completion/report validation. Do not mark model-load readiness PASS until the report verifies both T4s and all no-training guards.
- This run uses the public pinned DictaLM base checkpoint only; no project train/validation/blind data, answer key, Trainer, optimizer, adapter, forward/train step or weight change.

### WS4 — automated validation PASS; confirmatory quality proof still open

- ASR Stage-C tests/compile: [run 52824826413](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52824826413) succeeded.
- Torah sentence-learning Python/Node lab: [run 52824836264](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52824836264) succeeded.
- Approved-source browser extension/Chromium smoke: [run 52824843590](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52824843590) succeeded.
- The prior 73-clip test set was already inspected and labels were not fully human-re-audited; prior WER/CER pilot gains are not confirmatory. A fresh recording-disjoint human-verified test and validation-only decoder tuning are still required.
- Browser smoke validates the isolated extension only, not installation in the proprietary external editor. Exact copy/missing-source/no-document-mutation end-to-end checks remain open. No production activation or model-weight update.

### Global stop/go

- GO: source/corpus reproducibility, source-rights CI, blind security CI, CPU DictaLM API checks, ASR/editor automated code checks.
- PENDING: read-only DictaLM base-checkpoint loading on both T4s; WS2 source authority and 12 additional private blind permissions; WS4 fresh audio test and full editor E2E.
- NO-GO: blind packet/inference/scoring before 20/20; all SFT/LoRA training and weight changes; production deployment; merge to main.
- Main remained at `87ade0f988e725881e3b2f0e16c33061d462707e`; no merge or production change was made.


## עדכון חדש — תוכנית חלוקה נקייה למעבר שער Blind — 30 בדצמבר 2026

נבדקו מחדש הארטיפקטים ההיסטוריים בלבד: Train/Validation artifact 17934748913 ו-public questions artifact 17935556904. מפתח התשובות לא הורד ולא נפתח.

- שחזור החפיפות אישר את 18 ההתנגשויות הקודמות: 10 Train–Validation, 7 Train–Blind ו-1 Validation–Blind.
- כל 22 מקורות ההרשאה הוצלבו מול מרשם שימור המקור; 22/22 עברו אימות SHA-256. לא נמצאה חפיפת 24-gram בין המקורות המורשים לבין עצמם.
- בבדיקת המקורות מול שאלות ה-excerpt הציבוריות נמצאו שני מקורות עם חפיפה: Mishneh Torah, Sales 19:1 (שאלה אחת) ו-Appraisals and Devoted Property 4:28 (שש שאלות). שניהם נשארים מחוץ למכסת המקורות העצמאיים. 20 המקורות האחרים נקיים מול השאלות הציבוריות.
- בוצעה סימולציה read-only של חלוקה מחדש, תוך שמירת יחידות המקור ואיחוד רכיבים בעלי טקסט מנורמל זהה. 22 המקורות ושמונת ה-excerpts שהתנגשו נשמרים מחוץ ל-Train/Validation.
- התוצאה המתוכננת: Train 100,029 רשומות / 5,970 רכיבים; Validation 12,254 / 745 רכיבים; 1,736 רשומות ב-75 רכיבים שמורים. נותרו 0 חפיפות מנורמלות Train–Validation, 0 התאמות לשמונת ה-excerpts, ו-0 מטקסטי 22 המקורות ב-Train/Validation.
- 20/22 מקורות מאושרים קיימים יכולים להיספר כמקורות נקיים לאחר בניית הארטיפקט מחדש; אין צורך בהרשאות נוספות. שני המקורות עם החפיפה הציבורית לא ייכללו במדד עצמאי.
- דוח: `CLEAN_SPLIT_REPARTITION_CANDIDATE_2026-12-30.md`.

**הסתייגות קריטית:** זו עדיין סימולציית תכנון בלבד. לא נכתבו קובצי Train/Validation חדשים, לא נוצר packet, והמאמת טרם רץ מול מניפסט חדש. לכן `evaluation_gate_passed=false` עד להפקת הארטיפקט בפועל, audit בלתי תלוי והרצת validator שמחזירה 20/20.

לא נפתח מפתח תשובות; לא הורץ inference/scoring או אימון; לא שונו הרשאות, משקולות, main או production.


## עדכון נוסף — PR Stage C ושמירת holdout — 30 בדצמבר 2026

- PR 8 נשאר Draft/open ולא מוזג: https://github.com/kerenliron123-collab/GemachStationBuild/pull/8. ה-PR check עבר 9/9 בדיקות (run 52833263591); אין review ואין אישור merge.
- עיון ב-PR מצא שה-patch הגלובלי מונע פיצול של תוכן מנורמל זהה, אך עדיין אינו מיישם reserved_holdout למקורות ההערכה הפרטית. בנוסף, workflow ההכנה שמוחלף ב-PR מפיק גם Blind questions ו-answer-key artifact אוטומטית עם build מלא.
- לכן אין למזג את PR 8 ואין להריץ את ה-full-build workflow במצב הנוכחי. נדרשים reserved_holdout ל-20 המקורות הכשירים, plan-only ללא packet/answer key, והגנה שמונעת יצירת Blind artifacts עד שהשער 20/20 עבר ואושר.
- דוח פערי שילוב: WS2_STAGEC_HOLDOUT_RESERVATION_INTEGRATION_GAP_2026-12-30.md. תוכנית החלוקה הנקייה: CLEAN_SPLIT_REPARTITION_CANDIDATE_2026-12-30.md.
- שער בפועל נשאר חסום: המאמת האחרון עדיין 8/20; תוכנית ה-20/20 היא סימולציה בלבד. לא נפתח מפתח תשובות, לא נוצר packet, לא הופעל inference/scoring או אימון; main/Stage C/production ומשקולות לא שונו.


## תוצאת plan-only על קורפוס Stage C האמיתי — 30 בדצמבר 2026

- GitHub Actions run 52836165039 הצליח: https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52836165039.
- Artifact 18276635689 מכיל קובץ יחיד בלבד: reserved-holdout-plan.json. SHA-256: 772eb541f1b9744206388a9f2e29df17519ca050cda2dc406e5aeaa48304c247 (6,038 bytes).
- הורד וחולץ רק קובץ המקור extra_text.jsonl מתוך ארטיפקט הקורפוס המורשה. לא נקראו קובצי Blind, לא נפתח ולא הורד answer key.
- התכנון על 126,345 רשומות: Train 100,944 / 5,997 רכיבים; Validation 12,254 / 751; Test (תכנון בלבד) 12,003 / 752; reserved_holdout 1,144 / 40 רכיבים.
- 13/13 מקורות Stage C נשמרו. 12 נמצאו ב-SHA-256 מלא; Genesis 1:1 לא נמצא ב-hash המלא משום שהקורפוס כולל נוסח/מהדורה אחרת, אך נמצאו 11 רצפי 24-gram ב-4 קבוצות מקור — כולן נשמרו. אין שינוי במהדורה או ב-hash המאושר.
- כל 8 קטעי ה-excerpt הציבוריים הישנים נשמרו גם הם. רכיבי reserved: 32 הקשורים למקורות ועוד 8 הקשורים ל-excerpts, סה״כ 40.
- אפס חפיפות תוכן מנורמל בין Train/Validation/Test; אפס leakage של מקורות שמורים (raw SHA או component ID) לכל חלוקה ציבורית; אפס חפיפות של 8 ה-excerpts עם החלוקות הציבוריות.
- הדוח המפורט: STAGEC_REAL_SOURCE_HOLDOUT_PLAN_RESULT_2026-12-30.md.

**גבול חשוב:** זהו plan-only בלבד. לא נוצרו קובצי Train/Validation/Test בפועל, שאלות Blind, packet או מפתח תשובות; לא הורץ inference/scoring או אימון; המשקולות לא השתנו. שבעת מקורות Rambam מתוך 20 המקורות העצמאיים הם מחוץ לתחום בונה Stage C זה, ולכן נדרשת עבורם בדיקת split/holdout נפרדת. שער ההערכה הכולל לא נפתח: עדיין נדרשת הוכחת 20/20 על snapshot חדש ובדיקת validator לפני יצירת Blind packet.


## עדכון WS2 — בניית מועמד חלוקה נקייה על הארטיפקט ההיסטורי — 30 בדצמבר 2026

- נבנה snapshot מועמד בפועל מתוך Train/Validation artifact `17934748913` ו-public questions artifact `17935556904`, ללא הורדת/פתיחת מפתח התשובות.
- תוצאה: Train 100,029; Validation 12,254; 1,736 רשומות ב-75 רכיבים נשמרו מחוץ לשני הסטים. 40 קבוצות רכיב הועברו בין Train/Validation (40 שורות Train→Validation, 80 Validation→Train) לשמירת רכיבים עם טקסט מנורמל זהה.
- אימות: אפס התאמות טקסט מנורמל מלאות בין Train/Validation; אפס 24-gram matches ב-Train/Validation מול 22 המקורות הפרטיים המאושרים; אפס התאמות מלאות לשמונה שאלות ה-excerpt הישנות; כל יחידות המקור נשמרו שלמות. הרצה חוזרת הפיקה ZIP זהה byte-for-byte.
- Artifact מקומי מועמד: SHA-256 `6b583d7868f52ba82139c2a8227b9a6ee6d2619cf8091c2002d4f9ab857f6dab`; 43,406,210 bytes. ZIP מכיל רק Train, Validation, manifest ו-audit מזהים/hash ללא טקסט. הדוח: `WS2_CLEAN_TRAIN_VALIDATION_CANDIDATE_2026-12-30.md`.
- בדיקה נפרדת מול public excerpt prompts מצאה שני מקורות Rambam עם חפיפה של 24 תווים לפחות ל-7 שאלות ציבוריות (Sales 19:1 — שאלה אחת; Appraisals and Devoted Property 4:28 — שש). שבעת ה-ID האלה שונים משמונת ה-ID הישנים. הם טרם נוספו ל-sidecar; לכן רק 20/22 המקורות נקיים מול השאלות הציבוריות לאחר החרגות, ושני המקורות נשארים מחוץ למניין העצמאי.
- זו חלוקה מועמדת מקומית על ה-Train/Validation ההיסטורי בלבד; היא לא הועלתה כ-GitHub Actions artifact ולא הוזנה למאמת ההרשאות. מצב המאמת המחויב נשאר 8/20 ו-`evaluation_gate_passed=false` עד להטמעת snapshot/manifest קנוני והרצת validator.
- ההבחנה מול Stage C: התכנון האמיתי של Stage C ב-run `52836165039` הוא plan-only על קורפוס מלא, שמר 13 מקורות ו-8 excerpts ב-40 רכיבים/1,144 רשומות; הוא עדיין לא יצר Train/Validation/Test חדשים. שבעת מקורות Rambam נשארו מחוץ לתחום Stage C. PR #9 לנרמול גלובלי נשאר Draft/open ולא מוזג.
- לא שונו הרשאות, artifacts היסטוריים, `main` או production; לא נוצר packet, לא נפתח answer key, לא הורץ inference או אימון, ומשקולות לא השתנו.

### החלטת המשך
אין לקדם אף אחד משני ה-snapshots לבדו. יש לבחור pipeline קנוני אחד שמחבר: grouping גלובלי של טקסט מנורמל, reserved-holdout ל-13 מקורות Stage C ולמקורות Rambam הכשירים, והחרגה מפורשת של 7 public question IDs הנוספים. אחר כך נדרש build חדש, audit בלתי תלוי ו-validator של 20/20 לפני שניתן לשקול packet.


## עדכון — ביקורת מאגר טקסט היסטורי למקורות הרמב״ם — 30 בדצמבר 2026

- הורץ audit קריאה בלבד מול ארטיפקט `primary-torah-text-corpus` מהרצת 51168395142 (artifact 17593469248), הכולל 96,758 רשומות ו-21 קטעי משנה תורה.
- workflow run 52838594921 הצליח. הדוח היחיד שהועלה הוא hash-only artifact 18276799234; SHA-256 של ה-JSON: `93a003aa67814bacaecc787c489d2c03fc5ce97257bd38ffa6c8d27547a84dfa`.
- מתוך שבעת מקורות הרמב״ם שבמרשם העצמאי: שישה ללא חפיפה במאגר ההיסטורי; אחד, Mishneh Torah, One Who Injures a Person or Property 3:11, עם 43 hash-ים ייחודיים של 24-gram ב-3 קטעי Shulchan Arukh, Choshen Mishpat, מהדורת Lemberg 1898. לא נמצאה התאמת SHA מלאה באף מקור.
- ממצא זה הוא חפיפה מנורמלת חלקית מול מאגר מקור היסטורי; הוא אינו מוכיח אימון או שינוי משקולות. הוא מסומן כסיכון חשיפה שדורש בירור ולא כקביעה שהמודל אומן על הקטעים.
- נבדקה גם הרצת שכבות השפה Run 51175257421 / artifact 17596499217: ה-workflow מפיק שכיחויות וצירופי מילים ממקורות שנמשכים בנפרד, לא מארטיפקט 17593469248; המניפסט מציין שאין טקסט גולמי בפלט ואין שינוי משקולות. שכבת משנה תורה באותה הרצה כללה 10 קטעים של מהדורת Mechon Mamre לתפילה וברכת כהנים בלבד; שכבת שולחן ערוך השתמשה בגרסאות Wikisource, לא בגרסת Lemberg 1898 שבה נמצאה החפיפה.
- לא נמצא במסלולים שנבדקו workflow שמזין את ארטיפקט 17593469248 לאימון/משקולות. אין בכך הוכחה מוחלטת לגבי שימוש מחוץ למאגר/הריצות שנבדקו.
- דוח: `RAMBAM_LEGACY_PRIMARY_CORPUS_OVERLAP_REVIEW_2026-12-30.md`.
- ההגנות נותרו: אין packet/שאלות/answer-key, אין פתיחת מפתח תשובות, אין inference/scoring או SFT/LoRA, ואין שינוי משקולות, main או production.

**החלטה מעודכנת:** יש לשמור את שלושת קטעי Lemberg והרכיבים הקשורים מחוץ לכל חלוקה עתידית. מקור הרמב״ם שנמצא בחפיפה יישאר `legacy_source_overlap_review_pending` ולא ייחשב נקי לחלוטין עד סגירת הבירור. שער ההערכה הכולל נשאר חסום.


## עדכון סופי — ביקורת מול מקורות שכבות השפה בפועל — 30 בדצמבר 2026

- בוצעה ביקורת SHA/24-gram מול כל 102 קובצי המקור המדויקים שהוגדרו במניפסט שכבות השפה: Tanakh 39, Bavli 29, Yerushalmi 31, Shulchan Arukh 2, Mishneh Torah 1.
- כל 102 קובצי המקור אומתו מול SHA-256 שבמניפסט; נסרקו 96,082 קטעים.
- 7/7 מקורות הרמב״ם המיועדים להערכה עיוורת: 0 התאמות SHA מלאות, 0 התאמות normalized 24-gram, ו-0 מקורות עם התאמה כלשהי.
- GitHub Actions run 52840408774 הצליח; artifact 18278600959. SHA-256 של דוח hash-only: `633094bb7afdae12b18bb339bfed4080eb157fbf956e32bc3abdfaa33055fb8f`.
- ממצא זה מבהיר את החפיפה היחידה שנמצאה בארטיפקט הראשי ההיסטורי: היא לא מופיעה בקלטים המדויקים ששימשו בפועל לבניית שכבות השפה. ה-workflow של שכבות השפה מושך את המקורות ממניפסט נפרד ואינו צורך את ארטיפקט `primary-torah-text-corpus`; הפלט הוא שכיחויות וצירופי מילים, ללא טקסט גולמי וללא שינוי משקולות.
- שלושת קטעי Lemberg הישנים נשארים ב-sidecar `legacy_primary_corpus_overlap_exclusions_2026-12-30.json` למקרה שהארטיפקט ההיסטורי ישמש בעתיד כקלט; הם אינם נכללים בתהליך יצירת שכבות השפה שנבדק.
- דוח: `EDITOR_LEXICON_SOURCE_OVERLAP_AUDIT_2026-12-30.md`.

### תוצאת חלוקת Stage C — המספרים הסופיים של run 52837729727

- Train: 100,931 רשומות / 5,996 רכיבים.
- Validation: 12,254 / 751.
- Test (תכנון בלבד; לא נוצרו שאלות): 12,003 / 752.
- reserved_holdout: 1,157 רשומות / 41 רכיבים.
- סך הכול: 126,345 רשומות.
- 13 מקורות Stage C נשמרו; 7 מקורות Rambam נשמרו ברישום הגלובלי, מתוכם אחד נמצא גם ב-Stage C רק באמצעות 3 רצפי 24-gram ברכיב אחד, ושישה אינם מופיעים בקורפוס Stage C.
- 8/8 excerpts ישנים נשמרו מחוץ לחלוקות.
- אפס חפיפות מנורמלות Train–Validation, Train–Test, Validation–Test; אפס leakage של מקור שמור או excerpt שמור לכל חלוקה ציבורית.

**שער:** כל 20 המקורות קיבלו בדיקת holdout בתכנון read-only מול קלט Stage C; 7/7 מקורות Rambam גם נבדקו מול קלטי שכבות השפה בפועל. עם זאת, טרם נכתבו Train/Validation artifacts חדשים ולא רץ validator סופי עליהם. לכן `evaluation_gate_passed=false` עד בניית Train/Validation בלבד, בדיקת hash/leakage חיצונית והרצת validator מחודשת. אין ליצור Blind packet/answer key או להריץ inference/scoring לפני כן.


## Superseding integrated plan-only result — 20 protected sources and 15 public excerpt exclusions — 30 December 2026

### Successful workflow and independent artifact verification

- Stage C workflow run [52841322738](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52841322738) completed **SUCCESS** on the WS2 research branch. The original builder tests, normalized-grouping patch tests, reserved-holdout synthetic tests, manifest preparation, real-source plan-only build, output contract and artifact upload all passed.
- Read-only manifest inspection run [52841322753](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52841322753) completed **SUCCESS**.
- Artifact [18278421396](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52841322738/artifacts/18278421396), `stagec-reserved-holdout-plan-only`, contains exactly one file: `reserved-holdout-plan.json`. ZIP SHA-256: `2f9aec04838ec8c14c7bf73cd5998040c5ebe8bc35809c15426eb981ea84b4b5`; size 2,523 bytes. The inner JSON SHA-256 is `b885077b5a18eac35c3e22c2d35e7e2fd1acd7095bfa5230012b128ea20cbc7c`.
- The downloaded artifact was opened independently. It contains no source text, questions, answer key, packet, or corpus split files.

### New plan counts

| Partition | Planned records |
|---|---:|
| Train | 100,931 |
| Validation | 12,254 |
| Test (counts only; no test questions created) | 11,959 |
| Reserved holdout | 1,201 |
| **Total** | **126,345** |

The reserved holdout now contains **44 whole connected components**. Its count increased from the previous 1,157 records / 41 components because the seven additional public excerpt questions were added to the reservation list.

### Protected source coverage and public excerpts

- 20 independent-metric-eligible private source passages are protected in the Stage C plan: 13 in-scope passages plus seven out-of-scope Rambam passages.
- All 13 in-scope sources matched. Twelve matched their approved raw SHA-256 and normalized 24-grams. Genesis 1:1 had a different raw hash in the Stage C edition but matched 11 normalized 24-grams across four source components; all four components were reserved. No source text or edition hash was altered.
- Of the seven out-of-scope Rambam sources, six were not present in the included Stage C corpus. One (Mishneh Torah, One Who Injures a Person or Property 3:11) matched three normalized 24-grams in one Stage C component; that component was also reserved. The separate Rambam full-corpus plan [run 52838730733](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52838730733) independently reserves whole connected chapters for all nine Rambam protected passages (seven independent-metric eligible plus two public-overlap exclusions): 14 chapters / 182 segments; zero protected chapters in its planned public splits.
- **15 public excerpt question IDs** are now reserved outside the Stage C public partitions and excluded from independent excerpt metrics: the original eight cross-split collision questions plus seven newly identified public excerpt/source overlaps. The exact fifteen IDs and normalized hashes are in `blind_public_question_collision_exclusions_2026-12-30.json`; the Stage C planner confirmed all fifteen IDs matched.

### Zero-leakage checks

- Protected-source raw hash leakage in Train/Validation/Test: 0.
- Protected-source connected-component leakage in Train/Validation/Test: 0.
- All 15 reserved public excerpt hashes leaking into Train/Validation/Test: 0.
- Normalized-content collisions: Train–Validation 0; Train–Test 0; Validation–Test 0.
- Workflow assertions validated the exact set of all fifteen QIDs, not merely the total count.

### Tests and safeguards

- Private blind security / permission CI [run 52841474633](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52841474633) completed **SUCCESS**: Python/Node compilation, separate permission validator and all 40 tests passed. The validator output still records the historical committed split count; see the gate note below.
- All actions were performed on isolated research branches. The Stage C source branch and `main` were not modified or merged.
- `answer_key_opened=false`, `answer_key_downloaded=false`, `public_blind_questions_created=false`, `answer_key_created=false`, `packet_created=false`, `inference_run=false`, `scoring_run=false`, `training_started=false`, `model_weights_changed=false`.
- Runtime retrieval, rewrite, SFT/LoRA and weight-update permissions remain false.

### What this does — and does not — certify

This is now a successful **real-source hash-only plan** with 20 protected private source passages and 15 public excerpt exclusions. It is not a generated Train/Validation/Test dataset. The Stage C workflow intentionally emitted only a plan JSON; no data partitions or Blind questions were written.

The committed `blind_evaluation_split_isolation.json` still points to the historical Train/Validation snapshot, so the existing permission validator's operational source count remains **8/20** until a new authoritative split artifact is generated and independently checked against the new manifest. Do not report the overall evaluation gate as passed. The correct distinction is: **20 sources reserved in the plan; 8/20 on the older committed split snapshot; no final 20/20 validator result yet**.

The earlier local candidate `WS2_CLEAN_TRAIN_VALIDATION_CANDIDATE_2026-12-30.md` is superseded for canonical planning purposes. It is not the artifact to use for evaluation because it predates the final integrated 15-excerpt Stage C holdout plan.

### Exact next stage

Build a new Train/Validation-only data artifact from the pinned Stage C corpus with the verified normalized grouping and mandatory reserved-holdout manifest; keep test/Blind generation and answer-key output disabled. Separately keep the chapter-level Rambam reservation applied to any Rambam data snapshot. Then run independent hash, component and normalized overlap audits, update the committed split-isolation manifest to that exact artifact, and run the validator. Only a validated 20/20 split-clean and separately authorized result can reopen the evaluation-gate decision. No Blind packet or inference is authorized by this plan-only pass.


## Live orchestration checkpoint — final verified state, 30 December 2026, 22:10 UTC

This checkpoint supersedes all earlier status statements in this document that say the Stage C Train/Validation data files have not yet been built or that the operational blind permission count remains 8/20. Historical sections above are retained as a record of earlier states, not as current instructions.

### Canonical Stage C public Train/Validation artifact — PASS

- Build and independent-audit workflow: [run 52847808323](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52847808323), branch `torah-ws2-train-validation-build-20261230`, head `4491cb340432f5bdcfdb8758628b0a5404e7beca`. Both `build-public-splits` and `independent-artifact-audit` completed successfully.
- Canonical candidate artifact: [18280447202 — stagec-public-train-validation-only](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52847808323/artifacts/18280447202), ZIP SHA-256 `2c940244d48918bd31113f30ea6e6cbc4e4814e0a850df7b4bfd6b86cb93dfb2`.
- Exact output boundary: `train.jsonl.gz`, `validation.jsonl.gz`, `public-splits-manifest.json`; no Test or Blind material, answer key, packet, reviewer bundle, reserved text, inference, scoring, Trainer, optimizer, adapter, checkpoint, training or weight change.
- Train: **100,909** records; Validation: **12,216** records. Source input `extra_text.jsonl` SHA-256 `2dbb392e25fe39fc50c4afd64106f318eabbaf83fe0325529c0d184b964f1a45`.
- Independent audit: [artifact 18281013517](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52847808323/artifacts/18281013517), ZIP SHA-256 `ef2c55781d28dc591a21006840e3e0d6cde82ad88f3c7c25a9417997c589f4d4`. The auditor reports zero normalized Train/Validation collisions, zero protected-source exact-hash/24-gram/component leakage, zero pending-source leakage, zero public-excerpt leakage, zero duplicate IDs and zero empty text. A separate content-level inspection also confirmed every JSONL row's text hash and unique record ID.
- The artifact conservatively quarantines two unresolved Choshen Mishpat sources — `Choshen Mishpat 312:14` and `Choshen Mishpat 34:34` — excluding 60 records across four connected components (22 Train, 38 Validation). These rows were removed from the prior candidate; none were added and no surviving record's content or split assignment changed.
- Prior Stage C artifact [18278859698](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52846853264/artifacts/18278859698) is superseded for canonical use by 18280447202. It may remain for reproducibility/history, but do not bind current permissions or new evaluation work to it.

### Combined blind-evaluation split and permission gate — source gate PASS, quality gate BLOCKED

- The complementary Rambam public Train/Validation artifact is [18279644344](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52838730733/artifacts/18279644344), ZIP SHA-256 `7552bbb7d2a7bd64c8b457ca5196621581838ab87d0abbdb54a1be80dd5f15e3`.
- The blind split-isolation manifest on `torah-ws2-blind-evaluation-20261230` was rebound to the new Stage C artifact 18280447202 and the above Rambam artifact. Combined public Train/Validation totals are **112,763 / 13,703** records. All 20 currently metric-eligible and separately authorized source passages are split-clean across the combined snapshots; two other permission records remain excluded from independent metrics due overlap with public questions. Fifteen public excerpt question IDs remain reserved/excluded from independent excerpt metrics. Cross-corpus public split leakage remains zero.
- The two pending Choshen Mishpat source quarantines (60 Stage C records) are a separate data-integrity/edition-status issue; they are not the same as the two approved private permission records excluded from independent metrics because of public-question overlap.
- Blind manifest and regression tests were synchronized to Stage C artifact 18280402/18280447202 on the blind branch. Latest CI [run 52849548763](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849548763) passed after the manifest/test updates. Branch head at checkpoint: `69a9e71b6dc3b57143e03fe67965b6a93632e356`.
- Important distinction: the **20/20 source-split permission threshold is now satisfied** and the permission validator reports 20 packet-eligible sources. The overall `quality_gate.evaluation_gate_passed` remains **false** because a 20-source paired blind review/scoring and a positive quality-confidence interval have not been completed. No positive model-quality claim is allowed.
- One separately scoped, one-source Genesis 1:1 paired memory experiment is running as [workflow 52849503119](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849503119). At this checkpoint it is still building a local CPU inference server; model download and the actual pair have not started. It must remain strictly one-source, read-only source retrieval, all generated candidates pending, no quality claim, no training or weight update. It is not the 20-source blind evaluation and must not be duplicated.

### Other workstreams — current status

- **WS1 — Tanach.us authorized corpus:** PASS, reproducible twice. Runs [52825229528](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825229528) and [52825568839](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825568839) each produced 45,074 examples (38,444 Train / 6,630 Validation) from 22,537 verses, with four approved blind references reserved. Preparation permission only; no SFT/LoRA run or weight change.
- **WS3 — GPU/runtime:** technical read-only DictaLM base-checkpoint load is PASS on each of two Tesla T4 devices, one at a time, in FP16. Hardware/API checks and the actual load diagnostic passed. No project datasets or blind material were loaded; no Trainer/optimizer/adapter, forward/train step, checkpoint or weight change. This is runtime readiness only, not SFT/LoRA authorization.
- **WS4 — ASR/editor:** automated Stage-C validation and cantillation metadata inventory passed in the latest branch runs. The recovered historical audio baseline is integrity-verified (694/694 chunks, recording/source separation), but it is not a fresh confirmatory set. Real Portal row access remains gated; candidate shiur audio sources remain blocked/pending on rights and provenance. Cantillation is a separate lane; metadata found, but no audio imported. A fresh human-reviewed test still requires at least 20 distinct recording hashes.
- **Alternative Stage C safe-integration branch** `torah-stagec-reserved-safe-integration-20261230` remains isolated. Its latest full public-splits workflow [52848425066](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52848425066) failed; an earlier attempt [52848152008](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52848152008) failed a synthetic fixture with `KeyError: text_sha256`. Do not repeat another full build there or merge the branch. Its role should now be limited to read-only patch comparison/compatibility review against canonical artifact 18280447202, or to a narrowly scoped fixture correction; the successful canonical artifact must not be rebuilt by a second branch.

### Current coordination and stop/go

- Canonical current Stage C data artifact: **18280447202**; canonical independent audit: **18281013517**; combined blind permission source threshold: **20/20**.
- Overall blind quality gate: **BLOCKED** pending the full paired review and positive confidence interval. The one-source Genesis run does not satisfy this gate.
- WS1 corpus preparation: PASS; WS3 technical base-load readiness: PASS; WS4 automated validation: PASS, while independent human-reviewed audio quality proof remains blocked.
- No branch merge, production update, model training, adapter/checkpoint creation or model-weight change is authorized by this checkpoint. `main` remained at `cb0f63a315cb84e7dcf00e2a3c45401c58791b66` at the time of verification.
- Continue on isolated research branches. No duplicated Stage C corpus build, no Blind answer-key access, no inference/scoring against the full Blind set, and no training until the distinct gates and explicit scope authorizations are met.


## Coordination addendum — gate semantics aligned across WS2 branches — 30 December 2026, 22:12 UTC

- The train-validation branch now uses the same gate semantics as the blind-evaluation branch: `source_split_permission_gate_passed=true` and `current_clean_authorized_sources=20`, while the overall `quality_gate.evaluation_gate_passed=false`, `paired_blind_review_completed=false`, and `positive_confidence_interval_verified=false`. This prevents a source-permission pass from being mistaken for demonstrated model-quality improvement.
- Corresponding regression assertions were corrected. An interim CI run [52850101867](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52850101867) failed on one stale assertion expecting the overall quality gate to be true; the manifest and test are corrected in branch head `3b371b093d921d43e33525c60ec82e9776f0d9dc`. The follow-up CI [52850124728](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52850124728) completed **SUCCESS**: compilation, separate source-permission validation, all 40 blind/permission/private-page tests, and isolated Stage C regressions passed.
- Blind branch handoff has been updated to point at canonical Stage C artifact 18280447202 and the current combined counts. The handoff update CI [52850046677](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52850046677) completed successfully; blind branch head is `f5750311c4fdc5f4517df96786f0c7d75f676fe3`.
- WS4 has advanced to branch head `4b3687665a0436451963d9caa5c6c3b781599831`: latest cantillation metadata inventory [52849733739](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849733739) passed; latest Stage-C ASR validation [52849733829](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849733829) is still pending. This does not add human-reviewed audio or clear the rights/access blockers.
- WS3 private runtime/readiness CI [52849329275](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849329275) passed on head `a2a01ae4dcb83fdf78687565457520dca10de189`; scope remains read-only technical readiness, not training.
- The single Genesis 1:1 run [52849503119](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849503119) remains in progress at the local inference-server build step. No model download or pair result has yet been observed.
- `main` remains `cb0f63a315cb84e7dcf00e2a3c45401c58791b66`. No merges or production updates have been made.


## Latest run-state refresh — 30 December 2026, 22:13 UTC

- WS2 train/validation branch head is now `dc7055eee117d9814990ac0fa02aa1bcfe2d0c55`; the gate-semantics CI [52850124728](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52850124728) completed SUCCESS on its test commit `3b371b093d921d43e33525c60ec82e9776f0d9dc`. The coordination-document-only commit followed; no data or test logic changed after the passing run.
- WS2 blind branch head remains `f5750311c4fdc5f4517df96786f0c7d75f676fe3`; its handoff update CI [52850046677](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52850046677) completed SUCCESS.
- WS4 branch head is `17857e7b8fd738a703143d6d0f56bd5e0cdd62d7`. The latest Stage-C validation [52850335148](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52850335148) is queued on that exact HEAD. Older validation attempts [52850319124](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52850319124), [52850311311](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52850311311), [52850303803](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52850303803), [52850254743](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52850254743), and [52850248389](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52850248389) were cancelled as new commits arrived; these are cancellations, not failing test results. Cantillation metadata inventory [52849733739](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849733739) passed on the prior WS4 head. The sentence-lab validation [52850319108](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52850319108) and browser extension smoke test [52850319234](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52850319234) are still running on the immediately preceding commit `404681ad4963449ea5da05e7c78b22788745a997`.
- To reduce unnecessary Actions cancellation/churn, WS4 updates should be batched before pushing where feasible. Check only the workflow run tied to the latest branch HEAD before calling a validation PASS.
- The Genesis 1:1 single-source pair [52849503119](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849503119) remains in progress at the local llama.cpp server build step; the model download and paired inference are still pending. No experiment result is available.


## Blind-pair progress update — 31 December 2026

- Genesis 1:1 exact-source baseline/memory pair completed: [run 52849503119](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849503119), artifact 18282880136. The memory arm passed exact text, ordered letter and source-mark fidelity checks; baseline failed those mechanical checks. This is one-source evidence only, not a quality claim.
- Raw model outputs were recorded in the report, while zero proposal rows were persisted in the editor store (exact-copy deduplication / strict source gate). The blind packet builder already prefers `model_generated_candidates` over persisted rows; any reviewer material remains a separate diagnostic artifact and does not promote proposals into editor memory.
- New workflow [52851396279](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52851396279) was added on the isolated blind-evaluation branch for the 14 additional sources that have both split-clean status and separate read-only retrieval + private blind permissions. Its 14/14 preflight passed. At the latest check, it had not yet begun model inference.
- Including Genesis, that yields a 15-source diagnostic set, still below the 20-source minimum for any positive general quality claim.
- Five additional clean private-blind sources (Mishneh Torah, Foundations of the Torah 1:1–1:5) have blind permission but not read-only runtime retrieval permission. Separate exact-source retrieval requests are documented in `RUNTIME_RETRIEVAL_PERMISSION_REQUESTS_2026-12-31.md`; no new retrieval rights were created and no such source has been loaded.
- Full paired blind quality gate remains BLOCKED; no human ratings, independent semantic review or positive confidence interval exists. No model training or weight changes, and `main` remains unchanged.


### 14-source diagnostic run — latest status, 31 December 2026

- [Run 52851396279](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52851396279) passed the exact 14/14 dual-permission + split-clean preflight.
- The pinned llama.cpp checkout/build, DictaLM model download, and local inference-server startup are complete. The workflow is now performing the 14 paired baseline/memory source experiments. No final report artifact is available yet.
- This diagnostic will add at most 14 sources to the completed Genesis pair: 15/20 total, not sufficient for a positive overall quality claim.
- The five additional clean Rambam sources in Foundations of the Torah 1:1–1:5 remain pending separate read-only runtime retrieval approval; no retrieval permission has been added.
