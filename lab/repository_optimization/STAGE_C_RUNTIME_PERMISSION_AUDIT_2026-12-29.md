# בדיקה חוזרת: הרשאות שליפה ב-stage-c — 29.12.2026

> **המסמך מחליף את המסקנות הקודמות בדוח המחקר.** האזהרה על שלושה שדות חסרים ועל 18 אי-התאמות בטקסט ראיית האישור אינה תקפה ל-snapshot העדכני. הוולידטור ורשומות ההרשאה אומתו בהצלחה ב-CI #52590287579.

## תקציר

ראש ענף torah-lab-stage-c בעת הבדיקה: 2e73748ad7f25fe70da45b4dad7d2bc32f59dc34.

- נמצאו 19 הרשאות שליפה פעילות, כולן מאושרות ובהיקף read_only_exact_source_retrieval.
- 19 הרשומות תואמות ל-19 רשומות ב-JS ול-19 מזהי מקור ואישור ייחודיים. לכל הרשאה Git blob SHA תואם לקובץ ה-JS הנוכחי.
- בכל 19 הרשומות חסומות הרשאות SFT, LoRA, שכתוב, עדכון משקולות, הערכה עיוורת ו-holdout פרטי.
- חושן משפט שפ״ח:ג׳ חסום במכוון בשל סתירת זכויות מתועדת. ברכות ב׳ ע״א/משנה נשאר מחוץ למאגר כי רשומת האישור אינה שלמה.
- CI אחרון שבדק את קובצי ההרשאות והוולידטור עבר: 293/293 בדיקות Python, 95/95 בדיקות Node, ושלב אימות שרשרת ההרשאות הצליח.
- אין הרשאות אימון, אין הרשאות holdout/הערכה עיוורת מתוך מאגר השליפה, שער האיכות העיוור סגור, GPU אינו מאומת, אימון לא התחיל והמשקולות לא השתנו.

## קבצים ו-SHA נוכחיים

| קובץ | Git blob SHA |
|---|---|
| runtime_memory_permissions.jsonl | a0cadc9804ef98136b310b0a4b991ee1cb1505ab |
| approved_runtime_source_memory_data.js | 7913ea74e1638a9bdeaca9e2f89501029227bb1b |
| human_approvals.jsonl | 09d8acde9b4dbb39ea1ca52dcb54732327707015 |
| validate_runtime_memory_permissions.py | af6a774ef61ae29c26773ac2b1a9d32926967067 |
| test_runtime_memory_permissions.py | cd4b98bc0e30a9259fdf88c727e6a29e62dddb3e |
| runtime_retrieval_permission_exclusions.jsonl | 85206cd5ffbf0c6e7d79d9ac7603cd990ae9fee7 |
| PROJECT_PROGRESS_2026-12-29.md | 9346e81de3a404162fa872d5f7565b06f658a1c0 |
| HANDOFF_2026-12-29.md | 1a339a3410da507b88f0aa9ff2f015abbf801dec |

כל 19 הרשומות ב-runtime_memory_permissions.jsonl מצביעות ל-Git blob SHA 7913ea74e1638a9bdeaca9e2f89501029227bb1b, שהוא ה-SHA הנוכחי של קובץ המאגר ב-JS.

## פילוח המקורות והרישיונות

| תחום | מספר מקורות פעילים |
|---|---:|
| תנ״ך | 6 |
| תלמוד בבלי | 4 |
| תלמוד ירושלמי | 4 |
| רמב״ם | 4 |
| שולחן ערוך | 1 |
| סה״כ | 19 |

| רישיון לפי הרשומה המדויקת | מספר |
|---|---:|
| CC-BY | 4 |
| CC-BY-SA | 14 |
| Public Domain | 1 |

## החרגות ומגבלות

### חושן משפט שפ״ח:ג׳

אישור שימור נוסח למקור קיים ב-human_approvals.jsonl, אך הוא אינו הרשאת שליפה. בקשת השליפה לא הופעלה, והמקור רשום ב-runtime_retrieval_permission_exclusions.jsonl עם status=blocked_due_rights_conflict ו-scope=exclude_from_runtime_retrieval_until_rights_resolved.

Sefaria מציג Public Domain למהדורת Lemberg 1898, ואילו רשומת הספרייה הלאומית המדויקת NNL_ALEPH990020977730205171 מציגה copyright_restricted_no_license. הכרך מתואר כמכיל חומר נוסף/ביאורים; הסריקה המדויקת, שכבת גוף הטקסט והפרדת שכבות הביאור לא אומתו. אין מדובר בביטול מפורש של הסכמת המשתמש אלא בחסם זכויות עצמאי. אין להפעיל את המקור עד לפתרון הסתירה.

### ברכות ב׳ ע״א/משנה והחרגות נוספות

- ברכות ב׳ ע״א/משנה: רשומת האישור אינה שלמה דיה לבדיקות גיבוב, הסכמה ואסמכתאות; לא הופעלה.
- בראשית א׳:א׳: המשתמש החריג אותו ממחזור SFT; הרשאת השליפה הנפרדת נשארת לקריאה מדויקת בלבד.
- בראשית א׳:ג׳: מותר לשליפה בלבד, אך מסומן public_test_overlap=true; אינו מתאים ל-holdout פרטי או להערכה עיוורת.
- בכל 19 הרשאות השליפה blind_evaluation_allowed=false ו-private_blind_holdout_eligible=false.

## CI ואימות

- ריצת CI: #52590287579; נבדק commit d77a2b5749a6e7faf223c53436861f1ea0faa277.
- job python-tests הסתיים success; שלב Validate committed read-only runtime permission chain הצליח; שלב קומפילציה ובדיקות Python הצליח; בניית חבילת בקשות הרשאה הצליחה.
- job node-tests הסתיים success; בדיקות source bridge הצליחו.
- ה-HANDOFF העדכני בענף stage-c מדווח שהוולידטור אימת 19/19, ושעברו 293 בדיקות Python ו-95 בדיקות Node.
- השוואת commit בין d77a2b5… לבין ראש הענף 2e73748… מצאה שלושה commits ששינו מסמכי תיעוד בלבד: HANDOFF_2026-12-29.md, PROJECT_PROGRESS_2026-12-29.md ו-RUNTIME_RETRIEVAL_PERMISSION_REVIEW_GUIDE_2026-12-29.md. קובצי ההרשאות, JS, הוולידטור והבדיקות לא השתנו מאז ה-CI המוצלח.
- לא נמצאה ריצת CI נפרדת ל-commit התיעוד האחרון; אין שינוי קוד/נתונים מאז הריצה שבדקה את שרשרת ההרשאות.

## תיקון הממצא הקודם

הדוח הקודם טען סטטית כי ברשומת אורח חיים קי״ז:ד׳ חסרים שלושה שדות וכי טקסט ראיית האישור שונה ב-18 רשומות. ממצא זה אינו מתאר את ה-snapshot הנוכחי ואינו תקלה פתוחה. CI מאוחר יותר הפעיל את הוולידטור עצמו על קובצי ההרשאות והמקורות הנוכחיים ואימת את כל 19 הרשומות. יש להתייחס לדוח הקודם כממצא היסטורי שהתיישן, ולא כהנחיה לתיקון בענף האורכי.

## פערי השערים — ההמלצה למסלול ההמשך

| סוג שימוש | מצב נוכחי |
|---|---:|
| שליפה מדויקת לקריאה בלבד | 19 מורשים |
| שימוש ב-holdout פרטי מתוך הרשאות השליפה | 0 מורשים |
| הערכה עיוורת מתוך הרשאות השליפה | 0 מורשים |
| החלטות זכויות אימון | 14 pending;‏ 0 מאושרות |
| הרשאות אימון | 0 |

קובץ training_rights_decisions.jsonl כולל 14 החלטות, כולן pending ו-training_authorized=false: תנ״ך 5, בבלי 4, ירושלמי 4 ושולחן ערוך 1.

נדרשים לפחות 20 מקורות מזווגים להערכה עיוורת, אך הוספת הרשאת שליפה מספר 20 אינה פותרת את שער ההערכה: כל 19 הרשאות השליפה הקיימות אוסרות שימוש בהערכה עיוורת וב-holdout פרטי. נדרשות הרשאות נפרדות ומפורשות להערכה, לצד holdout פרטי חדש ומוגן. יש לסגור בנפרד את זכויות האימון. אין להסיק מאחת ההרשאות על האחרות.

## שערים קובעים

```
runtime_retrieval_authorized_sources = 19
private_blind_holdout_eligible_sources = 0
blind_evaluation_allowed_sources = 0
training_authorized_sources = 0
project_training_run_authorized = false
blind_quality_gate_passed = false
gpu_training_ready = false
training_started = false
model_weights_changed = false
overall_project_progress = 43%
```

## גבולות

הבדיקה בוצעה לקריאה בלבד בענף torah-lab-stage-c. המסמכים מתעדכנים בענף המחקר בלבד. לא שונו stage-c,‏ main,‏ production, workflows, מקורות, הרשאות, secrets, checkpoints או משקולות. לא נפתח test/answer key, לא הופעל inference ולא בוצע אימון. אין PR או merge.