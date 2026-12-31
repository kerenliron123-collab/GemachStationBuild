# פרוטוקול ניסוי עיוור חדש — זיכרון מקורות מול Baseline — טיוטה נעולה מראש

## מטרת הניסוי

לבדוק אם מנגנון Memory משפר העדפת משתמש ואיכות כוללת בהעתקה/שימור של מקורות תורניים, מעבר ליתרון שכבר נמדד במדד ההעתקה המדויקת במדגם קודם.

זהו פרוטוקול עתידי בלבד. הוא אינו הרשאת מקור, הרשאת אחזור, הרשאת inference, הרשאת Blind או הרשאת אימון.

## הפרדה מן הניסוי הקודם

- כל 20 המקורות שנכללו ב-`Run 52849503119`, `52851396279`, `52920007900` מוחרגים לחלוטין.
- כל קובצי התשובות, המועמדים והפלטים שנחשפו בהערכה הקודמת מוחרגים.
- אין להשתמש במקורות אלה כ-Train, כ-validation, כמבחן עיוור חדש או כקבוצת ביקורת.
- גם מקורות מהערכות קודמות שנחשפו, לרבות scorecard מ-23.12, מוחרגים.
- לפני נעילת המאגר החדש תבוצע בדיקת overlap מלאה מול Train, Validation, כל בדיקות העבר, שאלות ציבוריות, דוחות, מקור/מהדורה ו-SHA. מקור עם ספק או חפיפה יישאר מחוץ למדגם.

## גודל ומבנה

**60 זוגות חדשים, 60 מקורות עצמאיים, 12 בכל תחום:**

1. תנ״ך — 12.
2. תלמוד בבלי — 12.
3. תלמוד ירושלמי — 12.
4. משנה תורה — 12.
5. שולחן ערוך — 12.

כל מקור ישמש לזוג אחד בלבד: Baseline מול Memory. לכל מקור יופקו שתי זרועות תחת אותו מודל/גרסה, prompt, טמפרטורה והגדרות; רק קיום דוגמת הזיכרון המאושרת יהיה שונה. אין הרצות חוזרות על אותו מקור כדי להגדיל את המכנה.

הבחירה ב-60 היא תכנון מדגם מראש, לא הבטחת כוח סטטיסטי. לפי התפלגות ההעדפה הקודמת (6 ניצחונות Memory, 2 Baseline ו-12 תיקו), אומדן גס לסטיית תקן של ציון הזוג הוא כ-0.60. במדגם 60 שגיאת התקן הצפויה היא כ-0.08; אין בכך התחייבות לתוצאה. אם לא ניתן לסגור 60 מקורות עצמאיים ומאושרים, הניסוי לא יתחיל ולא יוקטן בדיעבד.

## תנאי קבלה לכל מקור

לא ייכלל מקור עד שכל התנאים הבאים נבדקו ונחתמו:

1. **זהות מקור:** מראה מקום מדויק, יצירה, פרק/סעיף, מהדורה/גרסה, מקור ראשוני וקישור קבוע.
2. **נוסח:** אימות הטקסט המדויק מול עד מקור אמין; רישום מפורש של כתיב, ניקוד, טעמים, פיסוק ורווחים; SHA-256 של UTF-8.
3. **זכויות וייחוס:** רישיון הטקסט, מעמד הסריקה/הקובץ ותנאי הפלטפורמה נבדקים בנפרד; ייחוס מלא.
4. **אישור שימור מקור:** רשומה נפרדת, מדויקת למקור ול-SHA, לא רק אישור כללי.
5. **הרשאת אחזור:** הרשאה מפורשת ונפרדת לקריאה מדויקת בלבד.
6. **הרשאת inference:** הרשאה מפורשת ונפרדת לשתי זרועות inference מוגבלות לצורך הניסוי הזה בלבד. הרשאת קריאה בלבד אינה מספיקה.
7. **הרשאת הערכה עיוורת:** הרשאה נפרדת להציג את שתי התשובות למעריך במסגרת A/B פרטית.
8. **תוקף והיקף:** כל הרשאה כוללת מזהה מקור/אישור, SHA, מודל ו-revision, prompt version, מספר זוגות/קריאות מרבי, תאריך תפוגה והיקף שימוש. הרשאה שפג תוקפה או שאינה תואמת בדיוק — פסולה.
9. **הפרדת נתונים:** בדיקת overlap מלאה; source חדש אינו מופיע באף split או evaluation חשוף. אין לסמוך על סימון split-clean יחיד.
10. **הגבלות קבועות:** `sft_eligible=false`, `lora_eligible=false`, `model_weights_update_allowed=false`; אין אימון, אין שינוי משקולות ואין שילוב בייצור.

## טופס A/B העיוור החדש

- ייווצר טופס חדש עם מזהה וגרסה חדשים. אין לשכפל או לפתוח מחדש את הטופס הקודם.
- סדר המקורות יעורבב; סדר A/B בכל זוג יוגרל בנפרד.
- הטופס יציג מראה מקום וטקסט מקור לצורך השוואה, ואת שני הפלטים תחת A ו-B בלבד.
- לא יוצגו שם הזרוע, מזהה מקור, מזהה הרשאה, fingerprint, או מידע שיכול לחשוף איזה פלט הוא Memory.
- מפתח ההתאמה בין A/B ל-Baseline/Memory יישמר בנפרד, מוגן, וייפתח רק לאחר נעילת כל הדירוגים.
- החלטת המשתמש: A עדיף / B עדיף / תיקו — בחירה אחת לכל זוג. אין דירוג חוזר לאותו זוג.
- נוסף לכך, שני מעריכים בלתי תלויים ידרגו כל פלט בסולם 1–5 לפי: נאמנות למקור, שלמות (ללא השמטה/תוספת), דיוק מונחים, ושימושיות לעריכה. המעריכים לא יראו את זהות הזרוע. במקרה של מחלוקת מהותית על משמעות/ייחוס, המקור יועבר ל-`pending` ולא תיפתח זהות הזרוע לפני החלטה.

## מדדים שנקבעים מראש

### מדד ראשי — העדפת המשתמש

לכל זוג:
- Memory עדיף: ‎+1.
- תיקו: ‎0.
- Baseline עדיף: ‎−1.

המדד הראשי הוא ממוצע 60 ציוני הזוגות. תיקו נשאר במכנה; אין להוציאו מן הניתוח.

### מדדי איכות משניים

1. שיעור העתקה מדויקת תו-לתו לכל זרוע.
2. שיעור מעבר של כל שערי Strict Fidelity.
3. שיעור מועמדים שנחסמו, וסיבת החסימה.
4. ציון מעריכים ממוצע לכל אחד מארבעת ממדי האיכות וציון כולל.
5. הבדלים לפי תחום — מדדי משנה תיאוריים בלבד, אלא אם עומדים בספי המדגם שנקבעו מראש.

אין לאחד מדדי העתקה, הערכת אדם והערכה סמנטית לציון יחיד בלי לשמור על התוצאות הנפרדות.

## תכנית סטטיסטית נעולה

- **מדד ראשי:** Bootstrap מזווג ברמת המקור, 10,000 דגימות עם החזרה, percentile 95% CI, seed קבוע `20261231`.
- **בדיקת רגישות:** ממוצע ההפרשים המזווג וסטיית התקן; אין להחליף את המדד הראשי אחרי פתיחת התוצאות.
- **העתקה מדויקת:** McNemar exact test על הזוגות הדיסקורדנטיים, עם הפרש שיעורים ורווח סמך.
- **דירוגי המעריכים:** ממוצע שני המעריכים לכל פלט, הפרש מזווג Memory–Baseline ו-bootstrap ברמת המקור. מהימנות בין מעריכים תדווח בנפרד; ICC מתחת ל-0.60 יחייב סיווג איכות המעריכים כלא יציב.
- **ריבוי בדיקות:** תיקון Holm למדדים המשניים המאשרים; מדד ראשי יחיד ללא תיקון.
- אין הצצה לתוצאות ביניים, אין עצירה מוקדמת, אין החלפת seed, אין שינוי סף ואין הוספת מקורות לאחר פתיחת המפתח.
- זוג פגום יישאר מתועד; לא יוחלף לאחר פתיחת התוצאות. אם נפסל לפני הפקת תשובות, ניתן להחליפו רק לפני נעילת מפתח A/B, באותו תחום, עם אישור חדש.

## שערי PASS / BLOCKED

### PASS למדד העתקה מדויקת בלבד
- כל 60 זוגות תקינים; הרשאות ומקורות תקינים.
- אף פלט לא מדויק לא עבר לשמירה/אישור.
- שיעור Memory מדויק גבוה מ-Baseline והפרש השיעורים מובהק לפי McNemar exact ברמת 0.05.

### PASS לאיכות הכוללת
כל התנאים הבאים חייבים להתקיים:
1. 60/60 דירוגי משתמש תקינים ונעילת המפתח לפני פתיחה.
2. הגבול התחתון של רווח הסמך 95% למדד העדפת המשתמש גדול מאפס.
3. הגבול התחתון של רווח הסמך 95% לציון האיכות הכולל של המעריכים (Memory פחות Baseline) גדול מאפס.
4. מהימנות בין המעריכים ICC לפחות 0.60.
5. אין כשל הרשאות, חפיפה, זיהוי מקור שגוי, SHA שגוי או שמירה של מועמד שנכשל ב-Strict Fidelity.

אם אחד התנאים לא מתקיים, התוצאה היא **BLOCKED** לשער האיכות הכללית. PASS בהעתקה מדויקת אינו משנה את החלטת האיכות הכוללת.

## רשימת מקורות אפשריים ומצב הרשאות

הרשומות הבאות הן מועמדים בלבד, לא מקורות מורשים לניסוי החדש:

| מועמד | ראיות קיימות | הרשאות קיימות | החלטה |
|---|---|---|---|
| שמות כ׳:א׳ — `Miqra according to the Masorah` | טקסט/מהדורה/גרסה ו-SHA נבדקו בעבר ממאגר Sefaria/Wikisource; רישיון CC-BY-SA מתועד | השליפה הקודמת הוגבלה ל-`source_metadata_and_exact_text_verification_only`; אין הרשאת inference חדשה ואין הרשאת Blind חדשה | מועמד אפשרי רק לאחר אימות overlap חוזר, אישור שימור חדש והרשאות אחזור, inference ו-Blind נפרדות |
| ירושלמי מועד קטן א׳:ז׳:ג׳ — Guggenheimer / De Gruyter | טקסט/מהדורה/גרסה ו-SHA נבדקו; רשומת NLI ו-CC-BY מופיעות בדוח הקודם | הרשאה קודמת למטא-נתונים/טקסט מדויק בלבד; אין הרשאת inference או Blind חדשה | מועמד אפשרי בכפוף לאישור שימוש חוזר, בדיקת זכויות/ייחוס עדכנית והרשאות נפרדות |
| בבא מציעא כ״ז ע״א:א׳ — Wikisource Talmud Bavli | טקסט ורישיון CC-BY-SA נבדקו | מסומן `public_test_overlap=true` בזיכרון הקיים | **מוחרג** — אינו מועמד עצמאי ל-Blind |
| 13 מועמדי רמב״ם: תלמוד תורה, עבדים, תפילה וברכת כהנים | קיימים רישומי מועמדים; נמצאו פערי אימות עמוד/צילום/מהדורה בחלקם | אין הרשאת inference/Blind חדשה; חלק מהדפים לא הוגהו או לא אומתו בעמוד המדויק | pending עד סגירת אימות מקור ורישיון, ואז בקשת הרשאות נפרדות |
| סריקות Romm ב-Duke/Internet Archive | אותרו כרכים מועמדים; מספר דפים מסוימים עדיין לא אומת בצילום | תנאי שימוש חוזר ואישור לשימוש אוטומטי/כמותי לא הוכרעו; Duke מגבילה scraping אוטומטי | pending; אין scraping, הורדה שיטתית או שימוש עד היתר מפורש |
| קטעי בבלי עם שכבת Koren / Sefaria | פניות נשלחו; התקבלו אישורי קבלה אוטומטיים בלבד | אין אישור מהותי לשכבת הפיסוק/חלוקה או ל-inference | pending |
| קטעי ירושלמי Guggenheimer / Sefaria | כותרות כרכים מציגות CC-BY 4.0; התאמת export/גרסה וזכויות עדיין בבירור | De Gruyter/Sefaria לא סיפקו אישור מהותי מלא לנתיב השימוש המדויק | pending |

שתי רשומות ב-`additional_pending_source_candidates.jsonl` — בראשית א׳:א׳ ושולחן ערוך אורח חיים קי״ז:ד׳ — חופפות למקורות שכבר נבדקו ולכן מוחרגות.

**מצב נוכחי:** 0 מקורות חדשים קיבלו הרשאת inference ו-Blind מלאה לניסוי זה. אין כרגע 60 מקורות מוכנים.

## תנאי ההפעלה

לא יופעל inference חדש, לא תיווצר חבילת A/B ולא תופעל הקצאת GPU עד:
- סיום אימות 60 מקורות;
- אישור נפרד לכל מקור וה-SHA המדויק שלו;
- הרשאת inference ו-Blind נפרדות, מפורשות ובתוקף;
- נעילת פרוטוקול, מפתח A/B וטופס;
- אימות שהמודל, revision, prompt, טמפרטורה והקצאת runtime תואמים לאישור.

הפרוטוקול אינו מתיר אימון או שינוי משקולות.


## עדכון מלאי מקורות — 31 בדצמבר 2026

בדיקת מאגרי הפרויקט הראתה:
- 13 מראי מקום חדשים אפשריים ברמב״ם בתוך רשימת 18 מועמדי split-clean; חמשת סעיפי יסודי התורה א׳:א׳–ה׳ כבר נחשפו ולכן הוצאו. ל-13 החדשים יש התאמה למקטע הדיגיטלי המוצמד, אך דפי המקור עצמם unreviewed; עבדים עדיין חסר מיפוי סריקה, ובתפילה קיימים וריאנטים אורתוגרפיים.
- 59 רשומות NLI: 51 unrestricted metadata candidates ו-8 non-commercial בלבד. כל 51 ה-unrestricted עדיין metadata-only/pending exact text, edition and reference audit; 0 אושרו ל-inference/Blind החדש.
- 7 אוספי סריקה חיצוניים: שלושה אשכולות בבלי, שניים ירושלמי ושני כרכי שולחן ערוך. ארבעה קבצים הורדו ונבדקה שלמותם; אף אחד משבעת האוספים טרם תומלל/אומת כקטע חדש שאפשר להריץ.
- הרשאות קיימות אינן פתרון לניסוי החדש: 20 מקורות split-clean שייכים לניסוי שכבר נחשף, ושני מקורות נוספים חסומים עקב חפיפת excerpt. הרשאות אחזור קיימות הן read-only בלבד.

**מסקנת מוכנות:** 0/60 מקורות חדשים עם כל האישורים. 13 סעיפי רמב״ם הם קבוצת המועמדים הקונקרטית הראשונה שיש לסגור; ארבעת התחומים האחרים עדיין זקוקים לבחירת מראי מקום ואימות פרטני. פרטים וה-SHA של 13 המועמדים: `SOURCE_CANDIDATE_TRIAGE_2026-12-31.md`.


## ממצאי NLI מאומתים בדפי הקטלוג — 31 בדצמבר 2026

העדכון הבא לתכנון המקורות מבוסס על בדיקה ישירה של דפי NLI ולא על תוויות שהועתקו בלבד:

- **ירושלמי בומברג** — NLI record `NNL_ALEPH990019360380205171`: מהדורה ראשונה, ונציה, דפוס דניאל בומברג, [רפ״ג?]; ארבעה חלקים בכרך אחד. הקטלוג מפרט את המסכתות הכלולות ומזהיר מחוסרים/דפי השלמה בעותקים שונים. תנאי השימוש מציינים Public Domain וכל שימוש מותר, בכפוף לדין המקומי. זהו המועמד הראשון למיפוי קטעים, אך נדרש לזהות את העותק הסרוק ולבדוק דפים מדויקים.
- **בבלי — דפוס קדום** — NLI record `NNL_ALEPH990012823910205171`: הכותר ״תלמוד בבלי״, מדפיס מיוחס לשלמה בן משה אלקבץ, תנאי שימוש Public Domain. תאריך/מהדורה והיקף אינם מפורטים בתצוגה שנפתחה; אין לקדם לפני השלמת MARC והיקף.
- **שולחן ערוך — יורה דעה, כתב יד** — NLI record `NNL_ALEPH990000410710205171`: הדף מסומן Public Domain, ומחייב קרדיט ל-NLI/Ktiv. היקף הקטעים והמהדורה המדויקת עדיין לא מופו.
- **שולחן ערוך — אורח חיים עם מפרשים** — NLI record `NNL_ALEPH990035071800205171`: כתב יד תימני מן המאות הי״ח–י״ט, כ-400 דפים. תנאי השימוש כוללים איסור העתקה/יצירה נגזרת ללא הסכמה מראש מבעלי הזכויות ומבעל האוסף. הוא מוחרג עד לקבלת היתר כתוב.

קישורי NLI:
- https://www.nli.org.il/he/books/NNL_ALEPH990019360380205171/NLI
- https://www.nli.org.il/he/books/NNL_ALEPH990012823910205171/NLI
- https://www.nli.org.il/he/manuscripts/NNL_ALEPH990000410710205171/NLI
- https://www.nli.org.il/he/manuscripts/NNL_ALEPH990035071800205171/NLI

אין בכך הרשאת שימוש חדש, אין תמלול או inference, וכל 60 הזוגות נשארים חסומים עד אישור נפרד לכל קטע ו-SHA.


## עדכון חיפוש Manifest — מזהה MARC אפשרי לירושלמי בומברג — 31 בדצמבר 2026

קישור MARC של רשומת NLI חושף את מזהה Primo `NNL_ALEPH21189607140005171` ב-query parameter בשם `docId`. זה מועמד DOCID נפרד ממספר המערכת `990019360380205171` ומ-thumbnail `FL221632857`. לפי תיעוד NLI, יש להשתמש ב-DOCID כנתיב משני רק אם הוא מופיע בפלט Search API תחת Identifier. בדיקת Search API ו-IIIF לא הצליחה לקבל פלט JSON בסשן הנוכחי; אין לכן אישור שהמועמד תואם ל-Identifier ואין Manifest.

אין בכך הרשאת שימוש חדשה ואין לקדם אף מקטע. נדרשים Search API result/אישור NLI, Manifest, מיפוי Canvas, ביקורת דפים ותיעוד טקסט/SHA לפני בקשות ההרשאה הקיימות בפרוטוקול.


## מקורות רמב״ם חלופיים שנמצאו — 31 בדצמבר 2026

התווספו מועמדי PDF של מכון הלכה ברורה:
- Venice 1524, part II, Hafla'ah–Shoftim, 376 pages / 215MB.
- Venice 1550, part IV, Kinyan–Shoftim, 369 pages / 37MB, with glosses from page 360.
מקרא המכון מזהה `§` כ-PDF מ-HebrewBooks עם חיפוש מילים. כתובות PDF, עותק, page mapping ו-rights עדיין pending; אין להחשיבם כמקורות מאושרים.

נוספה רשומת NLI Bragadin 1550 NNL_ALEPH990013343330205171: Public Domain metadata and thumbnail PID FL222862136 confirmed, but extent/volume coverage and full scan not verified. Auction evidence describes a Bragadin copy with Kinyan–Shoftim, but identity with the NLI scanned copy is not established.

נוספה רשומת NLI Ktiv 1524 notes copy PNX_MANUSCRIPTS997011416671505171: 365 folios of marginalia on Bomberg Venice 1524 volume II from Sefer Hafla'ah onward; viewing is restricted to inside the library and further uses require contacting source library. Exclude from remote model training until written permission.

NLI Search API documentation provides a limited public guest API key and also offers a full personal key after login. Search API/Manifest still did not return JSON via available web/runtime access. Candidate DOCIDs remain pending confirmation in Search API.

No new source passes permissions; 0/60. No inference, blind run, GPU, training or weights update.


## מועמד רמב״ם נוסף — Bragadin Venice 1574–1576 — 31 בדצמבר 2026

מכון הלכה ברורה מציג רשומת PDF יחיד של משנה תורה, Venice 1574–1576, 1079 pages / 72MB, עם Raavad, Maggid Mishneh ו-Kesef Mishneh, מהדורת Bragadin; מ-"page 457" מתחיל Nezikin–Shoftim, ולכן לכאורה כולל Kinyan. לפי מקרא המכון, `§` הוא PDF מ-HebrewBooks עם חיפוש מילים. אין עדיין כתובת PDF מלאה, ראיית היקף של העותק הספציפי או תנאי זכויות. Pending.

Sotheby's describes the 1574–1575 Bragadin edition as 14 parts in four volumes, volume IV 297 folios. This is bibliographic corroboration only, not scan evidence.

A Commons image of a 1575 title page cites HebrewBooks ID 11795 and labels the single title-page image Public Domain Mark. This does not establish access, completeness or license of the whole PDF.

Halacha Brura also lists 4 NLI DJVU files for the Venice 1534 edition, with the final Nezikin–Shoftim file 316 pages. Their own legend says NLI DJVU files are presently inaccessible online and interested users should contact the institute.

NLI Ktiv's Venice 1524 second-volume marginalia item (365 folios, from Hafla'ah onward) is restricted to in-library viewing and additional uses require contacting source library; exclude it from remote training/Blind absent written permission.

NLI Search API docs expose a limited public guest key in addition to a personal key after login; API calls were still inaccessible in this session, so candidate DOCIDs are unverified.

This adds candidates only; **0/60** new sources have full permissions. No inference, blind run, GPU, training or weights change.


## אימות חלקי קנין במהדורות רמב״ם 1550 ו-1575 — 31 בדצמבר 2026

1. **Venice 1550 Bragadin, Part IV:** מכון הלכה ברורה מציג משנה תורה עם השגות הראב"ד, מגיד משנה, מגדל עוז ותשובות מיימוניות; חלק IV הוא Kinyan–Shoftim, 369 pages / 37MB, עם הגהות מעמוד 360. § מסמן PDF מ-HebrewBooks עם חיפוש. אין URL מלא או Rights Audit. יש לבודד את Rambam text from commentaries. Candidate only.
2. **Venice 1575 Bragadin, Part IV:** Kedem auction catalog item 165 documents Part IV as Nezikin, Kinyan, Mishpatim, Shoftim; Venice 1575; Bragadin; [10], 297, [9] leaves; colophon completion 29 Marcheshvan 1575. Strong bibliographic evidence but no scan/rights/text mapping.
3. **NLI Bragadin 1550 record 990013343330205171:** public domain free-use terms; catalog extent/parts fields blank; thumbnail PID FL222862136 opened as sample page only; no evidence of Kinyan coverage. MARC URL yields candidate DOCID NNL_ALEPH21225715280005171, unconfirmed in Search API.
4. **NLI API clarification:** official Search API page requires a personal registered key but also publishes a limited Guest User API Key for test use. Attempts with the published guest key were made for system numbers 990019360380205171 and 990013343330205171; api.nli.org.il did not respond in available tools. IIIF Manifest and Image API hosts were also inaccessible. Rosetta docs describe dps_func=stream; attempt to stream FL222862136 failed to access the host.

מכון הלכה ברורה expressly warns its website aggregates links and does not check the destination sites' permissibility or rights status; every HebrewBooks candidate must have an independent rights audit.

Priority: 1550 part IV direct HebrewBooks PDF first; 1575 part IV scan identification second; 1079-page 1574–76 file third; NLI 1550 only as a sample candidate until volume coverage is known.

No source passes all approvals; **0/60**. No new OCR, text extraction, hash, retrieval, inference, blind evaluation, GPU, training or model-weight change.


## הבחנה מחייבת בין כרכי מהדורת בראגדין 1550 — 31 בדצמבר 2026

יש להבחין בין:
- **Part IV / Kinyan–Shoftim:** מכון הלכה ברורה מפרט חלק ד׳ בן 369 עמודים / 37MB. זהו החלק שאותו יש לאתר.
- **Winner's Auctions lot 34:** תיאור עותק Bragadin 1550 הכולל Kinyan, Mishpatim, Shoftim ו-Sefer HaMitzvot, leaves 586–767 plus additional leaves. זהו עד ביבליוגרפי לחלק התוכן המבוקש, לא מיפוי דיגיטלי.
- **Winner's/Kedem lot 263:** עותק Bragadin 1550 של Hafla'ah–Nezikin, עם הערה שהכרך/החלק Kinyan–Mishpatim חסר. יש להחריגו מהערכת כיסוי Kinyan.

אין להניח שעמוד PDF 586, או כל עלה מודפס, שווה לעמוד סריקה. נדרש שער, תוכן, פתיחת ספר קנין, והצלבת דפים בפועל לפני כל hash/source record. היעד המדויק הוא רק PDF Part IV, Kinyan–Shoftim; אין לבלבל עם Part III Hafla'ah–Nezikin.

No source has full permissions; **0/60**. No PDF retrieved, scan page mapped, OCR, hash, retrieval, inference, blind evaluation, GPU, training or weights change.


## הגבלת שימוש והפרדת זהות — Bragadin/Giustiniani 1550 — 31 בדצמבר 2026

- Wellcome Collection record hddqg6dr מתאר עותק Bragadin 1550 בשני כרכים, 768 עלים, דיגיטציה של Brill 2012 ממיקרופיש של BL 1918.e.2. שער כרך א׳ ועלים 34, 41, 443 ו-671 חסרים. תנאי השימוש: subscribers only. אין להשתמש בסריקה או בטקסט בלי הרשאה/מנוי מתאים; הוא metadata-only כרגע.
- Chabad Library exhibition PDF מפריד פריט 30 Bragadin ופריט 31 Giustiniani; catalog number 45926 מתייחס לפריט 31 Giustiniani. **אין להתייחס ל-45926 כמזהה Bragadin**.
- Winner's Auctions lot 34 מאמת עותק Bragadin 1550 הכולל Kinyan/Mishpatim/Shoftim/Sefer HaMitzvot ועלים 586–767, אך אין סריקה ואין מיפוי PDF.
- Halacha Brura Part IV (369 pp/37MB) נשאר יעד ההשגה הראשי; link target/HebrewBooks ID and rights audit still pending.

No source added to train or blind set. 0/60 fully permitted; no OCR, extraction, SHA, retrieval, inference, blind, GPU or training.


## Exact Bragadin 1550 copy identification — BL 1918.e.2 — 31 December 2026

Three catalog/research records converge on the same Bragadin copy:
- Wellcome record hddqg6dr: Bragadin, Venice 1550, 2 volumes / 768 leaves, digitized by Brill from microfiche of British Library original BL 1918.e.2; subscriber-only; missing title page vol. I and leaves 34, 41, 443, 671.
- Bibliographic title list: BL 1918.e.2, 26 microfiches, order MA-49.
- Typographic study identifies BL 1918e2 as Bragadin 1550 and describes a specimen leaf from Hilchot Yesodei Torah, not Kinyan.

This identifies the exact historical copy but not its public availability. The Brill surrogate is subscriber-restricted; do not extract or use it in train/blind without appropriate rights. Target a public HebrewBooks PDF of Part IV Kinyan–Shoftim through Halacha Brura; link ID remains undiscovered. 

No scan/page mapping or permission is gained; 0/60 new sources remain fully authorized.


## NLI Bragadin 1550 — זיהוי כרך שני מדויק והיקף רישוי — 31 בדצמבר 2026

NLI record `NNL_ALEPH990013343330205171`:
- NLI terms: Public Domain – Free Use; all uses permitted by law, including commercial use.
- NLI MARC deep link identifies candidate DOCID `NNL_ALEPH21225715280005171`.
- NLI download UI offers entire document or current page, PDF or JPEG/ZIP. Thumbnail PID `FL222862136` opens, but not confirmed as volume II.
- Sotheby's Lot 168 links to this exact NLI item (volumeItem=1) and describes the same copy in two volumes: Volume I Madda–Kedushah, 389/390 folios; Volume II Hafla'ah–Shoftim, 376 folios. Thus the physical copy described has the volume containing Kinyan, but the digital scan of volume II, PID, and page map remain to be obtained.
- Volume II has catalogued censorship corrections/damage on some leaves; source page review must account for these.
- Opening volumeItem=2 or the Rosetta stream did not return readable content in the current research environment.

A draft request file `NLI_BRAGADIN_1550_VOLUME2_SCAN_REQUEST_2026-12-31.md` was created to ask NLI for the volume II download/Manifest/PID/page list and confirmation that the Public Domain terms cover the volume. **Not sent.**

No source is added yet to Train/Blind. 0/60 sources with all approvals; no OCR, hash, retrieval, inference, blind run, GPU or training.


## Folio-level audit cues for Bragadin 1550 Volume II — 31 December 2026

- Winner's Lot 34 describes the part containing Kinyan, Mishpatim, Shoftim and Sefer HaMitzvot at printed folios 586–767, followed by [1] 2–41 leaves.
- Sotheby's Lot 168, linked to NLI record 990013343330205171 (volumeItem=1 link), describes volume II as Hafla'ah–Shoftim, 376 folios, printed range [393]–[768].
- Sotheby's reports censorship/repair issues at folios 395, 491, 512, 541, 564, 579–580, 582–583, 642, 648–649, 672, 713, 728, 746, 750, 762–763.
- Folio 586–767 is a bibliographic navigation cue for the Kinyan-through-Shoftim section, not proof that Hilchot Avadim begins at folio 586 and not an image/page index.

When volume II is obtained, map Nezikin→Kinyan transition, title of Hilchot Avadim, and each folio recto/verso to the image/Canvas index. Inspect catalogued damaged/expurgated folios before text extraction and hashing. No new source is approved until scan identity, exact pages, text, SHA, attribution and permission records close.
