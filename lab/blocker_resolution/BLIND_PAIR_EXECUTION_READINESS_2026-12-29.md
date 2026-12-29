# מוכנות להרצת זוגות — בדיקת הרשאות, חיתוך מקורות ותוצאות קיימות

תאריך: 29 בדצמבר 2026  
ענף: `torah-lab-blocker-resolution`  
ראש ענף שאומת באמצעות ריצות CI: `6dc75e561bab744a880daf6e77a28d4f04766f05`.

## תוצאה תמציתית

מרשמי ההרשאות תקינים, אך עדיין אין 20 זוגות ניסוי מלאים. שלושת קטעי הרמב״ם החדשים מאושרים להערכה עיוורת פרטית, אך אין להם הרשאת שליפה/הזרקת זיכרון נפרדת הנדרשת כרגע על ידי מריץ הניסוי.

| שער | מצב מאומת |
|---|---:|
| הרשאות הערכה עיוורת פרטית | 20 |
| הרשאות שליפה לקריאה מדויקת בלבד | 19 |
| מקורות בעלי שתי ההרשאות, לאחר החרגות | 17 |
| קטעי רמב״ם בעלי blind-only ללא הרשאת שליפה | 3 |
| מקורות שהוחרגו מההערכה החדשה | 3 |
| חבילת ניסוי חדשה עם 20 זוגות | לא נמצאה בענף |
| holdout פרטי חדש | לא נוצר |
| דירוג אנושי חדש על holdout כזה | לא נאסף |
| הרשאות אימון / SFT / LoRA / שינוי משקולות | 0 |

## אימות CI ורישומי הרשאה

- [CI #52611585760](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52611585760) — הצלחה. מאמת מרשם blind החזיר 20 רשומות מאושרות, אפס הרשאות שליפה דרך מרשם blind, אפס הרשאות אימון, ו־30 בדיקות עברו.
- [CI #52611585736](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52611585736) — הצלחה. 18 בדיקות של מחולל הדף והמטא־נתונים עברו; מאמת הרשאות blind החזיר 20.
- [CI #52611580434](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52611580434) — הצלחה. 8 בדיקות של שרשרת הרשאות השליפה עברו; אומתו 19 הרשאות שליפה ו־19 רשומות JS תואמות, עם אפס הרשאות אימון.
- commit ה־CI העדכני לשרשרת הרשאות blind והדף: `6dc75e561bab744a880daf6e77a28d4f04766f05`.

הבדיקה מדגימה שהרשאות blind והרשאות שליפה הן שתי קבוצות שונות, ואין להסיק אחת מהשנייה.

## חיתוך הרשאות בפועל

המקורות בעלי הרשאת blind וגם הרשאת שליפה נפרדת (17):

1. בראשית א׳:א׳
2. יחזקאל כ״ז:י״א
3. ירמיהו ל״ח:י׳
4. ישעיהו י״א:י״ד
5. סנהדרין ז׳ ע״א:ח׳
6. יומא ל״ח ע״א:ו׳
7. ברכות ל״ו ע״ב:י״ז
8. חולין צ״ד ע״א:ז׳
9. ירושלמי בבא קמא ה׳:ב׳:ב׳
10. ירושלמי תרומות י״א:ד׳:ג׳
11. ירושלמי סוכה ב׳:ז׳:א׳
12. ירושלמי פסחים ו׳:א׳:ט״ז
13. משנה תורה, הלכות ערכין וחרמין ד׳:כ״ח
14. משנה תורה, הלכות מעשר שני ונטע רבעי ז׳:ב׳
15. משנה תורה, הלכות מכירה י״ט:א׳
16. משנה תורה, הלכות חובל ומזיק ג׳:י״א
17. שולחן ערוך, אורח חיים קי״ז:ד׳

שלושת קטעי הרמב״ם שאושרו לאחרונה ל־blind בלבד, אך חסרה להם הרשאת שליפה נפרדת:

- משנה תורה, הלכות תלמוד תורה ב׳:א׳ — Wikisource oldid 2736176; SHA-256 `98766ba89f5e6384fad2857b8e389f9069a02ce1dbf44e2b25f3e7c3cb4804c8`.
- משנה תורה, הלכות שבת א׳:א׳ — Wikisource oldid 2734267; SHA-256 `12ba488370b34dfbb4e4c545bf4f0261f5682fd51e7ee1ef26a66bc80e7f952f`.
- משנה תורה, הלכות יסודי התורה א׳:א׳ — Wikisource oldid 2734848; SHA-256 `9e06d101e394534c5d28690cda969fdbbfd39ba2eb6e56ab62daa2839a42f2d8`.

שלושת הקטעים מוגבלים לגרסאות Wikisource המדויקות הללו. וריאנטים מול מכון ממרא נשארו מתועדים ולא הוכרעו; אין לטעון שזוהתה מהדורת דפוס פיזית. שני הדפים הראשונים מסומנים „לא בדוק”.

שלושת המקורות שהוחרגו:
- בראשית א׳:ג׳ — חפיפה למבחן ציבורי.
- בראשית ל״א:ל״ט — כבר שימש בהערכה עיוורת קודמת.
- חושן משפט שפ״ח:ג׳ — התנגשות זכויות לא פתורה.

## למה 20 הרשאות אינן 20 זוגות

מריץ הניסוי `run_multi_source_memory_experiment.py` אינו משתמש במרשם blind לבדו. לפני כל ריצה הוא דורש רשומת שליפה תואמת ב-`runtime_memory_permissions.jsonl`, בודק מזהה אישור וגיבוב טקסט, ומסרב להתחיל ללא הרשאת `read_only_exact_source_retrieval`.

לשלושת קטעי הרמב״ם החדשים קיימת הרשאת `private_blind_evaluation_only`, אך `runtime_retrieval_allowed=false` ואין להם רשומת שליפה. לכן אין להריץ עליהם את זרוע הזיכרון באמצעות המריץ הקיים. הרחבה אוטומטית של הרשאת blind לשליפה תהיה הפרת ההפרדה בין ההרשאות.

## תוצאות קיימות — מה נספר ומה לא

- מסמך `PROJECT_PROGRESS_2026-12-29.md` מתעד הערכה אנושית קודמת של שני מקורות, ארבעה דירוגים ומעריך אחד; במדגם ההוא הזיכרון לא הראה יתרון מוכח (הפרש ‎-0.6667; רווח סמך bootstrap 95% ‎[-1.3333, 0]).
- מסמך `BLIND_REVIEW_RESULTS_2026-12-23.md` ו־`STRICT_BLIND_REVIEW_SCORECARD_2026-12-23.md` מתייחסים למחקר קודם, לא ל־holdout החדש.
- בענף הנוכחי לא נמצא דו״ח JSON רב־מקורי חדש או ארטיפקט מעקב שמוכיח 20 זוגות מלאים ממקורות נפרדים. מסמכי הניסוי הקיימים כוללים גם חזרות רבות על מקור יחיד; חזרות אינן מחליפות 20 מקורות עצמאיים.
- לכן מספר זוגות חדשים שניתן להציג כעת כקבוצה מלאה ומוכנה לדירוג עיוור: **0**. אין לנצל מחדש את הדירוגים הישנים או את מקור Genesis 31:39.

## הצעד הבא המומלץ

במקום לפתוח לשלושת המקורות הרשאת שליפה כללית בעורך, יש להוסיף — לאחר אישור מפורש — הרשאה צרה ונפרדת מסוג `private_blind_memory_comparison_only`. היא תאפשר רק:
- טעינת שלושת הטקסטים המדויקים למאגר ניסוי מבודד לצורך יצירת זוג baseline/memory;
- שימוש במודל לצורך הפקת זוגות להשוואה עיוורת פרטית;
- שמירת התוצאות והמיפוי בנפרד ובאופן מוצפן.

היא לא תאפשר:
- שליפה או הצגה בעורך עצמו;
- שימוש מחדש כזיכרון runtime כללי;
- שכתוב/פרפרזה/אישור מועמדי מודל;
- SFT, LoRA, אימון, או שינוי משקולות.

לאחר האישור יהיה צורך להתאים את מריץ הניסוי כך שיקבל את ההרשאה הצרה הזו בנפרד מהרשאת העורך, להוסיף בדיקות fail-closed, ולהריץ את כל 20 המקורות עם דו״ח התקדמות. אין להריץ או ליצור holdout עד שההפרדה והאישור מפורשים.

## מצב שערים נוכחי

```
blind_evaluation_authorized_sources          = 20
runtime_retrieval_authorized_sources         = 19
sources_with_both_permissions_for_new_pairs = 17
blind_only_rambam_sources_without_runner_grant = 3
new_complete_20_source_pair_bundle           = false
private_blind_holdout_created                = false
human_ratings_on_new_holdout                 = 0
blind_quality_gate_passed                    = false
training_authorized_sources                  = 0
project_training_run_authorized              = false
gpu_training_ready                           = unverified
training_started                             = false
model_weights_changed                        = false
```

אין שינוי ב־main או בייצור, אין מיזוג, ואין שינוי במאגר האימון.

## ביקורת זוגות בפועל והפרדת train/validation — 29 בדצמבר 2026

נוצר דוח ביקורת מפורט: [BLIND_PAIR_COMPLETENESS_TRAIN_SPLIT_AUDIT_2026-12-29.md](./BLIND_PAIR_COMPLETENESS_TRAIN_SPLIT_AUDIT_2026-12-29.md).

### תוצאות זוגות
- נבדקו artifacts של #51402859141, #51411248949 ו-#51411675929. בשלושת הדוחות הרב-מקוריים חוזרים אותם **שני** מראי מקום: ברכות ב׳ ע״א (אישור מקור לא שלם ל-holdout הפעיל) ובראשית ל״א:ל״ט (כבר שימש במחקר עיוור קודם). אלו שני מקורות היסטוריים בלבד, ואפס מהם כשירים ל-holdout חדש.
- חזרות של חמש השוואות בברכות ב׳ ע״א הן מקור אחד חוזר, לא חמישה מקורות. בהרצת follow-up #51411675929 ה-baseline וה-memory שחזרו מדויק ב-5/5; אין יתרון ל-memory באותה סדרה.
- #51628396363 נכשל בגלל תגובת JSON לא תקינה; לא הופקו דוחות זוגיים מאומתים, גם אם בארטיפקט נותרו קובצי SQLite משתי זרועות עבור חלק מהמקורות.
- הרצת חמשת התחומים היא source batch, לא זוגות baseline/memory.
- מספר זוגות חדשים מאומתים מתוך מאגר 20 ההרשאות: **0**.

### הפרדת מאגר אימון
- בארטיפקט Tanach.us train+validation [18123181426](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52469696135/artifacts/18123181426) נמצאו ארבעה מראי מקום שמופיעים במחיצות train/validation: בראשית א׳:א׳, יחזקאל כ״ז:י״א, ירמיהו ל״ח:י׳, ישעיהו י״א:י״ד — שתי דוגמאות prompt לכל פסוק, 8 דוגמאות בסך הכול.
- בראשית א׳:א׳ מופיע פעמיים ב-train אף שהוא רשום בקובץ `sft_source_exclusions.jsonl` כהחרגה מפורשת. זו אי-התאמה בבניית מאגר הנתונים שיש לתקן בענף `torah-lab-stage-c` לפני כל אימון. אין ראיה שאימון כבר רץ; לא שונו משקולות.
- אם ארבעת הפסוקים נשמרים ל-holdout, יש להסירם מ-train/validation בבנייה עתידית ולאמת מחדש את ההפרדה. לא נקרא `test.jsonl`.

### תיקון פלט המאמת
- פלט `validate_blind_evaluation_permissions.py` הובהר: הוא מדווח כעת על מספר **רשומות הרשאה**, על מספר הרשומות החסר להגיע ל-20, ומחזיר `pair_completeness_checked=false` ו-`complete_paired_source_groups_verified=null`. כך לא יוצג בטעות שספירת 20 הרשאות מוכיחה 20 זוגות.
- נוספה בדיקת יחידה המוודאת שהמאמת אינו טוען שבדק זוגות או יצר holdout.

### חסמים וצעדי המשך
- מרשם ההערכה: 20; חיתוך blind+runtime לאחר החרגות: 17; שלושת קטעי הרמב״ם החדשים עדיין blind-only ואינם מותרים למריץ הקיים שדורש runtime retrieval.
- אין לפתוח הרשאת runtime בעורך כקיצור דרך. נדרש מסלול ייעודי ל-`private_blind_memory_comparison_only`, הרשאה מפורשת נפרדת עבור יצירת זוגות, ואחסון מוצפן/פרטי של הפלטים ומיפוי הזרועות.
- יש לתקן את החרגת בראשית א׳:א׳ ולבנות מחדש train+validation בענף stage-c, ולהוציא גם את יתר פסוקי התנ״ך שנבחרו ל-holdout לפני כל אימון עתידי.
- עוד לא נוצרו 20 זוגות, holdout פרטי או דירוגים חדשים; שער האיכות ואישור אימון נשארו סגורים.


## Pair-runner integration, CI and first launch stop — 29 December 2026

### Scope approval and implementation

The user explicitly approved using the three exact Rambam passages in isolated experiment databases to create baseline/memory pairs for private blind evaluation only. A separate file now records that grant:

- `lab/sentence_learning/isolated_blind_memory_comparison_permissions.json`
- Scope: `private_blind_memory_comparison_only`
- Exact allowlist: Torah Study 2:1, Sabbath 1:1, Foundations of the Torah 1:1 (the pinned Wikisource source IDs and SHA-256 values are recorded in the registry).
- The three rows explicitly keep `runtime_retrieval_allowed=false`, `editor_runtime_retrieval_allowed=false`, `sft_eligible=false`, `lora_eligible=false`, `model_rewrite_allowed=false`, `model_weights_update_allowed=false`, and `training_dataset_change_allowed=false`.

The multi-source pair runner now accepts two distinct permission paths:
- 17 sources with their existing separate read-only runtime grants;
- 3 sources with the new exact-source isolated private-blind-pair grant.

The isolated grant cannot be used for editor retrieval. The runner fails closed when the exact blind source approval, SHA-256, source ID, permission ID or locked flags do not match.

### Test/CI result

Permission-validation workflow [#52613935517](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52613935517) completed successfully:
- 20 exact sources selected for pair generation;
- 17 via read-only runtime grants and 3 via isolated pair grants;
- 0 new editor runtime grants;
- 0 new training grants.
- 16 multi-source/pair-runner tests passed;
- 3 owner-mapping encryption tests passed;
- 31 blind permission/packet/privacy/provenance tests passed.

The runtime permission chain and blind source permission chain also validated. This is implementation and permission validation, not a model-quality result.

### First controlled run attempt

The pair-generation workflow [#52614026692](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52614026692) was triggered on the research branch. It stopped at the first preflight step because both repository Actions secrets were absent/empty:
- `TORAH_BLIND_REVIEWER_PASSPHRASE`
- `TORAH_BLIND_MAPPING_PASSPHRASE`

The workflow checked this before downloading the model, compiling the server, reading source text into inference requests, or running inference. Therefore:
- no model download or inference occurred;
- no candidate pairs or blind packet were generated;
- no private mapping was generated;
- no plaintext or encrypted artifacts were uploaded;
- no ratings or quality result exist.

### Required user-side setup to resume

In the repository settings, open **Settings → Secrets and variables → Actions → New repository secret** and create these two repository secrets:
1. `TORAH_BLIND_REVIEWER_PASSPHRASE`
2. `TORAH_BLIND_MAPPING_PASSPHRASE`

Each value must be at least 20 characters; the two values must be different. Do not send either secret in chat or commit it to the repository. After both exist, the workflow can be re-triggered from **Actions → Blocker resolution — generate encrypted 20-source private blind pairs → Run workflow**, or by updating the one-time run request file.

### Current state

```
blind_evaluation_authorized_sources             = 20
pair_generation_permission_ready_sources        = 20
runtime_read_only_pair_sources                   = 17
isolated_private_blind_pair_sources              = 3
pair_runner_and_permission_CI                    = passed
owner_mapping_encryption_tests                    = passed
reviewer_packet_and_privacy_tests                 = passed
blind_encryption_secrets_configured               = false
pair_generation_workflow_run                      = stopped_before_model_execution
complete_pairs_generated                         = 0
private_blind_packet_created                      = false
private_holdout_created                           = false
human_blind_ratings_collected                     = 0
blind_quality_gate_passed                         = false
training_authorized_sources                       = 0
project_training_run_authorized                   = false
gpu_training_ready                                = unverified
training_started                                  = false
model_weights_changed                             = false
```

No change to main, production, runtime permission registries, training datasets, SFT/LoRA or model weights.


## עדכון מצב מחייב — ניסיון הפעלה שני נעצר לפני inference — 29 בדצמבר 2026

העדכון הזה גובר על כל תיאור קודם במסמך שלפיו ניסיון ההפעלה הראשון הוא הניסיון האחרון.

- Workflow: [#52614026692](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52614026692), ניסיון (attempt) **2**.
- הפעולה הופעלה מחדש בהצלחה דרך GitHub Actions, אך נכשלה באותו שלב preflight: `Require two separate encryption secrets before any model execution`.
- לוג הריצה מראה ששני משתני הסביבה היו ריקים. שמות הסודות הנדרשים הם `TORAH_BLIND_REVIEWER_PASSPHRASE` ו-`TORAH_BLIND_MAPPING_PASSPHRASE`; שניהם חייבים להיות מוגדרים, באורך של 20 תווים לפחות, ושונים זה מזה.
- הבדיקה נעצרה לפני הורדת מודל, פתרון גרסת מודל, בניית שרת llama.cpp, טעינת מקורות לבקשות inference או הרצת inference. יתר שלבי העבודה סומנו skipped.
- לא נוצרו זוגות, קובצי מועמדים, packet למעריך, מיפוי בעלים או ארטיפקט; לא נאספו דירוגים ולא התקבלה תוצאת איכות.

### שערי מצב — אחרי ניסיון 2

```
blind_evaluation_authorized_sources             = 20
pair_generation_permission_ready_sources        = 20
runtime_read_only_pair_sources                   = 17
isolated_private_blind_pair_sources              = 3
pair_runner_and_permission_CI                    = passed
owner_mapping_encryption_tests                    = passed
reviewer_packet_and_privacy_tests                 = passed
blind_encryption_secrets_configured               = false
pair_generation_workflow_run                      = stopped_before_model_execution
pair_generation_workflow_attempt                 = 2
complete_pairs_generated                         = 0
private_blind_packet_created                      = false
private_holdout_created                           = false
human_blind_ratings_collected                     = 0
blind_quality_gate_passed                         = false
training_authorized_sources                       = 0
project_training_run_authorized                   = false
gpu_training_ready                                = unverified
training_started                                  = false
model_weights_changed                             = false
```

### הצעד היחיד לשחרור החסם

בעל המאגר צריך להגדיר ב-GitHub תחת **Settings → Secrets and variables → Actions** שני Repository secrets נפרדים, עם השמות המדויקים לעיל. אין לשלוח את הערכים בצ'אט או לשמור אותם בקובץ במאגר. לאחר יצירתם אפשר להפעיל מחדש את אותו workflow דרך Actions. אין טעם לבצע retry נוסף לפני שהסודות הוגדרו.

אין שינוי ב-main, בייצור, במרשם הרשאות runtime, במאגר האימון, ב-SFT/LoRA או במשקולות המודל.
