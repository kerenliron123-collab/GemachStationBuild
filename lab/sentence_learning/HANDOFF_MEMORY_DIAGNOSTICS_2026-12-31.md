# העברת מצב — אבחון זיכרון המקורות והיערכות לניסוי הבא

תאריך: 31 בדצמבר 2026  
מאגר: `kerenliron123-collab/GemachStationBuild`  
ענף עבודה: `torah-ws2-memory-diagnostics-20261231`  
ענף בסיס: `torah-ws2-blind-review-packet-20261231`

## החלטת מצב

<badge>BLOCKED — אין ניסוי חדש</badge>

הניסוי הקודם הסתיים וננעל: 20 זוגות, 12/20 Baseline ו-17/20 Memory בהעתקה מדויקת. רווח הסמך להפרש ההעתקה היה חיובי, אך רווח הסמך להעדפה עיוורת כלל אפס; לכן PASS להעתקה מדויקת בלבד ו-BLOCKED לאיכות הכוללת.

לא בוצע inference נוסף, לא הופעל GPU, לא בוצע SFT/LoRA ולא שונו משקולות. 20 המקורות הקודמים מוחרגים לחלוטין מאימון ומכל מבחן עיוור חדש.

## מה נעשה בענף הזה

1. נבדקו שלושת ה-artifacts המקוריים והצלבתם מול דוחות 20 הזוגות.
2. נותחו חמשת מקרי Memory-only ושלושת מקרי הכשל המשותף.
3. אותרו ותוקנו:
   - דריסת duplicate `approval_id` בבחירת מקורות Python.
   - דריסת duplicate `source_id`/`approval_id` בשליפת הדפדפן.
   - חוסר החלה של דגלי החרגה מ-Blind על כל סוגי רשומות הזיכרון.
4. נוספו דוחות `strict_fidelity_diagnostics` שמבדילים בין abstention, חסימת Fidelity, העתק מדויק שכבר קיים בזיכרון ושמירה ל-review.
5. נוספו בדיקות יחידה/רגרסיה למקרי כפילות, הרשאות, abstention סותר וחסימת פלט לא מדויק.
6. נוסף workflow CI מקומי ל-Node/Python בלבד; הוא אינו מפעיל GPU ואינו מבצע inference.

## קבצים מרכזיים

- `lab/sentence_learning/MEMORY_RETRIEVAL_DIAGNOSTIC_2026-12-31.md` — דוח אבחון מלא.
- `lab/sentence_learning/NEXT_BLIND_CONFIRMATORY_PROTOCOL_2026-12-31.md` — פרוטוקול נעול מראש ל-60 זוגות.
- `lab/sentence_learning/approved_source_retrieval.js`
- `lab/sentence_learning/approved_source_retrieval.test.cjs`
- `lab/sentence_learning/run_multi_source_memory_experiment.py`
- `lab/sentence_learning/test_multi_source_memory_experiment.py`
- `lab/sentence_learning/run_approved_memory_experiment.py`
- `lab/sentence_learning/test_approved_memory_experiment.py`
- `.github/workflows/torah-memory-retrieval-regressions.yml`

## מקורות והרשאות

אין כרגע 60 מקורות חדשים בעלי הרשאות inference ו-Blind מלאות לניסוי הבא.

מועמדים לבדיקה בלבד:
- שמות כ׳:א׳ — נבדקו בעבר metadata וטקסט מדויק בלבד; צריך אישור inference/Blind נפרד ובדיקת overlap חוזרת.
- ירושלמי מועד קטן א׳:ז׳:ג׳ — נבדקו בעבר metadata וטקסט מדויק בלבד; נדרשת השלמת רישוי והרשאות inference/Blind.
- 13 מועמדי רמב״ם בתלמוד תורה, עבדים, תפילה וברכת כהנים — חלק מאימותי הצילום/עמוד/מהדורה עדיין pending.
- סריקות Romm/‏Duke — עמודים וזכויות שימוש אוטומטי עדיין pending; לא לבצע scraping.
- Koren/Sefaria ו-De Gruyter — לא התקבל אישור מהותי מלא לשימוש הנדרש.

בבא מציעא כ״ז ע״א:א׳ מוחרג בשל `public_test_overlap=true`. שתי הרשומות הנוספות בראשית א׳:א׳ ואורח חיים קי״ז:ד׳ חופפות לניסוי הקודם ומוחרגות.

## CI ובדיקות

ה-workflow מוגבל לבדיקות מקומיות:
- Node test ל-retriever ולמאגר הזיכרון המאושר;
- Python fake-client tests לבחירת מקורות, strict fidelity, abstention ודוחות;
- `py_compile` למודולים הרלוונטיים.

**אומת:** GitHub Actions run `53002980116` הסתיים בהצלחה. כל שלבי ה-job עברו; בדיקות Node עברו, קומפילציית Python עברה ו-72 בדיקות Python הסתיימו ב-`OK`. ההרצה הראשונה (`53002606105`) נכשלה בבדיקות Node עקב fixtures עם מזהי אישור כפולים וציפייה ישנה ל-20 רשומות; תוקנו fixtures והציפייה ל-25 רשומות, ולאחר מכן ריצת CI עברה. לא בוצעו inference או GPU.

## חסמים

1. יש להשלים הרצת CI על הענף החדש ולאמת שאין regression במאגר הזיכרון הקיים.
2. יש לאתר ולאמת 60 מקורות עצמאיים חדשים ב-5 תחומים.
3. לכל מקור דרושות הרשאות נפרדות לשימור מקור, אחזור, inference והערכה עיוורת, עם SHA והיקף/תוקף מוגדרים.
4. יש לנעול את טופס A/B החדש ואת מפתח המיפוי לפני inference.
5. אין לשנות את שערי PASS/BLOCKED אחרי חשיפת התוצאות.

## הצעד הבא

להשלים CI ולסגור את רשימת המקורות החדשים והרשאותיהם. רק לאחר מכן, ורק בעקבות אישור מפורש להרצת inference מוגבלת, ניתן יהיה להפיק חבילת A/B עיוורת חדשה.

## גבולות עבודה

- `main` לא שונה.
- אין merge.
- אין שינוי קוד ייצור.
- אין אימון, LoRA או שינוי משקולות.
- אין שימוש ב-20 המקורות/התוצאות הישנים לצורכי אימון או מבחן עיוור חדש.
