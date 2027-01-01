# ביקורת סגירת מקורות SFT — 31 בדצמבר 2026

**מאגר:** `kerenliron123-collab/GemachStationBuild`  
**ענף מחקר:** `torah-ws1-sft-format-20261231`  
**היקף:** ביקורת 15 רשומות המקור הממתינות, התכתבויות קיימות, חלופות נחלת הכלל, ושמירת גבולות האימון.  
**תוצאה:** 0 מתוך 15 מקורות נוספים אושרו לאימון; 15/15 נשארו `pending` ו-`training_authorized=false`. לא נבנה מחדש המאגר המאושר, לא שונו מחיצות, לא נפתח Blind, לא הופעל אימון ולא שונו משקולות.

## 1. מאגר Tanach.us הקיים — ללא שינוי

המאגר הקנוני נשאר Artifact `18328721142`:
- Train: 33,144
- Validation: 6,630
- Test ציבורי ונפרד: 5,300

המקור המאושר למאגר זה הוא Tanach.us UXLC 2.6 build 27.7 בלבד, בהתאם לאישור המפרסם ולרישום המקור המדויק. אין להחיל את ההרשאה הזו על חמשת מקורות MAM או על כל אחד מ-14 המקורות האחרים. לא נוצר Artifact חלופי ולא בוצעה בנייה חוזרת.

## 2. בדיקת 15 הרשומות — אחת אחת

כל 15 מזהי המקור נמצאו ב-`training_rights_decisions.jsonl`; יש 15 החלטות ייחודיות ואין מזהה חסר או כפול. כל ההחלטות הן `pending`, וכל הדגלים `training_authorized=false`.

| # | מקור ומראה מקום | מהדורה / רישיון רשום | תוצאה והחסם הספציפי |
|---:|---|---|---|
| 1 | תנ״ך — בראשית ל״א:ל״ט (`tanakh-d898ea63697883bb01a8`) | Miqra according to the Masorah / CC BY-SA | לא אושרה: חסרים revision/contributor lineage ואסמכתה לגרסת הרישיון ולייחוס של הקטע; אין אישור/תיעוד מספק להיקף SFT, עדכון משקולות והפצה תחת תנאי ShareAlike. |
| 2 | תנ״ך — יחזקאל כ״ז:י״א (`tanakh-75c8b23f534463c7b0c9`) | אותה מהדורה / CC BY-SA | אותו חסם: תורמים וגרסת דף מדויקים, התאמת נוסח חיצונית וייחוס פרטני לא נסגרו; אין מסלול ShareAlike מתועד להפצת מודל/משקולות. |
| 3 | תנ״ך — ישעיהו י״א:י״ד (`tanakh-f0dc58c811cecc5be9c1`) | אותה מהדורה / CC BY-SA | אותו חסם; לא נמצאה בתיבת Gmail התכתבות מהותית עם בעל זכויות/מנהל מהדורת MAM. |
| 4 | תנ״ך — ירמיהו ל״ח:י׳ (`tanakh-93f55d26fbecc1ba3654`) | אותה מהדורה / CC BY-SA | אותו חסם; גיבוב פנימי תקין אינו מוכיח התאמה חיצונית לגרסת המקור או שרשרת זכויות. |
| 5 | תנ״ך — בראשית א׳:ג׳ (`tanakh-genesis-1-3-additional-20261224`) | אותה מהדורה / CC BY-SA | אותו חסם; לא נמצאה הרשאה ייעודית לקטע/גרסה או תיעוד מספק לתנאי הייחוס ו-ShareAlike. |
| 6 | בבלי — יומא ל״ח ע״א:ו׳ (`gemara_bavli-867f1ff2dafcfcdc9b58`) | Wikisource Talmud Bavli / CC BY-SA | לא אושרה: תשובת Wikimedia היא תשובת מתנדב שאינה הצהרה רשמית; אין היסטוריית תורמים/revision מאומתת. שכבת החלוקה/הפיסוק המבוססת על Koren אינה מוסדרת. |
| 7 | בבלי — ברכות ל״ו ע״ב:י״ז (`gemara_bavli-8c6b91ce92d51402d086`) | אותה מהדורה / CC BY-SA | אותם חסמים: זהות התורמים וגרסת הקטע לא אומתו; אין אישור Koren לגבי היקף הרשאת החלוקה/פיסוק או שימוש אימוני. |
| 8 | בבלי — סנהדרין ז׳ ע״א:ח׳ (`gemara_bavli-65c3bb2dddb2b69356ff`) | אותה מהדורה / CC BY-SA | אותם חסמים; פנייה ל-Sefaria ול-Koren מ-30.12 קיבלה אישורי קבלה אוטומטיים בלבד. |
| 9 | בבלי — חולין צ״ד ע״א:ז׳ (`gemara_bavli-c9ed9b3aae6acfa0a814`) | אותה מהדורה / CC BY-SA | אותם חסמים; תשובת המתנדב על פקיעת זכויות הטקסט התלמודי אינה מסדירה את שכבת Koren או את גרסת הייצוא המדויקת. |
| 10 | בבלי — בבא מציעא כ״ז ע״א:א׳ (`gemara_bavli-86c745d083600e77c26b`) | אותה מהדורה / CC BY-SA | pending נוסף ליומן; לא נכלל בפניית Wikimedia המקורית. אין revision/contributor lineage, אין בירור שכבת Koren ואין התאמה מאומתת לסריקת וילנא–ראם 1882; מיקום דף כ״ז ע״א בסריקה טרם אומת. |
| 11 | ירושלמי — תרומות י״א:ד׳:ג׳ (`gemara_yerushalmi-2722de7dd33de4e4859a`) | Guggenheimer / De Gruyter / CC BY 4.0 | רישיון הכרך זוהה; הייצוא אינו תואם לגמרי לכתיב המודפס (למשל „רגילין/שלשים” לעומת „רגילים/שלושים”). חסרים מזהה snapshot/מקור שכבת הייצוא, ייחוס פרטני ואישור בעל הזכויות להיקף האימון. |
| 12 | ירושלמי — סוכה ב׳:ז׳:א׳ (`gemara_yerushalmi-6999f28370d328260dc0`) | אותה מהדורה / CC BY 4.0 | בדיקת העמודים תיקנה את החשד הראשוני: הצורות „לוכל” ו„לילי” מופיעות גם בדפוס וגם בייצוא. למרות התאמה נקודתית זו, גרסת הייצוא/שרשרת המקור והייחוס המלא טרם נסגרו; אין אישור מהותי מבעל הזכויות לשימוש האימוני. |
| 13 | ירושלמי — פסחים ו׳:א׳:ט״ז (`gemara_yerushalmi-96b8fa495c67294126ae`) | אותה מהדורה / CC BY 4.0 | נמצאו הבדלי כתיב/ניקוד בין העמוד המודפס לייצוא (למשל „הרכבתו/לירושלים” לעומת „הרכָבוֹ/לירושלם”). נדרש snapshot והכרעה איזו שכבת טקסט מורשית; אין אישור אימון מהותי. |
| 14 | ירושלמי — בבא קמא ה׳:ב׳:ב׳ (`gemara_yerushalmi-0cea43ba30caedb73342`) | אותה מהדורה / CC BY 4.0 | בדיקת העמוד תיקנה את החשד הראשוני: „הוזק בהן פטור” תואם בין העמוד לייצוא. נותרו התאמת מראה המקום/מספור, גרסת הייצוא, ייחוס ואישור בעל הזכויות להיקף SFT/LoRA/משקולות. |
| 15 | שולחן ערוך — אורח חיים קי״ז:ד׳ (`shulchan_aruch-8b59fda9120fb9e9f49d`) | Maginei Eretz, Lemberg 1893 / Public Domain לפי Sefaria ו-NLI | בסיס PD חיובי ברשומת NLI המדויקת, אך הקשר בין רשומת הזכויות לאובייקט הסריקה ולקובץ הייצוא טרם הוכח. אין סריקה מלאה מאומתת/גיבוב, ואין הפרדה מוכחת בין גוף השו״ע והגהות הרמ״א לבין 25 שכבות המפרשים. בדיקת סעיפים אחרים באותה מהדורה אינה מאשרת את קי״ז:ד׳. |

### גבול האימות

- הוולידטור מאמת בכל 15 הרשומות שלמות פנימית: התאמת `source_text` ל-`approved_text`, גיבוב SHA-256 והתאמה בין מזהי המקור להחלטות.
- בדיקות אלו אינן מוכיחות שהנוסח תואם לעותק סרוק/ייצוא חיצוני חי של אותה מהדורה. בדוח הזכויות מצוין במפורש שלא נשמרה השוואה חיצונית מלאה של כל 15 הקטעים.
- ארבעת קטעי Guggenheimer נבדקו עמוד-מול-ייצוא באופן ממוקד, אך לא כל ארבעת הקטעים הגיעו להתאמה מלאה של כל שכבת הטקסט; שתי אי-התאמות כתיב נותרו, ושתי התאמות נקודתיות אינן סוגרות רישוי.
- לא נמצאה התכתבות מהותית ב-Gmail עם MAM. לא נמצאה תשובה מהותית מ-Koren, Sefaria או De Gruyter נכון לבדיקה זו. לא נשלחה הודעה חדשה ולא נוצרה טיוטת שליחה.

## 3. חלופות שנבדקו — אינן עדיין מקורות מאושרים

| תחום | חלופה | מה אומת | מה עדיין נדרש |
|---|---|---|---|
| תנ״ך | Westminster Leningrad Codex (WLC), eBible.org | דף המקור מצהיר שטקסט ה-WLC העברי הוא Public Domain ומציע קובצי טקסט להורדה. נתוני lemma/morphology הם שכבה נפרדת ברישיון CC BY-SA 3.0 ואין לכלול אותם בטעות כטקסט PD. | הורדת snapshot מתוארך, גיבוב הקובץ, אימות מיפוי פסוקים/כתיב/ניקוד, תיעוד ייחוס והפרדה מוחלטת מנתוני lemma/morphology. זוהי מהדורה חלופית, לא MAM; מאגר Tanach.us הקיים כבר מספק את בסיס התנ״ך ואין צורך לבנותו מחדש. |
| בבלי | פריטי תלמוד בבלי ב-NLI: `NNL_ALEPH990012823910205171`, `NNL_ALEPH990020920390205171` וכן מועמדים נוספים במניפסט | רשומות NLI מסוימות מסומנות „נחלת הכלל – שימוש חופשי”, לרבות שימוש מסחרי. | הורדת סריקה מלאה, אימות דפוס/שנה/עותק, מיפוי הדף המדויק לכל מראה מקום, הפרדת גוף הגמרא מרש״י/תוספות/הגהות, ושמירת ייחוס. תווית הקטלוג לבדה אינה טקסט מאומת. |
| ירושלמי | כתב־יד ליידן Or. 4720 / Scaliger 3, הועתק ב-1289 | דף Commons של סריקת דוגמה מציג Public Domain Mark 1.0 ומזהה מקור Internet Archive/ספריית אוניברסיטת ליידן. זהו כתב־יד מלא חשוב, ולכן חלופה שאינה תלויה בייצוא Guggenheimer. | הורדה/אימות של קובץ הסריקה המלא, מיפוי folio/עמוד לכל קטע, תמלול עצמאי מדויק, hash, ייחוס ובדיקת תנאי הגישה/הפריט. |
| ירושלמי | דפוס בומברג, ונציה 1523 | ארבעה עוגני קטעים זוהו חזותית בבדיקה קודמת. | 0/4 התאמות תווים מלאות ו-0/4 מיפויים מלאים לעלים/עמודות בדפוס; נדרשת קולציה מדויקת. |
| רמב״ם | סריקות משנה תורה ורשה–וילנה / HebrewBooks / Commons | קובצי הסריקה מסומנים PD/PDM; עמודים זוהו חזותית ליסודי התורה ה׳:א׳, תלמוד תורה א׳:ו׳ ובית הבחירה ד׳:א׳. | אימות מדויק של דפוס/עותק ושער, גיבוב PDF מלא, תמלול עצמאי, הפרדה גאומטרית מגופי המפרשים והגהות, והשוואת תווים. עבדים א׳:א׳ עדיין ללא עמוד מדויק. |
| רמב״ם | Mechon Mamre / Torat Emet 363 | נבדקו תנאי המקור ומטא-נתוני Sefaria. | Mechon Mamre חסום עקב תנאים מגבילים וסתירה מול תווית Sefaria. Torat Emet 363 חסום עקב סתירה בין תווית About ‏Public Domain לבין שני ממשקי API המחזירים CC BY-NC; לא התקבלה הרשאת בעל זכויות. |
| שולחן ערוך | Maginei Eretz, Lemberg 1893, סריקות Commons של שלושת החלקים | שערי הסריקות מציגים מהדורת Maginei Eretz והצהרת PDM 1.0; קיימים מראי מקום דיגיטליים שנבדקו בנפרד. | לא התקבל PDF מלא/קישור מקור חד-חד-ערכי; NLI IIIF החזיר 403 ו-Wikimedia הורדה נכשלה בעבר ב-429. יש לאמת את הקשר בין אובייקט הסריקה לרשומת הזכויות, את שנת הדפוס, את סעיף קי״ז:ד׳, ואת הפרדת גוף השו״ע/רמ״א מ-25 המפרשים. |

מקורות בדיקה חיצוניים:
- eBible — WLC, תיאור ורישיון הטקסט: https://ebible.org/bible/details.php?id=hebwlc ; https://ebible.org/hboWLC/copyright.htm
- NLI — רשומת בבלי עם תנאי Public Domain: https://www.nli.org.il/he/books/NNL_ALEPH990012823910205171/NLI
- NLI — רשומת הדגם המיוחס לדפוס יוסטיניאנה, Public Domain: https://www.nli.org.il/he/books/NNL_ALEPH990020920390205171/NLI
- Commons — דוגמת סריקת כתב־יד ליידן Or.4720, PDM 1.0: https://commons.wikimedia.org/wiki/File:Jerusalem_Talmud,_Leiden_Or._4720_-_YL_b304_NIDA_01_-_left_page.jpg
- NLI — הסבר כללי על בירור זכויות: https://www.nli.org.il/en/at-your-service/copyright-service

## 4. בדיקות ותוצאות

עברו/אומתו ברישומים הקיימים:
- כיסוי החלטות: 15 מקורות ייחודיים מול 15 החלטות; 15 pending, אפס החלטות אימון חיוביות, אפס החלטות לא תקינות. ולידציית תור הזכויות ו-CI: [52624516651](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52624516651) — success.
- בדיקות מאמן והרשאות: [53003756091](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53003756091) — success.
- ולידציית מעבדת למידה מלאה: [53003756052](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53003756052) — success.
- קדם-בדיקה קנונית מול Artifact `18328721142`: [53005183926](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53005183926) — success. נבדקו 39,774 רשומות provenance של Train/Validation; Test הציבורי לא נותח ולא נטען לאימון.
- הפרדת המחיצות: נשמרה; ה-Blind ומפתח התשובות לא נקראו ולא נחשפו.
- שער האיכות הכללי: עדיין נכשל/סגור. בתוצאה הקיימת 6 ניצחונות לזיכרון, 2 לבסיס ו-12 תיקו; ממוצע מזווג +0.20, רווח סמך 95% [−0.05, +0.45], הגבול התחתון אינו חיובי.
- `training_started=false`; `model_weights_changed=false`; לא נעשה `--execute`.

## 5. פעולות שנעשו בעדכון זה

- הושלמה הצלבת 15 מזהי מקור והחלטות הזכויות, כולל ההחלטה החסרה ההיסטורית של בבא מציעא.
- נבדקו מחדש שרשורי Gmail של Wikimedia, Sefaria, De Gruyter, Koren ו-Tanach.us. תשובות אוטומטיות/מתנדב לא הומרו לאישור.
- נרשמו ממצאי בדיקת העמודים של ארבעת קטעי הירושלמי, כולל תיקון שתי טעויות שנמצאו בהשוואה הראשונית.
- תועדו חלופות PD ממוקדות במקום לבקש הרשאות מיותרות: WLC, רשומות NLI, כתב־יד ליידן, בומברג 1523 וסריקות רמב״ם/שו״ע.
- לא נערך dataset, לא שונו קובצי split, לא עודכנו החלטות זכויות, לא נשלחה הודעה ולא בוצע אימון.

**החסם הבא להרצת משקולות:** שער האיכות העיוור הכללי נשאר סגור עד שתתקבל תוצאה עצמאית עם גבול תחתון חיובי ברווח סמך 95%. סגירת זכויות המקורות היא תנאי נפרד; גם אחרי השלמתה אין לעקוף את שער האיכות.


## תוספת — חלופת בבלי ממוקדת מ-NLI, כתב־יד רייטי, 31.12.2026

נבדקה רשומת NLI `NNL_ALEPH990001072730205171`, שכותרתה תלמוד בבלי סדר נזיקין, בבא מציעא ע״ב ע״א–ע״ד ע״א. הרשומה מזהה כתב־יד מאוסף State Archives of Rieti ומציגה Public Domain Free Use, כולל שימוש מסחרי. היא מחייבת את הייחוס המדויק: `State Archives of Rieti, The National Library of Israel. "Ktiv" Project, The National Library of Israel.`

עמוד NLI מציג בקרי הורדה למסמך שלם ותצוגת Rosetta; תמונת התצוגה נפתחה ונבדקה. ניסיון הגישה לקובץ המלא לא הצליח במסלול הנוכחי, ולכן לא נטען שהסריקה המלאה הורדה, אין SHA-256 או ספירת עמודים, ואין מיפוי עלים למקטעים. המקור נרשם ב-`BAVA_METZIA_NLI_RIETI_MANUSCRIPT_REVIEW_2026-12-31.md` בסטטוס `metadata_verified_pending_full_scan_download_and_folio_text_mapping`.

המקור אינו מהדורת דפוס ואינו מכסה את בבא מציעא כ״ז ע״א:א׳. לא נוצר תמלול, לא הוסף טקסט למאגר, ולא ניתנה הרשאת אימון. זוהי חלופה ממוקדת להרחבת חומר בבא מציעא בטווח ע״ב–ע״ד לאחר הורדת הסריקה ואימות הנוסח.


## עדכון גישה לסריקות NLI דרך IIIF — 31.12.2026

בדיקת קריאה בלבד של ארבעה Presentation manifests של מועמדי בבלי החזירה HTTP 403 בכל ארבע הרשומות: כתב־יד רייטי `NNL_ALEPH990001072730205171`, דפוס בבלי מוקדם `NNL_ALEPH990012823910205171`, רשומת בבלי `NNL_ALEPH990020920390205171`, ורשומת בבלי המיוחסת לדגם בזל `NNL_ALEPH990020921760205171`. למרות שסימוני הזכויות בקטלוג הם Public Domain Free Use, אין להסיק מתשובת המניפסט לבדה שמעמד היצירה מוגן; זהו חסם במסלול ה-Presentation API שנבדק.

בדיקה נפרדת של Image API מצאה:
- `FL138572573` (כתב־יד רייטי): `info.json` ו-JPEG ברוחב 576 פיקסלים הצליחו. לאחר מכן הורדה גם גרסת 2400×3365 (1,689,907 bytes), SHA-256 `ad3ab5d8e452ffee40a02ecb575756c518d9fb221f343b464d4487d6b37dddcb`. התמונה נבדקה חזותית, אך סימוני העמוד אינם מיפוי מאומת; הכתב חלקית פגוע/מרוח.
- `FL222593037`, `FL225568324`, `FL228883508`: בקשת `info.json` החזירה HTTP 500; אין לקבוע מכך שאין סריקה, אלא שהמזהים לא נמסרו במסלול Image API הנוכחי.
- הרצות: [53023924991](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53023924991) — manifest רייטי 403; [53024045938](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53024045938) — שלושה manifests נוספים 403; [53024181313](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53024181313) — בדיקת תמונות; [53024362991](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53024362991) — תמונת 2400px, success.
- דוחות: artifacts `18353771688`, `18353728719`, `18353388762`.

אין שינוי בהחלטות זכויות, אין ייבוא טקסט, אין מחיצות/Blind/weights. כתב־יד רייטי נשאר חלופת זכויות חיובית עם תמונת עמוד אחת שהושגה, אך עדיין pending להורדת הפריט המלא, מיפוי עלים מלא ותעתיק תווים.


## תוספת — רייטי: רזולוציה מרבית ובדיקת מסלולי NLI — 31.12.2026

- תמונת `FL138572573` הושגה דרך Image API ברוחב המרבי המדווח, 5247×7356. גודל JPEG: 5,509,316 bytes; SHA-256: `5f62bd1b10fd27598323c7e576c48b57b828fd3f590644f1bcd2c141451266ba`. זו תמונת IIIF בגודל המרבי, לא קובץ המקור המלא/רצף כתב־היד.
- בבדיקה חזותית מופיעים שני אזורי טקסט עיקריים וסימונים לטיניים עליונים, הנראים בקירוב כ-`PAG. 72B–73A` וכ-`PAG 72A–72B`. נשמרו כרמזי איתור בלתי מאומתים בלבד; אין מיפוי עלים/דפים סופי, וכמה אזורים פגועים או מרוחים.
- מסלול Rosetta stream ישיר נחסם ב-HTTP 403 עם דף `Security Check`; לא הורד PDF/קובץ מקור. הרצה [53024965247](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53024965247), artifact `18354222582`.
- בדיקת שני נתיבי NLI Presentation API המתועדים: נתיב `RecordId` החזיר 404 גם ב-HTTP וגם ב-HTTPS; נתיב `DOCID` החזיר 403 בשניהם. לא התקבל Manifest. הרצה [53025320221](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53025320221), artifact `18353678025`.
- ארבע שאילתות דרך Search API של NLI נחסמו ב-HTTP 429; לא הוחזר RecordId/PNX מזהה. הרצה [53025487542](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53025487542), artifact `18354767916`.
- הרצת רזולוציית Image API המקסימלית הצליחה: [53025050287](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53025050287), artifact `18353872674`.
- החלטת המקור אינה משתנה: `pending`, `training_authorized=false`, `dataset_imported=false`. אין להוסיף את כתב־היד ל-SFT לפני קבלת רצף/מיפוי עמודים, קולציה מדויקת, והשלמת החלטת המקור הפרטנית.


## Duke / Internet Archive — Vilna–Romm 1882 Bava Metzia 27a page located — 31.12.2026

- Exact IA item: [talmudbavliimkol161unse](https://archive.org/details/talmudbavliimkol161unse), catalogued as Talmud Bavli, Vilna/Romm, 1882, volume 16, Bava Metzia; Duke University Libraries contributor/scanning context; 636 BookReader leaves.
- The page-number JSON sidecar contained no usable folio labels. Full-text endpoint failed to return complete responses. Page-indexed DjVu XML OCR was used only to narrow a search window; it was not accepted as text evidence.
- The actual BookReader scan images were then visually inspected. Header sequence: leaf 59 = כו, leaf 61 = כז, leaf 63 = כח. The intervening even-numbered leaves carry the running printed page numbers (leaf 60 = 52; leaf 62 = 54). This establishes the candidate for **Bava Metzia 27a at BookReader leaf 61** (zero-based page index 60; file `talmudbavliimkol161unse_jp2/talmudbavliimkol161unse_0061.jp2`), followed by leaf 62 as the next side.
- Preview leaf 61 (1634×2584, `scale=2`, 817,783 bytes) SHA-256: `12c7e054ac1ca63f06a71f3c8dea713a40456649041f06f6221803e23c6caa12`. Preview leaf 62 (1634×2584, 759,210 bytes) SHA-256: `39c6b54bf02286dd8c63521a98858c5364238a0c04e7bb0a4371a76601196a5d`. These are BookReader JPEG derivatives, not original JP2 masters or the full-volume PDF.
- Visual location is now established from the printed folio markers and scan order. Exact 27a:1 passage anchor and character-level collation against the pending Wikisource segment remain **not yet verified**.
- Rights remain open: the individual IA item exposes no affirmative usage license/right field. Duke is listed as contributor/scanning context; general Duke website permission guidance is not a specific clearance for this IA item. The separate NLI Romm record and the parent IA PDM collection have not been proven to match this exact item. The 1882 date alone is not treated as a digital-scan license. No outreach was made.
- Therefore the candidate remains `pending`, `training_authorized=false`; no corpus import or source replacement. The existing Wikisource CC BY-SA/Koren-layer decision remains pending and unchanged.
- Workflows: [manifest 53026644954](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026644954), [per-page OCR locator 53026912723](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026912723), [visual strip 64–74 53027425456](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53027425456), [corrected visual strip 59–63 53027849068](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53027849068).
- Detailed review: [BAVA_METZIA_VILNA_ROMM_DUKE_1882_REVIEW_2026-12-31.md](BAVA_METZIA_VILNA_ROMM_DUKE_1882_REVIEW_2026-12-31.md).

### Decision

This closes the page-location subtask only. It does not close exact text identity, commentary/layer separation, attribution, digital-scan rights, or commercial AI-training permission. No data, training, LoRA, weights, Blind/Test, main, or production changes.


## Bava Metzia 27a:1 — exact passage anchor visually matched — 31.12.2026

- The exact scan is Internet Archive item `talmudbavliimkol161unse`, Vilna–Romm 1882, volume 16, Bava Metzia.
- The page/folio location is BookReader leaf 61 (zero-based index 60); preview SHA-256 `12c7e054ac1ca63f06a71f3c8dea713a40456649041f06f6221803e23c6caa12`.
- The first segment on Sefaria's **Wikisource Talmud Bavli** version of Bava Metzia 27a:1 (source he.wikisource; license CC-BY-SA) is visually present in the large central Gemara column on leaf 61. The visible line sequence ends with `...אבל בלוקח מבעל הבית חייב להחזיר`, immediately before the next segment begins `א"ל רב נחמן`.
- The 125-character reference string recomputes to the already recorded source SHA-256 `86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766`. This closes folio mapping and visual passage-anchor matching; no independent scan transcription or OCR transcript was created.
- The source-version license shown by Sefaria remains CC-BY-SA. This is the Wikisource source string used as a comparison anchor, not the rights status of the independent Duke scan.
- Internet Archive's official rights guidance says IA does not guarantee item copyright status or rights information and users must ensure lawful use; its metadata guidance explains that `licenseurl` is the per-item license field. The inspected IA record has no affirmative per-item rights or license statement.
- Duke's general permission page is scoped to materials on Duke Libraries websites and distinguishes non-commercial from commercial use; its separate Rubenstein rights guidance says public-domain items and Duke-owned items are treated differently. Neither page is a per-item rights declaration for this exact IA record.
- Consequently, the scan's rights and attribution remain pending; no written commercial AI-training permission or item-level public-domain rights assertion has been obtained. The 1882 publication date and the separate NLI/parent-collection metadata are not substituted for that missing evidence.
- The original Wikisource decision remains pending, `training_authorized=false`; the alternate Duke scan remains pending rights. No dataset import, source replacement, SFT/LoRA, weight change, Blind/Test access, production change or merge.
- Detail: [BAVA_METZIA_VILNA_ROMM_DUKE_1882_REVIEW_2026-12-31.md](BAVA_METZIA_VILNA_ROMM_DUKE_1882_REVIEW_2026-12-31.md#7-exact-27a1-text-anchor--visually-matched--31-december-2026).


## Bava Metzia 27a:1 — alternate scan audit complete; exact Duke item rights still pending — 31.12.2026

- The exact text/page match remains confirmed on Duke/IA Vilna–Romm 1882, item talmudbavliimkol161unse, BookReader leaf 61. The 125-character comparison string matches the already stored SHA-256.
- Four alternatives were classified:
  - NLI catalogued Bava Metzia, Salonika ca. 1780, Public Domain Free Use, 22 IIIF images: the visible scan excerpt includes Chapter VI (“השוכר את האומנין”), not daf 27a; not a replacement for this segment.
  - NLI Frankfurt/Kellner multi-volume Talmud, 1720–1722, 193 IIIF pages and NLI PDM rights: the high-resolution opening page is Berakhot, Chapter I; not Bava Metzia.
  - IA talmudbavliimkol131unse is v.13 c.1 / Gittin. The series description places Bava Metzia at v.16; Vol.13 is a false lead.
  - HebrewBooks gives a direct “צורת הדף” link to daf 27, but its terms are personal/non-commercial; it is not suitable for commercial SFT without separate permission. No PDF was downloaded.
- No new source was approved. Only Duke/IA v.16 has the exact target leaf and visual segment match, but that individual IA item still has no affirmative per-item rights/license field.
- A factual item-specific inquiry package has been prepared at [DUKE_BAVA_METZIA_1882_ITEM_RIGHTS_INQUIRY_PREP_2026-12-31.md](DUKE_BAVA_METZIA_1882_ITEM_RIGHTS_INQUIRY_PREP_2026-12-31.md). It has **not been sent** and includes the exact IA identifier, ARK, barcode, call number, daf/leaf, proposed commercial SFT/LoRA/weight-update scope, and requested attribution/permission clarifications.
- Detailed alternate scan review: [BAVA_METZIA_27A1_ALTERNATIVE_PD_SCAN_AUDIT_2026-12-31.md](BAVA_METZIA_27A1_ALTERNATIVE_PD_SCAN_AUDIT_2026-12-31.md).

Decision remains pending; training_authorized=false; no dataset import, source replacement, SFT/LoRA, weight change, Blind/Test access, production changes or merge.

## Duke — הבהרת תחולת מדיניות זכויות ונתיב פנייה רשמי — 31.12.2026

נבדקה מדיניות Permission & Attribution הרשמית של Duke University Libraries:
- המדיניות מציינת במפורש שהיא חלה על חומרים המופיעים **באתרי Duke University Libraries**.
- לגבי חומרים שבתחולתה, שימוש לא-מסחרי למחקר/לימוד/עיון מותר בתנאים המפורטים; שימוש מסחרי מחייב פנייה מראש לקבלת רשות.
- Duke מדגישה שכל רשות שהיא מעניקה נוגעת רק לזכויות של ספריות Duke, ושייתכן שלגורמים אחרים יש זכויות נפרדות.
- **הסתייגות קריטית:** פריט הסריקה שאנו בודקים מתארח ב-Internet Archive. לא הוכח שהמדיניות הכללית של אתר Duke חלה עליו ישירות. לכן אין להסיק ממנה לא איסור פרטני ולא רישיון/הרשאה חיובית לסריקת IA. היא רק שוללת הסתמכות על "הרשאה כללית" ומבהירה שיש להפריד בין זכויות Duke לבין זכויות צדדים שלישיים.

נתיב פנייה רשמי:
- מדריך Digital Humanities של Duke מפנה שאלות על זכויות יוצרים, רישיונות וקרדיט בחומר דיגיטלי אל `askdigital@duke.edu` ואל `cip@duke.edu`.
- אותו מדריך מציין ש-`askdigital@duke.edu` הוא גם נתיב פתיחה לשאלות על סריקה, עיבוד טקסט וקורפוסים.
- דף Ask a Librarian מציג את `asklib@duke.edu` כנתיב כללי חלופי בלבד.
- כתובות אלו תועדו כנתיבי קשר רשמיים; לא נשלחה אליהן הודעה ולא נוצר קשר.

החלטה:
- מקור: עדיין `pending`.
- נדרשת תשובה פרטנית מהגורם המוסמך לגבי מזהה IA `talmudbavliimkol161unse`, ARK `ark:/13960/s29j3xn1fnx`, barcode `D04479905`, call number `BM499 1882`.
- יש לבקש הבחנה בין בעלות Duke בסריקה, תפקיד Duke כספק דיגיטציה בלבד, הסכם תורם/הפקדה אם קיים, וכל זכות של צד שלישי.
- יש לבקש תשובה מפורשת לגבי commercial SFT/LoRA, עדכון משקולות והפצה/הפעלה של מודל נגזר, וכן נוסח ייחוס מחייב.
- `training_authorized=false`; `dataset_imported=false`; `model_weights_changed=false`.
- אין לייבא את המקור ואין להפעיל אימון עד לקבלת בסיס זכויות פרטני ותיעודו.


## Mailbox recheck — 31 December 2026

The connected mailbox was checked against the active source-rights queue and existing outreach threads. No new written training grant was received for the 15 additional-source records.

| Source family | Latest evidence | Decision |
|---|---|---|
| Tanach.us direct UXLC 2.6 build 27.7 | Publisher's written reply on 28 Dec expressly confirms SFT/LoRA, weight updates, commercial model use and model/weight distribution, with the same source attribution. | Already authorized as a separate exact direct snapshot; does not authorize historical Sefaria/MAM versions. |
| MAM Tanakh rows (5) | Exact direct UXLC alternatives are compared in each row; several have small niqqud/taamim differences. | Original MAM source records remain pending. Direct UXLC permission is not copied onto MAM source rows. |
| Wikisource Talmud Bavli (5) | Wikimedia volunteer states the ancient base Talmud is public domain, but explicitly disclaims speaking for Wikimedia Foundation. Separate Koren segmentation/metadata inquiry has only an auto-acknowledgment. | Pending: contributor/source lineage and Koren segmentation rights unresolved; no official rights grant for model training. |
| Guggenheimer Yerushalmi (4) | Sefaria's substantive reply says every text/edition has its own rights and directs users to the rightsholder. The Dec 30 page-vs-export corrections received only an auto-acknowledgment. De Gruyter has sent only its holiday auto-reply (limited availability through Jan 2, 2027). | Pending: no item/version-specific confirmation of the digital text layer or SFT/LoRA/weight scope. |
| Maginei Eretz, Lemberg 1893 (1) | Sefaria source-file/scan request sent Dec 31; automatic receipt only. | Pending: primary scan, edition match and text-layer/source rights not established by the acknowledgment. |

Exact thread references and the complete status are recorded in [RIGHTS_OUTREACH_EMAIL_STATUS_2026-12-27.md](RIGHTS_OUTREACH_EMAIL_STATUS_2026-12-27.md#בדיקת-דואר-מעודכנת--31-בדצמבר-2026).

Current register remains **15 pending / 0 training-authorized**. The separate Tanach.us direct-source grant remains in scope only for UXLC 2.6 build 27.7 archive SHA-256 `423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3`. No pending record was promoted. No email was sent, no mailbox state changed, no data import, SFT/LoRA, weight update, blind-set access, production/main change or merge occurred.

## Duke — פנייה רשמית נשלחה לבירור זכויות הסריקה — 31.12.2026

- נשלחה פנייה לשתי כתובות הקשר הרשמיות שאומתו: `askdigital@duke.edu`, `cip@duke.edu`.
- Gmail message/thread ID: `1a2cddc15e5d2695`.
- הפנייה נוגעת לפריט המדויק `talmudbavliimkol161unse`, ARK `ark:/13960/s29j3xn1fnx`, barcode `D04479905`, call no. `BM499 1882`, כרך 16, דף כ״ז ע״א (BookReader leaf 61).
- התבקש אישור בכתב לגבי זכויות Duke/תפקיד הסריקה/הסכמי תורם, מעמד הפריט, שימוש מסחרי ב-SFT/LoRA, עדכון/הפצת משקולות, ונוסח ייחוס מחייב.
- הובהר שלא הוכנס טקסט סריקה לנתוני אימון ושלא בוצע אימון על המקור.
- זו בקשת בירור בלבד, לא ניתנה התחייבות מצד המשתמש ולא התקבל עדיין אישור זכויות.

**סטטוס המקור נשאר `pending`; `training_authorized=false`.**


## Heidelberg direct-digitization lead for Maginei Eretz — 31.12.2026

A SLUB Dresden catalogue listing was found for the exact first-part bibliographic record: *Sefer Magine erets: Shulḥan Arukh Oraḥ Ḥayim, ḥeleḳ rishon*, Lemberg, printed by P. Balaban, 1893; online digitization by Heidelberg University Library (2024). The catalogue describes access through a DOI with full text and free access. A separate part-II listing is dated Lemberg 1904 and must not be conflated with part I (1893).

This is a stronger edition-level discovery than the Jerusalem 1958–1961 Commons reprint. However, the exact DOI/object URL and direct viewer were not retrievable from the catalogue page during this review. No scan-page mapping to Orach Chaim 117:4, page-label/METS/ALTO inspection, or digital-file download/hash was completed.

**Rights distinction:** catalogue “free access” and “full text” do not establish a reuse licence, commercial reuse, or model-training permission. No explicit rights statement was recovered for the Heidelberg digital object. Therefore record this only as a catalogue-verified candidate; keep `training_authorized=false` and `dataset_imported=false`. The 25-commentary layer still requires a separate layout/text separation review.

The next source-resolution action is to obtain the exact DOI/object identifier and inspect the viewer's metadata, page numbering, and rights statement. Until then, do not use its OCR or any substitute edition as a training source.

## תיקון כתובות הפנייה ל-Duke — 31.12.2026

- הפנייה הראשונה נשלחה אל `askdigital@duke.edu` ו-`cip@duke.edu`; הודעת כשל מסירה SMTP `550 5.1.1` התקבלה עבור `cip@duke.edu` (כתובת לא קיימת).
- בדף הרשמי של Duke Libraries Copyright and Information Policy מופיעות הכתובות `copyright-questions@duke.edu` ו-`library-cip@duke.edu`.
- נשלחה הודעת תיקון לבירור הזכויות אל `copyright-questions@duke.edu`, עם העתק ל-`library-cip@duke.edu`. Gmail message ID: `1a2cde72443d8829`.
- ההודעה החדשה מופיעה בתיקיית Sent; טרם התקבלה תשובה מהותית.
- `askdigital@duke.edu` נותר נמען בפנייה הראשונה, ולא התקבלה לגביו הודעת כשל בתיבת הדואר שנבדקה.
- מסקנת הזכויות אינה משתנה: אין רישיון פריט מפורש או הרשאת SFT/LoRA/מסחרי שהתקבלו; מקור Duke/IA נשאר `pending`, `training_authorized=false`.

## עדכון — חלופת כתב־יד PD ממופת לבבא מציעא 27a:1 — 31.12.2026

נוסף עד כתב־יד מינכן 95, 1342 (BSB Cod.hebr.95, `bsb00003409`) כחלופה בעלת זכויות סריקה חיוביות:
- BSB IIIF manifest הפרטני מציג PDM 1.0, מזהה את הספרייה הבווארית כמחזיקה וכמבצעת הדיגיטציה, ומכיל 1,165 canvases.
- Sefaria page ID `Cod. hebr. 95 pg. 0598` תואם ל-BSB canvas 598 / label `297v (0598)`. Sefaria Manuscripts API מציין שהעמוד מכסה את 27a:1.
- השוואת תמונה בין Sefaria ל-BSB: 1,433 התאמות SIFT; 1,400 RANSAC inliers — התאמה חזקה של אותה תמונת עמוד.
- תנאי BSB מתירים שימוש חופשי בתמונות המסומנות PDM. זהו בסיס זכויות חיובי בשכבת הסריקה בלבד.

עדיין אין לאשר SFT:
- אין תמלול עצמאי או קולציה תו־לתו של מקטע 27a:1 מתוך כתב־היד.
- נדרשת הפרדה מתועדת בין טקסט גוף הגמרא לבין הערות/שוליים.
- אין להחליף את מקור Wikisource או להעתיק את ההרשאה ל-Bomberg/Romm.
- בומברג: זכויות תמונה פרטניות pending.
- וילנא–ראם: NLI manifest PD Free Use אותר אך עמודי canvas שנבדקו אינם תואמים לתמונת Sefaria Romm; קשר חד-חד-ערכי טרם הוכח.

סטטוס המקור הקיים נשאר `pending`; `training_authorized=false`, `dataset_created=false`, `model_weights_changed=false`.

## Florence II.1.8–9 — כתב־יד מן המאה ה־13, גישה וזכויות מוגבלות

- תיקון תאריך: NLI Ktiv מאגד שלושה כרכים ומציג 1177, אך המחקר האקדמי מתארך את F7 / II.1.7 לשנת 1177 ואת F8/F9 / II.1.8–9 (שבהם בבא מציעא) למאה ה־13.
- אינדקס כתבי היד התלמודיים של NLI מקשר את F8/F9 לבבא מציעא כ״ו ע״א–כ״ז ע״א ולכ״ז ע״א–כ״ז ע״ב; הדף המדויק לא אותר.
- תנאי Ktiv מציינים ייחוס מחייב, מגבילים צפייה לפריט בתוך בניין הספרייה, ודורשים פנייה לספריית המקור לכל שימוש נוסף.
- אין אישור זכויות לסריקה/הפצה/אימון מסחרי, אין סריקה מרחוק שאומתה ואין תמלול מדויק של 27a:1.
- סטטוס: `pending_remote_scan_and_holding_library_permission`. `training_authorized=false`.
- לא נשלחה פנייה לפירנצה. אין ייבוא, dataset, אימון או שינוי משקולות.

## מועמד נוסף — Hamburg Cod. hebr. 19 (165) — 31.12.2026

כתב־היד של ספריית המבורג, קטלוג 7106, כולל את בבא קמא, בבא מציעא ובבא בתרא, ב-223 עלי קלף עם חסרים. המקורות המוסדיים של אוניברסיטת המבורג ומחקר מ-2023 מציינים 1184 (אלול 4944, ג׳ירונה, יצחק הסופר בר חנינאי), אך Hachi Garsinan 2019 מציין 1148; נשמרת הסתירה עד בדיקה ישירה של הקולופון. הקטלוג המבורג מציין fol. 146v כסוף בבא מציעא ו-147r כתחילת בבא בתרא, לא כמיקום של 27a. קיימת פקסימיליה פוטו־מכנית Goldschmidt משנת 1913 ומהדורה חוזרת 1969; לא נמצאה סריקה מלאה מקוונת או הרשאת שימוש מסחרי בקובץ דיגיטלי. לכן המועמד נשאר `pending_exact_folio_and_digital_rights`; אין ייבוא או אימון.

## NLI Slavuta — כרך בבא מציעא, Public Domain Free Use — 01.01.2027

- נמצא פריט סרוק של בבא מציעא עצמה: NLI `NNL_ALEPH990012632140205171`, MARC/IIIF DocID `NNL_ALEPH21184813640005171`, סלאוויטא 1808–1813.
- שער הכרך ב-Canvas `FL128443471` מזהה בבירור `מסכת בבא מציעא — תלמוד בבלי`.
- מניפסט הכרך מציג רישיון NLI Public Domain Free Use ואת הייחוס `מאוסף הספרייה הלאומית`.
- Canvas `FL128443865` (עמוד רצף 51; label `jpg_00026_B`) מסומן בראשו `כז`; המקטע המבוקש נמצא חזותית בעמודת גוף הגמרא המרכזית. SHA-256: `8b0d97d557950ebd124ef0e184cbf1948b72d6f3c73f4b9f2286e836a2f5dc2d`.
- זוהי ראיית זכויות חיובית ברמת כרך הסריקה. מאחר שהמניפסט אינו מזכיר במפורש SFT/LoRA או שינוי/הפצת משקולות, סטטוס הרשאת האימון נשאר pending עד החלטת היקף מתועדת.
- אין ייבוא, אין dataset, אין אימון או שינוי משקולות.
- מניפסט NLI קודם של Romm 252 canvases נבדק כולו; חמשת המועמדים הראשונים היו פסחים ולא בבא מציעא. המניפסט ההוא סומן false lead ואין להשליך ממנו רישוי על תמונת Romm של Sefaria.

## הכרעת ביניים — NLI Slavuta Bava Metzia 1808–1813 — 01.01.2027

**המועמד המועדף החדש לבדיקת המקור:** כרך בבא מציעא סלאוויטא 1808–1813, NLI record `NNL_ALEPH990012632140205171`, DocID `NNL_ALEPH21184813640005171`.
- שער הכרך באותו מניפסט מזהה במפורש את בבא מציעא.
- מניפסט NLI מציג Public Domain Free Use וייחוס לספרייה הלאומית.
- Canvas `FL128443865` / `jpg_00026_B`, מסומן `כז`, מציג חזותית את הקטע המבוקש בגוף הגמרא המרכזי. SHA-256: `8b0d97d557950ebd124ef0e184cbf1948b72d6f3c73f4b9f2286e836a2f5dc2d`.
- המקטע הושווה חזותית לעוגן Sefaria/Wikisource `Bava Metzia 27a:1`. הדף הפיזי נושא את מספר הדף כ״ז אך אינו מציג אות א/ב נפרדת; מיפוי הצד נשען על עוגן הטקסט ולא על סימון צד מפורש בדפוס.
- NLI מתיר שימושים חוקיים לרבות מסחריים; מאחר ש-SFT/LoRA/עדכון והפצת משקולות אינם נזכרים במפורש, שער האימון נשאר pending עד החלטת היקף מתועדת.
- אין ייבוא, אין dataset, אין אימון ואין שינוי משקולות.

**תיקון false lead:** מניפסט NLI Romm הקודם (252 canvases) הושווה לכל העמודים; חמשת המועמדים המובילים נמצאו חזותית עמודי פסחים/שער. אין לייחס את רישיון המניפסט ההוא לתמונת בבא מציעא של Sefaria.
