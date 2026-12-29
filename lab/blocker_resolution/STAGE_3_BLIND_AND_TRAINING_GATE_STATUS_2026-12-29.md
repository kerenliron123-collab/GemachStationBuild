# שלב 3 — מצב הערכה עיוורת ושער אימון מבוקר
תאריך עדכון: 29 בדצמבר 2026  
ענף מחקר: `torah-lab-blocker-resolution`  
אין שינוי ב-`main`, בסביבת הייצור, במאגר האימון או במשקולות.

## החלטה תמציתית

**שער ההערכה העיוורת עדיין סגור; שער האימון המבוקר עדיין סגור.**  
הושלמו בדיקות הרשאות, פרטיות ומבנה. לא נוצרו זוגות חדשים, לא נוצר holdout, לא נאספו דירוגים אנושיים ולא בוצע inference בהרצה החדשה.

## מה עבר

- מרשם ההרשאות כולל 20 רשומות שאושרו להערכה עיוורת פרטית בלבד.
- צומת ההרשאות ליצירת זוגות מאומת: 17 מקורות עם הרשאת שליפה מדויקת לקריאה בלבד ועוד 3 מקורות רמב"ם עם הרשאה צרה למאגר ניסוי מבודד בלבד.
- אין הרחבה של הרשאות העורך או של הרשאות SFT/LoRA עקב ההרשאות האלה.
- CI להרשאות ולפרטיות עבר: [run #52613935517](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52613935517). הבדיקות כללו אימות צומת 20 המקורות, בדיקות מריץ הזוגות, הפרדת מפתח המיפוי והצפנת דף המעריך; 31 בדיקות יחידה/אבטחה עברו בלוג הריצה.
- תכנון ההרצה קובע ששתי הזרועות יהיו זהות בכל פרמטר מלבד הזיכרון, לרבות `strict_source_fidelity`; אין לשנות זאת.

## מה לא הושלם — הערכה עיוורת

### ניסיון יצירת הזוגות

ה-workflow [run #52614026692](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52614026692), ניסיון 2, נעצר בשלב preflight לפני הורדת המודל ולפני inference. שני GitHub Repository Secrets הנדרשים היו ריקים/חסרים:

- `TORAH_BLIND_REVIEWER_PASSPHRASE`
- `TORAH_BLIND_MAPPING_PASSPHRASE`

לכל אחד נדרשים לפחות 20 תווים, והערכים חייבים להיות שונים. אין להדביק אותם בצ'אט או לשמור אותם בקובץ במאגר. משום שהבדיקה נעצרה לפני inference, לא נוצרו זוגות, packet, מיפוי פרטי או artifacts — מוצפנים או גלויים.

### הפרדת holdout מנתוני אימון

ביקורת split [BLIND_PAIR_COMPLETENESS_TRAIN_SPLIT_AUDIT_2026-12-29.md](./BLIND_PAIR_COMPLETENESS_TRAIN_SPLIT_AUDIT_2026-12-29.md) מצאה חפיפה מוכחת של ארבעה מקורות תנ"ך ל-train/validation של מאגר Tanach.us:

- בראשית א׳:א׳
- יחזקאל כ״ז:י״א
- ירמיהו ל״ח:י׳
- ישעיהו י״א:י״ד

בארטיפקט train+validation נמצאו 8 דוגמאות בשני ניסוחי prompt לכל אחד מארבעת המקורות. נמצאה גם אי-התאמה: בראשית א׳:א׳ מופיע בפועל ב-train למרות שקיימת החרגת SFT מפורשת. אין להכניס את ארבעת המקורות האלה ל-holdout עיוור חדש כל עוד הם נמצאים במחיצות האימון/validation; יש לתקן את בונה המאגר או לבחור מקורות holdout חלופיים ולוודא את ההפרדה.

הצלבה מדויקת נוספת בין מרשם 20 הרשאות ה-blind לבין 14 רשומות `training_rights_decisions.jsonl` מצאה **12 מקורות משותפים**. מריץ SFT `adapt_training_corpus_to_sft.py` בונה אינדקס של `train` ו-`validation` בלבד, ומסמן התאמה רק כאשר מראה המקום, התחום, המהדורה, הרישיון והטקסט המלא זהים; ה-preflight האחרון [#52614563785](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52614563785) דיווח 15 התאמות מלאות כאלה. 12 המקורות המשותפים למרשם blind הם:
- תנ"ך: יחזקאל כ״ז:י״א, ישעיהו י״א:י״ד, ירמיהו ל״ח:י׳.
- בבלי: יומא ל״ח ע״א:ו׳, ברכות ל״ו ע״ב:י״ז, סנהדרין ז׳ ע״א:ח׳, חולין צ״ד ע״א:ז׳.
- ירושלמי: תרומות י״א:ד׳:ג׳, סוכה ב׳:ז׳:א׳, פסחים ו׳:א׳:ט״ז, בבא קמא ה׳:ב׳:ב׳.
- שולחן ערוך: אורח חיים קי״ז:ד׳.

בנוסף, בראשית א׳:א׳ מופיע פעמיים ב-`train` של ארטיפקט Tanach.us למרות החרגת SFT מפורשת. לכן **13 מתוך 20 מקורות ה-blind כבר הוכחו כחופפים ל-train/validation**. שבעת מקורות הרמב"ם הנותרים לא הוכחו כולם כנקיים מול כל מאגרי train/validation: ארבעה נכללו בביקורת קודמת של corpus מסוים, ושלושת דפי הרמב"ם החדשים דורשים הצלבה מלאה נוספת. אין לסמן אף אחד מהשבעה כ-holdout נקי לפני השלמת אותה בדיקה.

הפתרון האפשרי הוא לשמור את 20 המקורות כ-holdout קבוע ולהוציא כל התאמה שלהם מ-`train` ומ-`validation` לפני יצירת חבילת ההערכה, וכן להוסיף בדיקת fail-closed שתמנע כניסה שלהם ל-dataset עתידי. משום שלא התחיל אימון ולא השתנו משקולות, עדיין ניתן לבצע את ההפרדה לפני כל עדכון משקולות.

### סיכום ההערכה

- זוגות מקור חדשים ומאומתים: **0**.
- holdout פרטי חדש: **לא נוצר**.
- דירוגים אנושיים חדשים: **0**.
- שער איכות עיוור: **לא עבר**.

נדרשים לפחות 20 מקורות ייחודיים עם זוג baseline/memory מלא לכל מקור, דירוג אנושי עיוור, הפרש ממוצע חיובי ב-`quality_score`, וגבול תחתון חיובי של רווח סמך bootstrap 95%. תוצאות קודמות משני מקורות בלבד היו שליליות במדד המשולב ואינן יכולות להחליף את ההערכה החדשה.

## מצב שער האימון

### זכויות אימון לפי מקור

בדיקת שער הזכויות האחרונה הצליחה טכנית ב-[run #52614563785](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52614563785), אך תוצאתה הייתה:

- מצב: `blocked_no_training_authorizations`.
- רשומות פעילות בתור הזכויות: 15.
- התאמות למאגר train/validation: 15.
- מקורות שעדיין ממתינים לזכויות אימון: 15.
- דוגמאות כשירות לאימון: 0.
- יצירת dataset: לא בוצעה.
- אימון ושינוי משקולות: לא בוצעו.

אישור לשימור העתק מדויק ואישור להערכה עיוורת אינם הרשאת SFT/LoRA. כל אחד מ-15 המקורות חייב החלטת זכויות נפרדת המתייחסת למקור, למהדורה, ל-SHA-256, לרישיון ולייחוס.

### חריגת מקור עם הרשאת מפרסם

קיימת הרשאת מפרסם כתובה ל-Tanach.us עבור snapshot מדויק בלבד: UXLC 2.6 build 27.7, ל-39 קובצי ספרים לא מסומנים. ההרשאה כוללת SFT, LoRA ועדכון משקולות, שימוש מסחרי והפצת מודל, בכפוף לייחוס המקור. היא אינה חלה על גרסאות Sefaria היסטוריות שלא הותאמו לאותו snapshot. גם במסמך זה שער הפרויקט נשאר סגור: לא נוצר dataset, לא התקבל שער איכות עיוור, ו-`project_training_run_authorized=false`.

הסכמה כללית של המשתמש לאימון משקולות בסביבת המחקר כבר ניתנה בנפרד; היא אינה מחליפה אישורי זכויות פרטניים או את שער האיכות העיוור.

### GPU

בדיקת Kaggle GPU [run #52472679645](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52472679645) הצליחה באימות החשבון, במכסת GPU ובשליחת ה-kernel, אך ה-kernel עצמו נכשל: `nvidia_smi_output=FileNotFoundError`, `cuda_available=false`, `gpu_device_count=0`. בדיקת מצב קריאה בלבד [run #52472866255](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52472866255) הסתיימה בהצלחה ולא מצאה kernel פעיל. לכן אין הוכחה שה-GPU עובד בפועל, ו-`gpu_training_ready=false`.

## שערים לפני אימון מבוקר

1. להשלים ביקורת חפיפה מלאה ולבחור 20 מקורות holdout נקיים, או לבנות מחדש train/validation ללא מקורות ה-holdout; לתקן את אי-ההתאמה של בראשית א׳:א׳.
2. להגדיר ב-GitHub Settings → Secrets and variables → Actions את שני סודות ההצפנה הנפרדים לעיל. רק לאחר תיקון רשימת ה-holdout יש להפעיל את workflow הזוגות.
3. להפיק 20 זוגות מלאים, לאמת שלמות, ליצור packet ומיפוי מוצפנים בנפרד, ולאסוף דירוגים אנושיים עיוורים.
4. לחשב scorecard ולפתוח את שער האיכות רק אם כל התנאים שנקבעו מראש עברו.
5. לקבל החלטות זכויות אימון נפרדות למקורות שייכנסו בפועל ל-dataset; להשתמש רק במקורות שהרישיון/האישור המדויק שלהם מאפשר אימון.
6. להשלים בדיקת GPU שמוכיחה נוכחות CUDA והפעלת חישוב קצרה בפועל. רק אחר כך ניתן להפעיל אימון מבוקר בענף המחקר.

## מצב מכונה

```
blind_permission_records                  = 20
pair_generation_permission_ready_sources = 20
complete_new_pair_sources                 = 0
private_blind_holdout_created             = false
new_human_blind_ratings                   = 0
blind_quality_gate_passed                 = false
training_rights_queue_records             = 15
training_authorized_sources               = 0
eligible_training_examples                = 0
project_training_run_authorized            = false
gpu_training_ready                         = false
training_started                           = false
model_weights_changed                      = false
production_or_main_changed                 = false
```

## הצעד הבא הממוקד

לא לבצע retry להרצת הזוגות עם רשימת המקורות הנוכחית. תחילה להשלים split-isolation ולבחור 20 מקורות holdout נקיים; במקביל יש להגדיר את שני סודות ההצפנה ב-GitHub בלי לחשוף אותם בצ'אט. לאחר מכן ניתן להריץ את ה-workflow המוצפן, לאסוף דירוגים ולחשב את שער האיכות.


## עדכון לאחר בדיקה חוזרת — 29 בדצמבר 2026, 23:xx

### ניסיון יצירת הזוגות — attempt 3

Workflow [#52614026692](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52614026692) הופעל מחדש, והסטטוס האחרון שנקרא הוא `in_progress`, ניסיון 3.

שלבים שעברו:
- שני סודות ההצפנה נמצאו תקינים ונפרדים; בדיקת האורך וההפרדה עברה.
- אימות הרשאות blind, runtime וההרשאות הצרות ל-3 מקורות הרמב"ם עבר.
- גרסת מודל DictaLM הכמותי הורדה וננעלה ל-revision קבוע.
- גרסת llama.cpp ננעלה ל-commit `70138320ccbce7c21f6a59cb34c2d01f786dbbbe`.

השלב הפעיל בבדיקה האחרונה: `Build or reuse local CPU llama-server`. שלבי הפעלת שרת המודל, יצירת הזוגות, יצירת packet, הצפנה והעלאת artifacts עדיין לא החלו. בשלב הבדיקה האחרון:
- זוגות מלאים: 0 מאומתים.
- אין packet או מיפוי.
- אין דירוגים.
- אין artifacts מההרצה.

### חסם קריטי: ההרצה הנוכחית אינה אוכפת הפרדת Train/Validation

בדיקת workflow בקומיט ההרצה `a7b2b108f472ef928cfa07eb29bba2a497c8d480` מראה ששלב ה-preflight מאמת את צומת 20 ההרשאות, אך אינו בודק חפיפה מול train/validation או את קובץ מועמדי ה-holdout. לכן אין לראות ב-20 הזוגות האפשריים תוצאה של holdout נקי.

הצלבת המקורות הקודמת מצאה ש-13 מתוך 20 המקורות המיועדים חופפים למקורות שנכללו בנתוני train/validation שנבדקו. אם ההרצה הנוכחית תפיק זוגות, יש לסמן אותם כתוצר ניסוי/אבחון בלבד ולא להשתמש בהם כדי לפתוח את שער האיכות, עד להשלמת split-isolation ובדיקה חוזרת.

### מסלול חלופי מוצע למקורות Tanach.us

נמצא manifest בשם `TANACH_US_HOLDOUT_CANDIDATE_MANIFEST_2026-12-29.json` עם שלושה מועמדים מדויקים מ-UXLC 2.6 build 27.7:
- דברים ו׳:ה׳
- תהלים קי״ט:קה
- מלכים א׳ י״א:י׳

שלושתם נמצאים כרגע ב-train, כל אחד בשתי שורות prompt. ה-manifest מסומן `proposed_pending_separate_user_approval`; הוא אינו מעניק הרשאת holdout, אינו מסיר נתונים, ואינו מאפשר inference. נדרשים אישור נפרד לכל מקור, הוצאה של שש השורות מ-train/validation, build חדש ו-preflight המאשר אפס חפיפה, לפני שימוש בהם בהערכה.

### התקדמות באישור וב-preflight לאימון

בענף הנפרד `torah-lab-project-training-authorization-20261229` נוסף מסמך הרשאת פרויקט מאומת:
- אישור המשתמש להרצת SFT/LoRA בענף מחקר בלבד קיים.
- רשימת המקורות המורשים לאימון כוללת מקור אחד בלבד: Tanach.us UXLC 2.6 build 27.7, ובדיוק 39 קובצי הספר הלא-מסומנים שבארכיון המאומת.
- מקורות ה-blind הפרטיים אינם מורשים לאימון; שאר המקורות עדיין מחייבים החלטת זכויות נפרדת.
- `start_training_immediately=false`; נדרש מעבר איכות ו-GPU לפני הפעלה.

Workflow [#52616484465](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52616484465) עבר בהצלחה ויצר artifact `tanach-us-uxlc-sft-train-validation`, ID `18184602592`:
- 39 קובצי ספר, 929 פרקים ו-23,213 פסוקים.
- 46,426 דוגמאות: train ‏37,190; validation ‏4,774; test ‏4,462.
- ה-artifact שנמסר כולל train ו-validation בלבד; תוכן test לא נכלל ולא נקרא לאימון.
- המאמן דיווח `sft_training_preflight_passed` ו-`project_training_run_authorized=true` עבור מקור Tanach.us המדויק בלבד.
- `training_started=false`, `model_weights_changed=false`.
- האימון נשאר חסום עד שער איכות חיובי ו-GPU/CUDA מאומת עם לפחות 8 GiB VRAM פנוי, וכן SHA קבוע למודל.

בדיקת GPU קודמת נשארה כישלון: `nvidia_smi_output=FileNotFoundError`, `cuda_available=false`, `gpu_device_count=0`. לא נמצאה ריצה מאוחרת יותר שהפכה את תוצאת ה-GPU.

## סטטוס עדכני מתוקן

```
blind_permission_records                  = 20
pair_generation_permission_preflight      = passed
pair_generation_attempt                   = 3
pair_generation_workflow                  = in_progress
pair_generation_current_step              = build_cpu_llama_server
model_download_and_revision_pin           = passed
complete_new_pair_sources                 = 0
train_validation_overlap_known_sources    = 13
current_pair_workflow_checks_split        = false
private_blind_holdout_validated            = false
human_blind_ratings                        = 0
blind_quality_gate_passed                 = false
project_training_authorized_tanach_only    = true
project_training_source_count              = 1
tanach_sft_dataset_preflight               = passed
training_started                           = false
model_weights_changed                      = false
gpu_training_ready                         = false
main_or_production_changed                 = false
```

**החלטת עבודה:** אין להחשיב את ההרצה הנוכחית כהערכה עיוורת תקפה גם אם תסתיים בהצלחה טכנית. יש להשלים בדיקת split-isolation ולהפיק חבילת הערכה נקייה לפני חישוב scorecard או פתיחת שער האימון.
