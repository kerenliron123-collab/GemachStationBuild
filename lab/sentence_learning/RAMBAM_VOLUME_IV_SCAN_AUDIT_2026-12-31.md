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
