# בדיקת הרחבת מקורות להערכה עיוורת — 29 בדצמבר 2026

## מטרת הבדיקה
לאתר שלושה מקורות אפשריים נוספים כדי להרחיב את קבוצת 17 המקורות שכבר אושרו להערכה עיוורת פרטית. הבדיקה הנוכחית היא בדיקת קטלוג, מהדורה ורישוי בלבד. היא אינה יוצרת הרשאות שימוש, אינה מאשרת מקור לשימור, ואינה מתירה יצירת תשובות מודל.

## מצב מאומת
- קיימות 17 הרשאות פעילות ונפרדות ל-`private_blind_evaluation_only`.
- לכל 17 המקורות נשמרו נעילות: אין הרשאת שליפה כללית, שכתוב, SFT, LoRA או עדכון משקולות.
- תור המקורות הקיים אינו מספק שלושה מקורות נוספים נקיים שאפשר להפעיל מיד:
  - חושן משפט 312:14 ו-34:34: אין אישור שימור מקור; קיימים פער התאמה טכניים מול רשומת המקור, והוכחה סותרת לגבי הרישוי של מהדורת למברג 1898.
  - חושן משפט 388:3: קיים אישור שימור נוסח, אך נשארה סתירת רישוי בין תווית Public Domain ב-Sefaria לבין רשומת NLI המקושרת שמציינת זכויות יוצרים וללא רישיון שימוש.
  - בראשית 31:39 ובראשית 1:3 נשארים מוחרגים מה-holdout החדש בגלל שימוש קודם/חפיפה למבחן ציבורי.
- שני הפריטים החסרים באישור מקור אינם ניתנים לקידום אוטומטי. אין לשנות את החלטות המקור או את הרשאות ה-Blind על סמך בדיקת הקטלוג בלבד.

## שלושה מועמדים לבדיקה מדויקת — עדיין לא מאושרים

| מזהה מוצע | מראה מקום | מהדורה/גרסה מדויקת | ראיית רישוי וייחוס ראשונית | סטטוס |
|---|---|---|---|---|
| CAND-EXODUS-20-1 | שמות כ׳:א׳ (Exodus 20:1) | `Miqra according to the Masorah` | Sefaria מציג את גרסת MAM כמקור מוויקיטקסט וברישיון CC-BY-SA; יש לאמת את רשומת הגרסה המדויקת עבור המיקום המבוקש ואת קישור הייחוס לפני אישור. | מועמד; דורש שליפה מדויקת ואימות |
| CAND-BM-27A-1 | בבא מציעא כ״ז ע״א, קטע 1 | `Wikisource Talmud Bavli` | דף Sefaria המכוון לגרסה זו מציג מקור `he.wikisource.org` ורישיון CC-BY-SA. | מועמד; דורש שליפה מדויקת ואימות |
| CAND-YER-MK-1-7-3 | ירושלמי מועד קטן א׳:ז׳:ג׳ | `The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015` | דף Sefaria מציג את המהדורה העברית, מקור NLI ורישיון CC-BY. יש לאמת את רשומת NLI המדויקת ואת פרטי הייחוס של המיקום עצמו. | מועמד; דורש שליפה מדויקת ואימות |

### דפי ראיות שנבדקו
- שמות כ׳:א׳, גרסת MAM: https://www.sefaria.org/Exodus.20.1?lang=bi&vhe=hebrew%7CMiqra_according_to_the_Masorah&with=About
- פרטי גרסת MAM ורישיון CC-BY-SA ב-Sefaria: https://www.sefaria.org/Exodus.13.18?lang=he&vhe=hebrew%7CMiqra_according_to_the_Masorah&with=About
- מסמך Sefaria למבנה גרסאות ורישוי: https://developers.sefaria.org/reference/tutorial-dvar-torah-outliner
- בבא מציעא כ״ז ע״א: https://www.sefaria.org/Bava_Metzia.27a.1?lang=bi&vhe=hebrew%7CWikisource_Talmud_Bavli&with=About
- ירושלמי מועד קטן א׳:ז׳:ג׳: https://www.sefaria.org/Jerusalem_Talmud_Moed_Katan.1.7.3?lang=bi&with=About
- גרסאות ירושלמי מועד קטן ב-Sefaria: https://www.sefaria.org/Jerusalem_Talmud_Moed_Katan?tab=versions
- הנחיות Sefaria: לכל גרסת טקסט רישיון משלה; היעדר רישיון מסומן אינו אימות זכויות: https://help.sefaria.org/hc/en-us/articles/18490043237148-How-to-Find-and-Understand-Licensing-or-Copyright-Information

## בדיקת חפיפה ראשונית
שלושת מראי המקום המוצעים אינם מופיעים בקובצי `initial_test_sources.jsonl` או `expanded_test_sources.jsonl`, ולא נמצאו ברשומות המוכרות של ההערכה מ-23 בדצמבר. זו בדיקה ראשונית בלבד. לפני הכנסתם ל-holdout חובה להריץ בדיקת חפיפה מלאה מול כל מאגרי הבדיקות, הדוחות, זוגות ההשוואה, טקסטי המקור שכבר שימשו ומזהי SHA-256. אין לפתוח מפתח תשובות או תוכן holdout סודי במהלך הבדיקה.

## מה לא בוצע
- לא נשלף טקסט מלא של אף אחד משלושת המקורות לתוך המאגר.
- לא חושב SHA-256 חדש ולא נוצרו רשומות מקור חדשות.
- לא נוצרו בקשות אישור, הרשאות שליפה, הרשאות הערכה עיוורת או הרשאות אימון.
- לא נוצרו זוגות baseline/memory, לא בוצע inference ולא נוצרה חבילת Blind.
- לא שונו הרשאות 17 המקורות הקיימים, קובצי המקור או משקולות המודל.

## הצעד הבא המותר
נדרשת הסכמה נפרדת, מוגבלת לשלושת המיקומים בטבלה, לשליפת הטקסט המדויק והמטא-נתונים לצורך בדיקת מראה מקום, מהדורה, SHA-256, התאמת נוסח, רישיון וייחוס בלבד (`source_metadata_and_exact_text_verification_only`). הסכמה זו לא תאפשר שימוש בהערכה עיוורת; לאחר אימות מוצלח תוגש בקשה נפרדת להרשאת `private_blind_evaluation_only` לכל מקור. יצירת מועמדי מודל/זוגות baseline-memory תדרוש אישור נפרד נוסף.

## שערים קבועים
```
active_blind_evaluation_permissions = 17
new_candidate_source_permissions   = 0
blind_holdout_created              = false
blind_packet_created               = false
blind_quality_gate_passed          = false
model_inference_for_new_candidates = false
training_authorized_sources        = 0
gpu_training_ready                 = false
training_started                   = false
model_weights_changed              = false
```
