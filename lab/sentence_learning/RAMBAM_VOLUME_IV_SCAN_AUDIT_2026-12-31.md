# ביקורת סריקת כרך ד׳ — משנה תורה, דפוס ורשה־וילנה
31 בדצמבר 2026

מאגר: `kerenliron123-collab/GemachStationBuild`  
ענף: `torah-ws2-memory-diagnostics-20261231`

## מטרת הבדיקה

למפות את חמשת מועמדי הלכות עבדים א׳:א׳, א׳:ב׳, א׳:ד׳, א׳:ה׳ וא׳:ו׳ למיקום מדויק בצילום הדפוס שעליו מבוססת רשומת המקור. הבדיקה הזאת עוסקת בזהות הכרך ובנגישות הראיות; היא אינה מאשרת נוסח עמוד שלא נצפה.

## זהות הכרך וזכויות

דף הקובץ ב-Wikimedia Commons:  
https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_רביעי.pdf

הדף מתאר את הקובץ ככרך ד׳ של מהדורת ורשה־וילנה משנת 1900, הכולל מספרי ספר נזיקין עד ספר שופטים. ה-PDF המקורי מתואר כבן 904 עמודים, 95.8 MB, ומזוהה ב-SHA-1:
`9c312603581e9c95146c152a0f038348516ab94c`

סטטוס הזכויות בדף: Public Domain / Public Domain Mark 1.0.

גרסת דף Commons שנבדקה: oldid `1123420531`.

## הצלבה עם Internet Archive

רשומת הפריט:  
https://archive.org/details/sefermishnehtora048800

הפריט מזהה כרך `v.4`; נתוני המטא־דאטה מדווחים:
- 906 דפי סריקה.
- OCR באמצעות ABBYY FineReader 11.0.
- 350 PPI.
- סריקה מ-20 בינואר 2017.
- page-number confidence 100.
- pdf_degraded: invalid-jp2-headers.

הפער בין 904 עמודי ה-PDF ב-Commons לבין 906 דפי הסריקה ב-Internet Archive נשמר. לא נקבע שהפער הוא שתי כריכות, דפים ריקים או היסט קבוע; אין לבצע התאמה אוטומטית בין המספור.

## מפתח דפי הסריקה

דף המפתח בוויקיטקסט:  
https://he.wikisource.org/wiki/מפתח:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_רביעי.pdf

גרסת הדף שנבדקה: oldid `2818642`. המפתח מציג קישורים ממוספרים 1–904. שני יעדים שנפתחו במישרין — דפים 1 ו-16 — הובילו ליעדי redlink/עמוד בלתי זמין. לא התקבלו מהם תמונת עמוד או תעתיק שאפשר להשתמש בהם למיפוי פרק עבדים.

רשומת ה-Internet Archive אינה מספקת בבדיקה זו עמודי תוכן שניתן לשייך להלכות עבדים, ומספרי העמודים במפתח אינם מראה מקום של ההלכה.

## תוצאה לפי מועמד

| מראה מקום | זהות כרך | מיפוי עמוד | השוואה חזותית |
|---|---|---|---|
| הלכות עבדים א׳:א׳ | אומת — כרך ד׳ בלבד | pending | לא בוצעה |
| הלכות עבדים א׳:ב׳ | אומת — כרך ד׳ בלבד | pending | לא בוצעה |
| הלכות עבדים א׳:ד׳ | אומת — כרך ד׳ בלבד | pending | לא בוצעה |
| הלכות עבדים א׳:ה׳ | אומת — כרך ד׳ בלבד | pending | לא בוצעה |
| הלכות עבדים א׳:ו׳ | אומת — כרך ד׳ בלבד | pending | לא בוצעה |

## מסקנה תפעולית

אומת שהקובץ הוא כרך הדפוס המתאים ברמת זהות הכרך, היקפו, השנה והרישיון. לא אומת העמוד שבו נמצא אף אחד מחמשת המקטעים. לכן כל חמשת הרשומות נשארות:
- `volume_identity_review_status=verified_volume_identity_only`
- `page_mapping_status=pending`
- `image_visually_compared=false`
- `source_authority_review_status=pending_unreviewed_source_page`

אין להמיר אימות מטא־נתונים לאישור סמכות עמוד, אין לנחש מספרי עמודים, ואין להפעיל inference או Blind על בסיס בדיקה זו.

## הקשר ליתר שמונת המועמדים

ארבעת סעיפי תלמוד תורה מקושרים בבדיקה קודמת לעמודים 50–51 בכרך א׳; התעתיק שם אינו מוגה ולא הוכרז כהגהה פורמלית. ארבעת סעיפי תפילה מקושרים לעמודים 156–157, עם וריאנטים אורתוגרפיים וקיצורים; אין טענה להתאמה תו־מול־תו. גם שמונת המועמדים נשארים עם `source_authority_review_status=pending_unreviewed_source_page` עד סגירת דרישות ההגהה והסמכות.

## השפעה על הרשאות

אין שינוי בהרשאות: 13 אישורי שימור מקור מדויק ו-13 הרשאות אחזור לקריאה בלבד פעילות. 13 היקפי inference ו-13 היקפי private blind evaluation מאושרים בידי המשתמש אך לא הופעלו. לא נוצר blind packet, לא בוצע inference, ולא ניתנו הרשאות SFT/LoRA/אימון/שינוי משקולות.


## גילוי קובצי OCR ומפתח עמודים ב-Internet Archive — 31 בדצמבר 2026

דף הפריט: https://archive.org/details/sefermishnehtora048800  
רשימת הקבצים: https://archive.org/download/sefermishnehtora048800/

בדף רשימת הקבצים נראים בפועל קובצי ה-OCR והסריקה, ולא רק תיאור כללי של OCR:
- `sefermishnehtora048800_djvu.txt` — 14.3 MB; טקסט OCR מלא.
- `sefermishnehtora048800_djvu.xml` — 117.8 MB; OCR בפורמט DjVu XML.
- `sefermishnehtora048800_hocr.html` — 216.3 MB; hOCR.
- `sefermishnehtora048800_hocr_pageindex.json.gz` — 11.8 KB; אינדקס עמודי hOCR.
- `sefermishnehtora048800_hocr_searchtext.txt.gz` — 3.7 MB; טקסט לחיפוש.
- `sefermishnehtora048800_page_numbers.json` — 149.2 KB; מיפוי מספרי עמודים.
- `sefermishnehtora048800_scandata.xml` — 1.1 MB; נתוני דפי סריקה, עלים וסימון דפים להצגה.
- `sefermishnehtora048800_jp2.zip` — 1.2 GB; תמונות העמודים המעובדות.
- `sefermishnehtora048800_orig_jp2.tar` — 1.4 GB; תמונות מקור.
- `sefermishnehtora048800.pdf` — 157.8 MB; נגזרת PDF של Internet Archive.

זו התקדמות חשובה: קיים מאגר OCR בר־חיפוש וקובץ מיפוי מספרי עמודים שניתן להשתמש בהם כדי לאתר את חמשת סעיפי עבדים. עם זאת, קובצי ה-OCR ומפתח העמודים עצמם לא נמשכו או פוענחו בסביבת העבודה הנוכחית; קישורי ההורדה הישירים החזירו שגיאת גישה. לכן הסטטוס הוא `listed_available_not_retrieved`, ולא `verified`.

### מסלול חיפוש OCR שנמצא

קוד BookReader הרשמי מגדיר endpoint של `/fulltext/inside.php` עם `q`, `pre_tag`, `post_tag`; בתגובת החיפוש צפויים מופעי טקסט יחד עם מזהי דפי סריקה ותיבות מיקום של מילים. התיעוד מציין שמנגנון החיפוש נשען על נתוני OCR בפורמט DjVu XML. מקורות:
- https://github.com/internetarchive/bookreader/blob/86aec445289b77fd0214918bf073dda67885d3e6/src/plugins/search/plugin.search.js
- https://github.com/internetarchive/bookreader/blob/86aec445289b77fd0214918bf073dda67885d3e6/tests/jest/plugins/search/plugin.search.test.js
- https://openlibrary.org/dev/docs/bookreader

ניסיונות לגשת ישירות ל-OCR ולמפתח העמודים לא החזירו תוכן קריא בכלי הגישה הזמינים. טרם נמצא שרת ה-Archive/path המדויק הדרוש לקריאת ה-API, ולא התקבלה תוצאת חיפוש עבור אף אחד מחמשת המקטעים.

**מצב חמשת מועמדי הלכות עבדים:** זהות כרך ד׳ מאומתת; זמינות קובצי OCR ומפתח עמודים אומתה ברשימת הקבצים; מיפוי עמוד לכל אחד מחמשת המועמדים עדיין pending; לא בוצעה השוואה חזותית. אין לנחש מספרי עמודים ואין להפעיל inference או Blind על סמך עצם קיום קובצי ה-OCR.


## מיפוי חזותי של הלכות עבדים — עמודים 61–62 (31 בדצמבר 2026)

הושגה גישה ישירה לתמונות ה-JP2 של Internet Archive BookReader. בדקתי חזותית את התמונות המלאות ואת חיתוכי האזור שבו מופיע הטקסט:
- עלה/leaf 341, עמוד מודפס 61, 2886×4165, 350 PPI, page-number confidence 100 / pageProb 99.
- עלה/leaf 342, עמוד מודפס 62, 2886×4165, 350 PPI, page-number confidence 100 / pageProb 98.

קובץ התמונה של עמוד 61:
`sefermishnehtora048800_0341.jp2`  
SHA-256: `30fbf661713ce4db85025191548c96095021e60d093e45b27e37e5a553149bf4`  
[BookReader image](https://ia601504.us.archive.org/BookReader/BookReaderImages.php?zip=/12/items/sefermishnehtora048800/sefermishnehtora048800_jp2.zip&file=sefermishnehtora048800_jp2/sefermishnehtora048800_0341.jp2&id=sefermishnehtora048800)

קובץ התמונה של עמוד 62:
`sefermishnehtora048800_0342.jp2`  
SHA-256: `833af7f2e61390705a1e660b956ea4376a8fa37612cf9fc4c2f52430f3112fe2`  
[BookReader image](https://ia601504.us.archive.org/BookReader/BookReaderImages.php?zip=/12/items/sefermishnehtora048800/sefermishnehtora048800_jp2.zip&file=sefermishnehtora048800_jp2/sefermishnehtora048800_0342.jp2&id=sefermishnehtora048800)

### תוצאות המיפוי

| מראה מקום | עמוד מודפס | עלה סריקה | ראיית מיקום |
|---|---:|---:|---|
| הלכות עבדים א׳:א׳ | 61 | 341 | נראה תחת הכותרת הלכות עבדים, פרק ראשון, סמן א׳ |
| הלכות עבדים א׳:ב׳ | 61 | 341 | סמן ב׳ והפתיחה נראים באותו עמוד |
| הלכות עבדים א׳:ד׳ | 61 | 341 | סמן ד׳ והפתיחה נראים באותו עמוד |
| הלכות עבדים א׳:ה׳ | 61 | 341 | סמן ה׳ והפתיחה נראים באותו עמוד |
| הלכות עבדים א׳:ו׳ | 61–62 | 341–342 | מתחיל בעמוד 61; ממשיך בעמוד 62 ומסתיים לפני סמן א׳:ז׳ |

בעמוד 61 נראים במפורש הכותרת `הלכות עבדים`, הכותרת `פרק ראשון`, וסמני ההלכות. בעמוד 62 נראית כותרת הרץ `קנין. הלכות עבדים פ״א`, המשך א׳:ו׳ והמשך הפרק.

### גבול האימות

הושלם **אימות מיקום חזותי של כל חמשת המקטעים**. זה אינו אישור הגהה של תעתיק ויקיטקסט, ואינו טענה להתאמה תו־מול־תו של הציטוט הדיגיטלי לצילום. מוסכמות כתיב, קיצורים, גרשיים/גרש, פיסוק וריווח עשויים להיות שונים; לשם כך יש לבצע השוואת תעתיק ייעודית. בהתאם לכך:
- `page_mapping_status=verified` לכל חמשת הסעיפים.
- `image_visually_compared=true` לכל חמשת הסעיפים.
- `source_page_review_status=unreviewed` — תעתיק הדף אינו מוגה.
- `source_authority_review_status=pending_unreviewed_source_page` — שער הסמכות המלא נשאר חסום.
- שימור המקור ואחזור read-only נשארים פעילים; inference והערכה עיוורת נשארים מאושרים אך לא פעילים.


### בירור יישור ה-hOCR לעומת מפתח העמודים — 31 בדצמבר 2026

נמשכו בפועל `hocr_pageindex.json.gz`, `hocr_searchtext.txt.gz`, `page_numbers.json`, `scandata.xml` וקובצי BookReaderJSIA. התברר שאינדקס ה-hOCR כולל 906 מקטעי offsets, בעוד שמפת התמונות של BookReaderJSIA כוללת 904 דפי תמונה. סביב המקטעים שנבדקו, טקסט ה-hOCR אינו מיושר אחד-לאחד למספר leaf של BookReader/page_numbers JSON. גם חיפוש `/fulltext/inside.php` החזיר אפס התאמות מדויקות לחמשת הנוסחים.

לכן אין להשתמש ב-offset של hOCR כדי לקבוע מספר עמוד. המיפוי המאומת נעשה בדרך עצמאית:
1. `page_numbers.json` ממפה leaf 341 לעמוד מודפס 61 ו-leaf 342 לעמוד 62, עם confidence 100 ו-pageProb 99/98.
2. תמונות ה-JP2 הישירות של BookReader עבור אותם leaves נפתחו ונבדקו חזותית; בתמונה הראשונה מופיע במפורש המספר 61 יחד עם הכותרת הלכות עבדים ופרק ראשון; בשנייה מופיע המספר 62 וכותרת הרץ של הלכות עבדים.
3. סמני ההלכות והקטעים נבדקו מול התמונות: א׳:א׳, א׳:ב׳, א׳:ד׳ וא׳:ה׳ בעמוד 61; א׳:ו׳ מתחיל בעמוד 61 ונמשך לעמוד 62.

זו ראיית מיקום מתוך צילום, לא הגהה של תעתיק ולא אימות תו-מול-תו. הסטטוס של סמכות המקור נשאר pending עד סגירת בדיקת התעתיק והווריאנטים.


## בדיקת CI לאחר הוספת ראיות העמודים — 31 בדצמבר 2026

ריצת `53033853264` הסתיימה ב-success על commit `5589ffe842e9c76667316336fcafe1122dbd4025`. קומפילציה, בדיקות Node, runtime permission validator, private-blind permission validator ו-80 בדיקות Python עברו. כל חמשת מיפויי עבדים מופיעים הן במניפסט המועמדים הקנוני והן בבקשות ה-Blind. סטטוס source authority נשאר pending בשל תעתיק לא מוגה; שום הרשאת inference או Blind חדשה לא הופעלה.
