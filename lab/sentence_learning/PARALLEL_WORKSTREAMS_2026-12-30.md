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
