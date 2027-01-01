# בבא מציעא כ״ז ע״א:א׳ — עדי נוסח סרוקים, מיפוי עמודים וזכויות — 31.12.2026

**ענף:** `torah-ws1-sft-format-20261231`  
**מטרה:** תיעוד מיפוי מדויק לעדי נוסח נוספים עבור בבא מציעא כ״ז ע״א:א׳, אימות זהות קובצי הסריקה ומצב הזכויות ברמת פריט.  
**החלטה:** נמצא עד כתב־יד בעל סימון Public Domain Mark 1.0 של BSB, שמיפויו לעמוד מכסה את 27a:1. עדיין אין תמלול עצמאי או קולציה תו־לתו של המקטע מתוך כתב־היד; לכן המקור נשאר `pending` ואינו מורשה לאימון.

## 1. עוגן ההשוואה הקיים

- מראה מקום: בבא מציעא כ״ז ע״א:א׳.
- המקור הדיגיטלי ששימש עוגן: Sefaria, `Wikisource Talmud Bavli`, מקור `he.wikisource.org`, רישיון מוצג: CC BY-SA.
- אורך המחרוזת: 125 תווים.
- SHA-256: `86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766`.
- מחרוזת זו נשמרה כעוגן השוואה בלבד. זכויות Wikisource/Koren והיסטוריית התורמים נשארו בנפרד pending.

## 2. מיפוי Sefaria Manuscripts המדויק

קריאות GET בלבד ל:
- `https://www.sefaria.org/api/manuscripts/Bava_Metzia.27a`
- `https://www.sefaria.org/api/manuscripts/Bava_Metzia.27a.1`
- `https://www.sefaria.org/api/related/Bava_Metzia.27a.1`

החזירו HTTP 200 ובכל אחד שלושה עדים:
1. דפוס בומברג, ונציה 1523.
2. כתב־יד מינכן 95, 1342.
3. דפוס וילנא–ראם, 1880–1886.

במענה הממוקד ל-`Bava_Metzia.27a.1` כל שלושת העדים כוללים `anchorRefExpanded` עם המראה המדויק. אין צורך לנחש מספר עמוד לפי שכנים.

### קובצי התמונות של Sefaria (הורדה לעיון בלבד)

| עד | page_id | HTTP | גודל בתים | SHA-256 |
|---|---|---:|---:|---|
| בומברג 1523 | `Bava Metzia 27a` | 200 | 323,897 | `871676a76e8cc04c697759c03e0d1201d7561cfbaca95f82a3d512df2474cd28` |
| מינכן 95 | `Cod. hebr. 95 pg. 0598` | 200 | 3,056,532 | `4315a30c39df02d95f0fd2c972551d2022669462cc946851f99db0a133e0bf31` |
| וילנא–ראם | `Bava Metzia 27a` | 200 | 551,424 | `e6968c45fe7fd305cfdf0b5ee04130e3906665d987720f13198401ddc0f951d4` |

התמונות נשמרו כראיות עיון בלבד, לא כנתוני אימון.

## 3. כתב־יד מינכן 95 — BSB Cod.hebr.95 — ממצא הזכויות החזק ביותר

### זיהוי קטלוגי ומיפוי העמוד
- מוסד: Bayerische Staatsbibliothek (BSB), מינכן.
- מזהה אובייקט דיגיטלי רשמי: `bsb00003409`.
- קטלוג/סימול: `Cod.hebr. 95`.
- תאריך כתב־היד: 1342; 573 עלי קלף.
- מניפסט IIIF Presentation API v3:
  `https://api.digitale-sammlungen.de/iiif/presentation/v3/bsb00003409/manifest`
- מניפסט BSB מציג 1,165 canvases.
- עמוד Sefaria `Cod. hebr. 95 pg. 0598` תואם ל-BSB canvas 598, אינדקס אפס־מבוסס 597, תווית: `297v (0598)`.
- מזהה canvas:
  `https://api.digitale-sammlungen.de/iiif/presentation/v3/bsb00003409/canvas/598`
- קובץ BSB המקורי ברזולוציית IIIF מקסימלית:
  `https://api.digitale-sammlungen.de/iiif/image/v3/bsb00003409_00598/full/max/0/default.jpg`
- מידות: 3292×3972; 3,870,912 בתים.
- SHA-256 של קובץ BSB:
  `6badd947d62e399136e4d3001d78ef0ff379d6ef5897ad9b8fa159b63d2b5c85`.

### התאמת צילום Sefaria למקור BSB
בוצעה השוואת תכונות תמונה בין צילום Sefaria של מינכן 95 לבין קובץ BSB:
- SIFT keypoints: 5,000 בכל תמונה.
- התאמות שעברו Lowe ratio: 1,433.
- התאמות RANSAC inliers: 1,400 (כ-97.7%).
- טרנספורמציה גאומטרית: קנה מידה בקירוב 1.646, ללא שינוי פרספקטיבי משמעותי.
- מתאם גווני אפור לאחר שינוי גודל: 0.9673.

**מסקנה מוגבלת ומדויקת:** שתי התמונות מציגות את אותו צילום עמוד/אותו מקור סרוק, כאשר תמונת Sefaria היא עיבוד מוקטן של תמונת BSB. זה מאמת את קשר הקובץ ואת מיפוי העמוד; אין בכך תמלול עצמאי של כתב־היד או אימות תו־לתו של 27a:1 מתוך הכתב.

### זכויות
- שדה `rights` במניפסט הפרטני של BSB: `https://creativecommons.org/publicdomain/mark/1.0/` — Public Domain Mark 1.0.
- ה-`requiredStatement` מציין את Bayerische Staatsbibliothek כמחזיקה וכמי שביצעה את הדיגיטציה.
- תנאי BSB קובעים שתמונות המסומנות Public Domain Mark 1.0 זמינות להורדה ולשימוש חופשי, ואינן כפופות לתנאי השימוש הרגילים של אתר הדיגיטציה.
- זהו בסיס זכויות חיובי ברמת פריט הסריקה של BSB, ולא רק תווית כללית של מאגר Sefaria.
- הייחוס המוסדי כפי שמופיע ב-IIIF: Bayerische Staatsbibliothek, München; Digitized by Bayerische Staatsbibliothek. אין להוסיף ייחוס אחר שלא נדרש במניפסט.

**מה עדיין נדרש לפני אישור מקור:** קולציה ידנית תו־לתו של המקטע המדויק מתוך כתב־היד; תיעוד היכן הוא נמצא על העמוד; הפרדה מדויקת בין גוף הטקסט לבין הערות שוליים/שוליים; בדיקה שהמקטע הוא אכן העד המתאים למטרת הקורפוס. אין לבצע תמלול באמצעות OCR כתחליף לבדיקת מקור.

## 4. וילנא–ראם 1880–1886 — NLI manifest עם Public Domain Free Use, אך קובץ עמוד לא הותאם

- מקור Sefaria מצביע אל רשומת NLI `NNL_ALEPH001300957`.
- נפתחה רשומת MARC/IIIF מאוחדת: `NNL_ALEPH21215750050005171`.
- מניפסט:
  `https://iiif.nli.org.il/IIIFv21/DOCID/NNL_ALEPH21215750050005171/manifest`
- מניפסט HTTP 200; מציג `license` אל מדיניות NLI Public Domain Free Use ואת הייחוס `מאוסף הספרייה הלאומית`.
- מטא־נתונים מזהים: דפוס וילנא, האלמנה והאחים ראם, תר״מ–תרמ״ו / 1880–1886.
- נמצאו שלושה canvases מועמדים עם תוויות `000204363345-0027_M`, `000204363345-0127_M`, `000204363345-0227_M`, והורדו שלוש תמונות. בדיקה חזותית של התמונות הללו **אינה** מראה התאמה לתמונת Sefaria Romm של בבא מציעא כ״ז ע״א. לכן הן אינן הוכחה שעמוד Sefaria Romm המסוים נובע מאחת מהן.
- רשומת NLI והצהרת PD חיוביות לגבי אובייקט ה-IIIF המאוחד; אבל אין להסיק מכך באופן אוטומטי שכל עותק תמונה שמוגש דרך Sefaria הוא אותו אובייקט.
- נדרש מיפוי פריט/עמוד חד־חד־ערכי לפני שימוש בתמונת Sefaria Romm כנתון.

## 5. דפוס בומברג, ונציה 1523

- מיפוי Sefaria מציג מראה מדויק ועמוד עם `anchorRefExpanded` עבור 27a:1.
- הצילום נבדק חזותית ונמצא שהדף מתאים לכ״ז ע״א ושהמקטע מתחיל בעמודה המרכזית.
- המקור במטא־נתוני Sefaria מצביע אל `rosetta.nli.org.il`, אבל לא נמצא עדיין מזהה NLI/IIIF פרטני שמחבר את תמונת Sefaria המדויקת לרישיון/אובייקט מקור מסוים.
- רשומת NLI אחרת של דפוס בומברג אינה נחשבת ראיית זכויות לתמונה זו ללא התאמה חד־חד־ערכית.
- סטטוס זכויות לתמונת בומברג הספציפית: pending; לא לייבא.

## 6. החלטה מעודכנת והגבלות

| עד | עמוד 27a:1 ממופה | התאמת תמונת המקור | זכויות ברמת הפריט | החלטה |
|---|---|---|---|---|
| מינכן 95 / BSB | כן — Canvas 598 / 297v (0598), Sefaria page 0598 | חזקה מאוד: 1,400 RANSAC inliers מול 1,433 matches | BSB PDM 1.0 + תנאי BSB לשימוש חופשי | מועמד PD מועדף; נדרשת קולציה תו־לתו |
| וילנא–ראם / NLI | Sefaria ממפה את 27a, אבל NLI candidate canvases 27/127/227 לא הותאמו | לא הוכחה התאמה של קובץ העמוד | NLI manifest PD Free Use, ייחוס NLI | pending התאמת קובץ/עמוד |
| בומברג / NLI Rosetta | כן, Sefaria page 27a / anchor 27a:1 | עוגן חזותי ב-Sefaria; לא מופה לרשומת Rosetta/NLI מסוימת | לא הוכח לרמת התמונה | pending rights |

### דגלי בטיחות
- `training_authorized=false`
- `dataset_imported=false`
- `dataset_created=false`
- `model_weights_changed=false`
- `source_transcription_created=false`
- לא נפתח Blind/Test, לא שונו חלוקות, לא הופעל אימון.
- שום רישיון של BSB או NLI לא מועתק לעד אחר או לתמונת Sefaria שאינה ממופה לאותו אובייקט.

## 7. הרצות וראיות שמורות
- Sefaria locator + image downloads: [run 53039421748](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53039421748), artifact `18360258527`.
- BSB/NLI item-level rights and image matching: [run 53040321416](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53040321416), artifact `18361236596`.
- Initial BSB/NLI rights metadata: [run 53039921568](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53039921568), artifact `18360995674`.

## 8. מקורות רשמיים
- BSB IIIF manifest: https://api.digitale-sammlungen.de/iiif/presentation/v3/bsb00003409/manifest
- BSB BSB-ID / Cod.hebr.95: https://www.digitale-sammlungen.de/en/view/bsb00003409
- BSB Use and Service: https://www.bsb-muenchen.de/en/collections/images/use-and-service/
- Sefaria Manuscripts API: https://developers.sefaria.org/reference/get-manuscripts
- NLI IIIF manifest: https://iiif.nli.org.il/IIIFv21/DOCID/NNL_ALEPH21215750050005171/manifest
- NLI Public Domain Free Use: https://www.nli.org.il/contenteditors/pages-for-terms-of-use/public-domain-free-use

## תיקון תאריך — Florence F8/F9 מהמאה ה־13 (31.12.2026)

נמצא עד נוסח קדום יותר מכתב־יד מינכן 95:
- תיקון מהותי: אף ש-NLI Ktiv מציג 1177 ברשומה המאוחדת, מחקר קודיקולוגי אקדמי קובע ש-F7 / II.1.7 מתוארך ל-1177 ואילו F8/F9 / II.1.8–9, שבהם בבא מציעא, הם מהמאה ה־13. אין לייחס את תאריך F7 ל-F8/F9.
- היקף: 334, 314 ו-349 עמודים (מספור לטיני).
- הכרך השני כולל במפורש בבא קמא ובבא מציעא; הכרך השלישי כולל בבא בתרא, סנהדרין ושבועות.
- אינדקס כתבי היד התלמודיים של NLI משייך את Florence II.1.8–9 לבבא מציעא כ״ו ע״א–כ״ז ע״א ולכ״ז ע״א–כ״ז ע״ב; מראה המקום 27a מכוסה ברמת האינדקס, אך לא אותר עמוד מדויק.

### גישה וזכויות
- רשומת Ktiv: `PNX_MANUSCRIPTS990001978950205171-1`.
- תיאור תנאי השימוש ב-Ktiv: לייחס בנוסח "From the collection of the Biblioteca Nazionale Central di Firenze, The National Library of Israel. 'Ktiv' Project, The National Library of Israel."
- Ktiv מציין שצפייה בפריט אפשרית רק מתוך בניין הספרייה בשל מגבלות תנאי השימוש.
- שימוש מעבר לייחוס המפורט מחייב פנייה לספריית המקור (Biblioteca Nazionale Centrale di Firenze).
- ניסיון לפתוח את פריט Ktiv ב-viewer לא סיפק צפייה. ניסוי קריאה אוטומטי של דף NLI נחסם ב-HTTP 403; לא בוצע download של סריקה ולא נמצאה הרשאה מסחרית ל-AI/SFT/LoRA.
- ארבעת הקישורים ל-Maagarim שנבדקו מפנים למסכתות קודשים (מעילה, כריתות, תמורה ותמיד), ולא נמצאה בהם גישה לטקסט בבא מציעא מתוך הכרך השני.

### החלטה
- זהו עד קדום וממופה ברמת מסכת ודף, אך אין עמוד סרוק מדויק/קובץ תמונה/תמלול זמין מרחוק שאפשר לקולציה.
- זכויות שימוש מסחרי ואימון משקולות לא אושרו; נדרש אישור מספריית פירנצה.
- סטטוס: `pending_remote_scan_and_holding_library_permission`.
- אין תמלול, אין ייבוא, `training_authorized=false`, `dataset_created=false`, `model_weights_changed=false`.

מקורות:
- NLI Ktiv record: https://www.nli.org.il/he/discover/manuscripts/hebrew-manuscripts/itempage?docId=PNX_MANUSCRIPTS990001978950205171-1&scope=&vid=MANUSCRIPTS
- NLI Talmudic Manuscripts, Talmud4: https://www.nli.org.il/he/discover/judaism/jewish-bookshelf/oral-torah/talmudic-manuscripts/talmud4
- TECA BNCF inventory: https://teca.bncf.firenze.sbn.it/manos/browse.jsp?idF=14
- HebrewPal manuscript description: https://www.hebrewpalaeography.com/data/items/125/

## עד נוסף — Hamburg Cod. hebr. 19 (165), 1184 לפי הקטלוג המוסדי — 31.12.2026

נוסף עד חשוב נוסף לבדיקת נוסח בבא מציעא:
- ספרייה מחזיקה: Staats- und Universitätsbibliothek Hamburg Carl von Ossietzky; קטלוג 7106; סימול `Cod. hebr. 19 (165)`.
- כתב־היד כולל את שלוש מסכתות הבבות; 223 עלי קלף, עם חסרים בעמודים. הסופר: יצחק הסופר בר חנינאי; מקום כתיבה: ג׳ירונה.
- תאריך: המקור המוסדי של אוניברסיטת המבורג ומחקר אקדמי נוסף מציינים אלול 4944 / 1184. לעומת זאת, Hachi Garsinan 2019 מציין 1148 ומציג את נוסח הקולופון. לכן 1184 הוא התאריך המועדף לפי שני המקורות המוסדיים/האקדמיים, אך הפער מתועד עד בדיקה ישירה של הקולופון.
- הקטלוג האקדמי של המבורג מזהה את fol. 146v כסיום בבא מציעא ואת fol. 147r כתחילת בבא בתרא. זה מאמת את קיום המסכת בכתב־היד, אך אינו מיקום של דף כ״ז ע״א:1.
- קיימת מהדורת פקסימיליה פוטו־מכנית מאת Lazarus Goldschmidt משנת 1913 (מהדורה מוגבלת של 75 עותקים) והדפסה חוזרת מ-1969. לא אותרה סריקה דיגיטלית מלאה של כתב־היד או של הפקסימיליה.
- לא אומתו זכויות של קובץ דיגיטלי מודרני, רישיון לתמונות או הרשאה לשימוש מסחרי ב-SFT/LoRA. אין להשליך את גיל הטקסט על זכויות התצלום/המהדורה.

**החלטה:** מועמד למחקר בלבד. אין עמוד מדויק ל-27a:1, אין תמונה מקוונת של אותו עמוד, אין קולציה ואין הרשאת אימון. `training_authorized=false`.

מקורות:
- Hamburg manuscript cultures (Cod. hebr. 19, 1184, fols. 146v–147r): https://fiona.uni-hamburg.de/21507602/manuscript-cultures-06.pdf
- Katz & Gershuni (2023), colophon / date 1184: https://www.degruyterbrill.com/document/doi/10.31826/9781463244019-005/html
- Hachi Garsinan (2019), Hamburg 165 and conflicting year 1148: https://bavli.genizah.org/Content/pdfFile/Introductions_B/Introductions_Eng/Bbackground%20to%20complete%20mss%202019.pdf

## בדיקת קריאה ידנית של צילום BSB — תוצאת הקולציה — 31.12.2026

בוצעה בדיקה חזותית של תמונת המקור BSB canvas 598 ברזולוציה 3292×3972 וכן של חיתוכים מקומיים ברזולוציה המקורית:
- ניתן לזהות בלוק טקסט צפוף, אזור טקסט צדדי/שולי והערות נוספות.
- כתב היד קריא בחלקים, אך בבדיקה הנוכחית לא ניתן לקרוא בביטחון את כל המילים של מקטע בבא מציעא 27a:1.
- לא הושג תיחום מהימן בין שורות גוף הגמרא להערות/גליונות.
- לא נעשה שימוש ב-OCR; לא נוצר תמלול, לא הושוו תווים ולא נרשם "match" למקטע עצמו.
- מיפוי Sefaria ל-`Bava Metzia 27a:1` ול-`Cod. hebr. 95 pg. 0598` נשאר ראיית locator/anchor בלבד. התאמת קובץ Sefaria לתמונת BSB מאמתת זהות צילום, לא את תוכן המקטע.

**הכרעה:** זכויות הסריקה ומיפוי העמוד חיוביים; קולציה תו־לתו והפרדת גוף/שוליים עדיין חסרות. נדרשת בדיקה ידנית של מומחה פליאוגרפיה/קורא כתב־יד. עד אז: `training_authorized=false`, אין ייבוא ואין אימון.

## אימות טווח מסכת בעדי כתבי־יד נוספים — Hachi Garsinan

הטבלה `Complete manuscripts, by tractate` של Hachi Garsinan (2017/2019) מסווגת את בבא מציעא כולה בין העדים הבאים:
- Hamburg, Cod. hebr. 19 (165), קטלוג 7106 — Entire tractate.
- Florence, II.1.8, קטלוג 468 — Entire tractate.
- Munich, Cod. hebr. 95, קטלוג 7204 — Entire tractate.

זה מאמת נוכחות מסכת בבא מציעא בעדים אלה ברמת המסכת, אך **אינו** נותן מיקום עלה/עמוד ל-27a:1, צילום מדויק או רישיון שימוש לקובץ דיגיטלי. מקור הטבלה:
https://bavli.genizah.org/Content/pdfFile/Introductions_B/Introductions_Eng/Complete%20Manuscripts%20-%20by%20tractate.pdf

## מגבלת שימוש בפורטל FJMS / Hachi Garsinan — 31.12.2026

תנאי השימוש של FJMS (https://fjms.genizah.org/) נבדקו ישירות:
- השימוש במידע המוצג בפורטל מוגבל ללימוד ולמחקר אישי; תנאי הפורטל אוסרים שימוש מסחרי.
- התמונות הדיגיטליות שייכות לבעלים המצוינים בפורטל, וכל הורדה, אחסון, העתקה, הדפסה, שכפול, פרסום או העברה של תמונה מחייבים הסכמה כתובה של בעלי התמונה ושל FJMS.
- זכויות היוצרים בנתונים נלווים — זיהויים, תעתיקים, נתונים קטלוגיים, תרגומים וצירופים — שייכות למחברים/לבעלי הזכויות המתאימים.
- לכן טבלת "Complete manuscripts, by tractate" שימשה כאן רק לאיתור ביבליוגרפי של עדים המכילים את בבא מציעא. לא הורדו תמונות או תעתיקים מהפורטל, לא הועתקו לנתוני אימון, ואין הרשאה לשימוש מסחרי בנתוניו.
- גם אם כתב־היד המקורי או צילום מוסדי אחר מסומן Public Domain, אין להעתיק אוטומטית את ההרשאה לתמונת FJMS או לתעתיק FJMS.

החלטה: FJMS images/transcriptions/catalog data — excluded from commercial training absent separate written permission from all relevant rights holders and FJMS. אין שינוי בהחלטת מקור Bava Metzia; `training_authorized=false`.

## חלופת סריקה חדשה ומועדפת — NLI Slavuta, כרך בבא מציעא 1808–1813 — 01.01.2027

### זיהוי העותק וזכויות
- רשומת NLI: `NNL_ALEPH990012632140205171`, כותרת `מסכת בבא מציעא מן תלמוד בבלי`.
- MARC / IIIF DocID: `NNL_ALEPH21184813640005171`.
- מניפסט: https://iiif.nli.org.il/IIIFv21/DOCID/NNL_ALEPH21184813640005171/manifest
- המניפסט כולל 304 canvases, ושדה `license` מצביע למדיניות NLI Public Domain Free Use; הייחוס: `מאוסף הספרייה הלאומית`.
- מטא־נתונים: סלאוויטא, דפוס דוב בער בן ישראל סג״ל ודוב בער בן פסח, תקס״ח–תקע״ג (1808–1813), 17 כרכים, עברית.
- שער הכרך באותו מניפסט: Canvas `FL128443471`, תווית `jpg_00003_B`, עמוד רצף 5. השער מציין בבירור `מסכת בבא מציעא` ו-`תלמוד בבלי`. לכן אין מדובר בסריקה של מסכת אחרת או בהסקת זהות מרשומה כללית בלבד.

### דף היעד והמילים המבוקשות
- Canvas: `FL128443865`, תווית רצף `jpg_00026_B`, עמוד רצף 51 (אינדקס 50).
- URL לתמונה המקורית: https://iiif.nli.org.il/IIIFv21/FL128443865/full/max/0/default.jpg
- בראש הדף מודפס סימון הדף `כז`.
- SHA-256: `8b0d97d557950ebd124ef0e184cbf1948b72d6f3c73f4b9f2286e836a2f5dc2d`.
- מידות: 1863×2982; 2,099,021 בתים.
- בבדיקה חזותית ברזולוציה מלאה ובחיתוך של העמודה המרכזית, מופיע המקטע המבוקש החל מ-`בלוקח מן התגר` ועד `...בלוקח מבעל הבית חייב להחזיר`. הוא מופיע בגוף הגמרא המודגש בעמודה המרכזית; עמודות הפירוש הקטנות משני הצדדים מובחנות ממנו.
- המקטע הושווה חזותית לעוגן Sefaria/Wikisource בן 125 התווים, SHA-256 `86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766`. לא נוצר תמלול חדש, ולא נעשה שימוש ב-OCR.
- הסתייגות מיפוי: בדף המודפס מופיע מספר הדף `כז`, אך לא מופיע בו סימון א/ב מפורש. שיוך המקטע ל-`27a:1` נשען על התאמת הנוסח למראה המקום של Sefaria/Wikisource, ולא על סימון א/ב עצמאי בסריקה. יש לשמר זאת בשדה provenance ולא להציג את הסימון הפיזי כאילו מוכיח לבדו את האות א׳.

### זכויות — תחום ומה עדיין לא הוכרע
- רישיון NLI של מניפסט הכרך: Public Domain Free Use. מדיניות NLI מאפשרת שימושים חוקיים, לרבות שימוש מסחרי, בכפוף לדין ולתנאי הייחוס.
- הייחוס המוצהר במניפסט: `מאוסף הספרייה הלאומית`.
- זהו בסיס זכויות חיובי ברמת סריקת כרך בבא מציעא והעמוד המסוים, להבדיל מהמניפסט הקודם של דפוס ראם שהתגלה כעמודי פסחים.
- רישיון NLI אינו מזכיר במפורש SFT/LoRA או שינוי/הפצת משקולות. לכן סטטוס הזכויות של הסריקה הוא חיובי, אך שער הרשאת האימון המסחרי של הפרויקט נשאר `pending` עד החלטת היקף משפטית מתועדת.
- אין ייבוא, אין dataset, אין אימון ואין שינוי משקולות.

### ראיות שמורות
- Contact sheets לכל רצף NLI: [run 53116750435](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53116750435), artifact `18392641162`.
- שש תמונות ברזולוציה מלאה של עמודים סמוכים: [run 53117621116](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53117621116), artifact `18392088488`.
- קובץ מלא: `jpg_00026_B.jpg`; חיתוך עיון: `jpg_00026_B-target-crop.jpg` (החיתוך אינו תמלול ואינו נתון אימון).

## תיקון false lead — NLI Romm 252 canvases
בדיקה אוטומטית של כל 252 עמודי מניפסט NLI קודם (רשומה מאוחדת של דפוס ראם) והורדה חזותית של חמשת המועמדים המובילים העלו שהם עמודי פסחים/שער, ולא בבא מציעא. אין לייחס את רישיון המניפסט ההוא לתמונת Sefaria Romm של בבא מציעא; המסלול נסגר כ-`false_lead_wrong_tractate`.
