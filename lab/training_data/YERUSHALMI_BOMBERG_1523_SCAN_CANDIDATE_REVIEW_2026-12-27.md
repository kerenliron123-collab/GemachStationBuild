# מועמד סריקה חדש — תלמוד ירושלמי, דפוס בומברג ונציה 1523

תאריך: 27 בדצמבר 2026  
ענף: `torah-lab-stage-c`

## מקור הסריקה ורישוי

נוסף מועמד חדש לקובץ `lab/training_data/external_public_domain_scan_sources.jsonl`:

- מזהה: `yerushalmi-bomberg-venice-1523-hebrewbooks-45298-commons-20261227`
- קובץ Commons: [Yerushalmi-Venice-1523-HB45298.pdf](https://commons.wikimedia.org/wiki/File:Yerushalmi-Venice-1523-HB45298.pdf)
- המקור המוצהר בדף Commons: HebrewBooks, פריט 45298.
- תיאור: דפוס ונציה 1523 של התלמוד הירושלמי, דניאל בומברג.
- היקף קובץ לפי Commons: 528 עמודי PDF, 1,272×2,095 פיקסלים, 72.72 MB (76,253,949 bytes לפי structured data).
- רישוי בדף הקובץ: Public Domain ו-Creative Commons Public Domain Mark 1.0; הדף מצהיר שהקובץ חופשי ממגבלות זכויות יוצרים ידועות, לרבות זכויות נלוות.
- רשומת NLI מקבילה לדפוס בומברג: [NNL_ALEPH990019360380205171](https://www.nli.org.il/he/books/NNL_ALEPH990019360380205171/NLI), המסומנת גם היא "נחלת הכלל – שימוש חופשי", לרבות שימוש מסחרי.

## אימות ביבליוגרפי ומבנה הטקסט

המקורות הבאים מסייעים בזיהוי המהדורה ובמיפוי מבנה הדפוס:
- [Library of Congress — Sixteenth-Century Hebrew Books, Talmudim](https://guides.loc.gov/16th-century-hebrew-books/talmudim): רשומת האוסף מזהה את דפוס ונציה של דניאל בומברג משנת 1523.
- [CET — התלמוד הירושלמי](https://tarbutil.cet.ac.il/lexicon/התלמוד-הירושלמי/): מתאר את דפוס בומברג ואת הסתמכותו על כתב יד ליידן.
- [Jerusalem Talmud Index — About These Sources](https://jerusalemtalmud.com/about-these-sources/): מתאר את החלוקה לארבעה טורים/עמודים (א–ד) בכל דף ואת הצגת המשנה ברצף בתחילת הפרק ולאחריה את קטעי הגמרא.
- [Kestenbaum — Talmud Yerushalmi, Venice 1523](https://www.kestenbaum.net/auction/lot/auction-25/025-054/): תיאור ביבליוגרפי נוסף של המהדורה הראשונה ושל השוואת הנוסח לכתבי יד.

המאפיין המבני מחייב טיפול ייעודי: מראה המקום של הדפוס אינו זהה ישירות לחלוקה המודרנית; כל דף מחולק לארבעה טורים, ונוסח המשנה מופיע בנפרד לפני גוף הגמרא. יש לבנות מיפוי דף/טור/מסכת/פרק/הלכה, ולהפריד משניות מגוף הירושלמי לפי הצורך. יש לבדוק את החוסרים והיקף החומר בפועל, ולא להניח שכל החומר האפשרי של הירושלמי קיים בסריקה.

## שלמות הקובץ — עדיין לא אומתה

דף Commons מציג SHA-1 metadata: `e743f2516c6e8c597d4d5396544982f107f46645`, וגודל 76,253,949 bytes. אלה נתוני Commons בלבד; הגיבוב לא חושב מחדש על קובץ שהורד.

ניסיון ההורדה הישירה לא הצליח בסביבת העבודה הנוכחית. לכן:
- `scan_bytes_downloaded=false`
- לא אומתו MIME, מספר עמודים, גודל או SHA-256 של קובץ שהורד.
- לא נוצר OCR או תמלול.
- לא נוצר dataset ולא שונו משקולות.

הסטטוס במניפסט: `rights_verified_pending_scan_download_and_text_review`.

## גבול רישוי ואימון

הצהרת Public Domain/PDM היא ראיית רישוי למקור הסריקה לפי דף Commons. היא אינה הרשאת אימון נפרדת בפרויקט, אינה אישור שהטקסט תומלל במדויק, ואינה מאשרת שילוב במערך SFT/LoRA. `training_authorized=false` נשמר במפורש. אין להסיר את שער ההרשאות.

## המשך עבודה

1. להשיג את קובץ ה-PDF המקורי ממקור נגיש.
2. לאמת גודל, חתימת PDF, 528 עמודים ו-SHA-256.
3. לבחון שערים ותוכן מייצג, למפות מסכתות, טורים והיקף חסרים.
4. לבצע הפרדת משנה/גמרא ובדיקת נוסח מול עדות ליידן ומקורות מהימנים.
5. להשאיר pending עד לבדיקת מקור/נוסח והרשאת אימון נפרדת.

## בדיקת מטא־נתוני Commons בפועל — 27 בדצמבר 2026

הרצת GitHub Actions `Audit Leiden Yerushalmi Public Domain scan pages`, run #24:
[52148305312](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52148305312) — הסתיימה בהצלחה.

תוצאות Artifact:
- 1,341 קובצי קטגוריית Leiden נבדקו; 1,341 סווגו `verified_public_domain_scan`.
- 7 מתוך 7 קבצים מפורשים שנרשמו במניפסט (3 דפי Leiden, שלוש סריקות בבלי קיימות, וקובץ בומברג 1523) סווגו `verified_public_domain_scan`.
- אין פריטים שסווגו non-commercial או unresolved באותה הרצת מטא־נתונים.
- `scan_bytes_downloaded=0`, `transcriptions_created=0`, `training_authorized_count=0`, `dataset_created=false`, `model_weights_changed=false`.

משמעות: דף הקובץ ונתוני הרישוי ב-Commons עבור קובץ בומברג עברו בדיקת מטא־נתונים. אין בכך הוכחה שה-PDF המלא ירד, שהעמודים נקראו או שמראי המקום אומתו. סטטוס המועמד נשאר `rights_verified_pending_scan_download_and_text_review`.

## ניסיון הורדה וחלופה ממקור המראה

הרצת הורדת הסריקות #16 נכשלה עבור קובץ בומברג לאחר שבעה ניסיונות HTTP 429 מ-Wikimedia Commons. בדיקות היחידה עברו; ההורדה והעלאת Artifact של בומברג לא בוצעו. בקובץ הקולומביה התימני שחזר בהרצה זו ההורדה והבדיקה הסתיימו בהצלחה, אך זהו קובץ שכבר אומת בעבר ולכן אין לספור אותו כהתקדמות חדשה.

נמצא פורמט ציבורי של HebrewBooks להורדה ישירה: `https://download.hebrewbooks.org/downloadhandler.ashx?req={ID}`. ברשומת בומברג נוסף מזהה המקור `45298` וקישור מועמד `https://download.hebrewbooks.org/downloadhandler.ashx?req=45298`. הקישור נגזר מפורמט הורדה של HebrewBooks, אך עדיין לא נבדק מול פריט 45298. נוספה לוגיקת fallback מוגבלת: היא תופעל רק אחרי HTTP 429 מ-Commons ורק כאשר מזהה ה-`req` תואם בדיוק למזהה הפריט במניפסט. PDF ממקור זה יאומת לפי חתימת PDF ומספר עמודים 528; גודל הקובץ ו-SHA-256 יתועדו בפועל. אין הנחה שהבייטים זהים לקובץ Commons.

בדיקות היחידה הורחבו כדי לוודא התאמה מדויקת של כתובת ה-fallback למזהה הפריט ודחיית מזהה שונה/HTTP. ההרצה המעודכנת #19 בודקת רק את קובץ בומברג, ללא הורדה חוזרת של קובץ Columbia שכבר אומת בעבר.

## הורדת הסריקה — הושלמה בהצלחה, עם הסתייגות התאמת הקובץ

GitHub Actions run #21:
[52148967848](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52148967848) — הסתיים בהצלחה. Artifact:
[yerushalmi-bomberg-venice-1523-scan](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52148967848/artifacts/17990719009), Artifact ID `17990719009`.

ההורדה הצליחה דרך מקור המראה שהוצהר בדף Commons — HebrewBooks item 45298 — באמצעות:
`https://download.hebrewbooks.org/downloadhandler.ashx?req=45298`

בדיקות בפועל:
- PDF תקין, לא מוצפן, 528 עמודים (אומת ב-pypdf גם לאחר הורדת ה-Artifact).
- גודל הקובץ שהורד: 68,608,467 bytes.
- SHA-256: `a301825dc3dc0426ea15223d75709b71403525a07795dd3dd1c4125f6cabd8d7`.
- SHA-1 שחושב לקובץ שהורד: `4012827cdee4d7a8ea0f442aeb196fc7fa565be6`.
- SHA-1 המופיע במטא־נתוני Commons לקובץ שהועלה: `e743f2516c6e8c597d4d5396544982f107f46645`.

**הסתייגות מהותית:** ה-SHA-1 של הקובץ שהורד אינו תואם ל-SHA-1 של קובץ Commons. לכן הוכחה תקינות של ה-PDF, מספר עמודים נכון, וזהות פריט המקור לפי מזהה HebrewBooks — אך לא הוכחה זהות בינארית או שקילות תוכן מלאה בין עותק HebrewBooks לעותק Commons. ייתכן שהקובץ נארז/נוצר מחדש; אין להסיק זאת בלי השוואת עמודים. נדרש עדיין אימות תוכן והשוואת דפי דגימה.

סטטוס מוצע במניפסט: `scan_downloaded_integrity_verified_pending_source_equivalence_and_text_review`. לא נעשה OCR/תמלול, אין dataset ואין הרשאת אימון. `training_authorized=false`, `dataset_imported=false`, `model_weights_changed=false`.

## אימות חוזר של מלאי הסריקות לאחר עדכון המניפסט

הרצת audit #25:
[52148813557](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52148813557) — הצלחה. סיכום הלוג:
- 1,341 קובצי קטגוריית Leiden.
- 7 קבצים מפורשים, כולם `verified_public_domain_scan`.
- `scan_bytes_downloaded=0` בריצת audit זו (היא סיווגה זכויות בלבד).
- `training_authorized_count=0`; `dataset_created=false`; `model_weights_changed=false`.

המניפסט עודכן ברשומת בומברג עם תוצאת run #21, גודל ה-PDF בפועל ושני הגיבובים. סטטוס הרשומה כעת `scan_downloaded_integrity_verified_pending_source_equivalence_and_text_review`; אין לבלבל זאת עם אימות נוסח או הרשאת אימון.



## איתור עוגני ארבעת קטעי הירושלמי — 30 בדצמבר 2026

הורד מחדש Artifact ‏17990719009 ובוצעה בדיקה עצמאית של PDF בן 528 עמודים. SHA-256 שהתקבל: `a301825dc3dc0426ea15223d75709b71403525a07795dd3dd1c4125f6cabd8d7`; גודל 68,608,467 bytes; PDF תקין ולא מוצפן. ה-SHA-1 של העותק שהורד אינו זהה למטא-נתוני Commons; זהות בינארית/שקילות תוכן בין שני קובצי הסריקה לא הוכחה.

באמצעות שכבת הטקסט/OCR אותרו עוגנים ראשוניים בארבעה עמודים, ולאחר מכן נבדקו תמונות העמודים:

- תרומות י״א:ד׳:ג׳ — עמוד PDF 93, כותרת פרק י״א; מופיע עוגן המילים „החדשות… רגיל… לחבוט… שלשים יום”.
- פסחים ו׳:א׳:ט״ז — עמוד PDF 194, כותרת הפרק השישי בפסחים; מופיע עוגן „מחוץ לתחום… חוץ לירושלים”.
- סוכה ב׳:ז׳:א׳ — עמוד PDF 233, פרק „הישן” בפרק השני; מופיעה המשנה „רבי אליעזר אומר ארבע עשרה סעודות…”.
- בבא קמא ה׳:ב׳:ב׳ — עמוד PDF 435; מופיע עוגן „הקדר שהניח קדירותיו… הוזק בהן פטור”. הכותרת/מספור הפרק המודפס אינם תואמים באופן מובן מאליו למראה המודרני; נדרשת התאמה מפורשת.

**חשוב:** שכבת OCR שימשה לאיתור בלבד, לא כמקור לתמלול. לא נוצר תמלול, לא נעשתה החלפת מקור, ולא שונו הרשאות. ארבעת המראים עדיין מועמדים בלבד, עד תמלול עצמאי מהצילום, מיפוי דף/טור/הלכה ואימות כתיב.

הפרטים המובְנים נשמרו ב-`YERUSHALMI_BOMBERG_1523_EXCERPT_LOCATORS_2026-12-30.json` ובמניפסט `external_public_domain_scan_sources.jsonl`.
