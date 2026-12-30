# שער ההערכה העיוורת — מצב והצעד הבא
תאריך: 30 בדצמבר 2026
ענף: `torah-ws3-gpu-runtime-20261230`

## תוצאה טכנית
- בדיקת טעינת DictaLM על שני כרטיסי Kaggle T4x2 עברה: דוח `status=passed`, שני כרטיסי Tesla T4, FP16, אפס שגיאות מפתחות, כל הפרמטרים על כרטיס היעד וקפואים.
- ראיית ההרצה: [Diagnostic run 52832771568](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52832771568).
- הדוח נשמר ב-`lab/sentence_learning/evidence/dictalm-t4x2-readonly-load-2026-12-30.json`.
- לא נטענו train/validation/blind, לא נוצר Trainer/optimizer/adapter, לא בוצע forward/training ולא שונו משקולות.

## בדיקת מועמדי Blind קיימים
- מרשם ההרשאות מכיל 17 אישורים נפרדים ל-`private_blind_evaluation_only`: 4 תנ״ך, 4 בבלי, 4 ירושלמי, 1 שולחן ערוך ו-4 רמב״ם.
- בבדיקת חפיפה קודמת, 13 מתוך 17 נמצאו חופפים ל-Train/Validation; ארבעת מקטעי הרמב״ם היו היחידים שנשארו ללא חפיפה ידועה בגרסת המאגרים שנבדקה.
- ארבעת מקטעי הרמב״ם הם:
  - Mishneh Torah, Appraisals and Devoted Property 4:28
  - Mishneh Torah, Second Tithes and Fourth Year's Fruit 7:2
  - Mishneh Torah, Sales 19:1
  - Mishneh Torah, One Who Injures a Person or Property 3:11
- כל ארבעת המקורות מחזיקים בהרשאת Blind נפרדת ומאומתת; ההרשאה אינה כוללת retrieval, SFT, LoRA, rewriting או שינוי משקולות.

## חסם הפרטיות שנמצא
- ארבעת זוגות baseline/memory כבר נוצרו בניסוי קודם ונכללו בארטיפקט ציבורי של מאגר GitHub ציבורי: [run 51652592224 / artifact 17796591186](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/51652592224).
- בדיקת הארטיפקט מראה שהקובץ `multi-source-memory-experiment.json` מכיל את שני הזרועות ואת מיפוי המקור/הניסוי; נוסף לכך, `human_blind_ratings_collected=false`.
- לכן, למרות שהמקורות נקיים מחפיפת Train/Validation ומחזיקים בהרשאת Blind, הזוגות שכבר נחשפו אינם מתאימים כחבילת Blind חדשה וסודית. אין למחזר אותם לטענת איכות עיוורת.
- דוח ההערכה האנושית הקודם כולל שני מקורות בלבד, הפרש איכות `-0.6667` ורווח סמך 95% `[-1.3333, 0]`; הוא אינו עובר את שער האיכות.

## שערים שאינם פתוחים
- 14 החלטות זכויות אימון נפרדות עדיין `pending`; 0 מהן `training_authorized=true`.
- במסלול Tanach.us UXLC 2.6 build 27.7 קיימת הרשאת מפרסם להכנת מאגר; מאגר train/validation כבר נבנה בעבר, אבל `project_training_run_authorized=false` ו-`blind_quality_gate_passed=false`.
- נדרשים לפחות 20 מקורות מזווגים בדירוג עיוור, שיפור ממוצע חיובי וגבול תחתון חיובי ב-bootstrap 95% CI.
- לא הופעל אימון, לא נטענו נתוני blind ולא שונו משקולות.

## הצעד הבא
1. לוודא שקיימים שני GitHub Actions Secrets נפרדים: `TORAH_BLIND_REVIEWER_PASSPHRASE` ו-`TORAH_BLIND_MAPPING_PASSPHRASE`; כל אחד באורך 20 תווים לפחות, ושונים זה מזה.
2. להפיק חבילת A/B חדשה ומוצפנת ממקורות נקיים שלא נחשפו, ולשמור את מפתח המיפוי מוצפן בנפרד. אין להעלות packet גלוי או key גלוי למאגר הציבורי.
3. להשלים עד 20 זוגות נקיים לפחות, לקבל דירוגים אנושיים עיוורים, ולהפעיל את scorecard. רק לאחר מעבר השער ואישור פרויקט נפרד ניתן לשקול אימון.



## איתור מועמדים חדשים מ-Tanach.us — ממתין לאישור משתמש

- נבחרה אקראית קבוצה של 20 פסוקים מ-20 ספרים שונים מתוך רשומת הפסוקים של UXLC 2.6 build 27.7.
- כל 20 המועמדים נמצאים במחיצת test-only הישנה; בבדיקת split-level לא נמצאה חפיפה עם Train או Validation.
- לכל 20 הרשומות אומת מחדש SHA-256 של מקטע ה-XML המקורי מול אינדקס המקור; 0 רשומות Ketiv/Qere נכללו.
- פרקי המקורות שנעשה בהם שימוש בהערכות קודמות הוחרגו מהבחירה.
- חשוב: מחיצת ה-test הישנה והאינדקס שלה פורסמו בעבר ולכן אין להציגם כמבחן סודי חדש. רשימת 20 הבחירות האקראיות עצמה נשמרת מחוץ למאגר הציבורי עד להחלטה.
- קובץ המועמדים הפרטי מכיל מראי מקום, record_id וגיבובי XML בלבד; הוא אינו מכיל טקסט פסוקים. סטטוס: `pending_user_decision`.
- טרם הופקו פלטי מודל, זוגות baseline/memory או חבילת Blind. אין בכך הרשאת inference, retrieval, rewriting, SFT/LoRA או שינוי משקולות.
- נדרשת הסכמה מפורשת ונפרדת לשימוש מוגבל ב-20 המקטעים: קריאה חד-פעמית של הנוסח המאושר, הרצת DictaLM במצב `strict_source_fidelity` (החזרה מדויקת או הימנעות בלבד), יצירת זוגות להשוואה והערכה אנושית עיוורת פרטית; ללא אימון, ללא שינוי משקולות וללא פרסום הפלטים או מפתח המיפוי.
- תשתית סודיות ההערכה מוכנה: run [52834858951](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52834858951) הצליח ואימת שני Secrets נפרדים, את 17 הרשאות ה-Blind ואת 20 בדיקות הכלים.
