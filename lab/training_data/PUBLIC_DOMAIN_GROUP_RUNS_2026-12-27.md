# הרצות עצמאיות למקורות בנחלת הכלל — 27 בדצמבר 2026

## מה בוצע
נבנה מנגנון חלוקה לחמש הרצות GitHub Actions נפרדות:
1. תנ״ך
2. תלמוד בבלי
3. תלמוד ירושלמי
4. שולחן ערוך
5. רמב״ם — מסלול הרחבה נפרד, משום שאינו חלק מתור 14 הרשומות הפעיל האחרון.

כל הרצה מפיקה דוח ו-artifact נפרד. הרצה אחת אינה ממתינה לתוצאה של תחום אחר.

## ראיות קטלוג שנרשמו
הסתמכנו על דפי הקטלוג של הספרייה הלאומית שנבדקו ביום 27.12.2026, ובהם מופיע במפורש סיווג "נחלת הכלל שימוש חופשי" עם ציון שמותר שימוש מסחרי:
- תנ״ך: חמש רשומות (ארבעה כתבי יד ורשומת דפוס), כולל רשומות עם שורות ייחוס מפורשות.
- בבלי: שש רשומות (ספרי דפוס וכתבי יד/קטעים), לרבות כתבי יד שמחייבים קרדיט לאוספים/ספריות.
- ירושלמי: חמש רשומות, כולל דפוס בומברג, דפוסי ירושלמי וכתב יד עם פירוש סירילאו; יש להפריד טקסט גמרא מפירושים.
- שולחן ערוך: רשומת דפוס כללית המסומנת נחלת הכלל, וכן דוגמת סעיף אורח חיים 117:4 שבה Sefaria API החזיר Public Domain, מהדורה מדויקת, התאמת טקסט ו-versionSource תואם.
- רמב״ם: רשומת דפוס של משנה תורה המסומנת נחלת הכלל.

נוסף תיעוד של מקורות שנפסלו: כתבי/ספרי תנ״ך ושולחן ערוך שעליהם מצוין "שימוש לא מסחרי בלבד". אלה מוחרגים מהמסלול.

## תוצאת ניסיון הסריקה האוטומטי הראשון
הרצה [52097951969](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52097951969) סיימה את workflow בהצלחה, אולם GitHub runner קיבל HTTP 403 מכל 22 ניסיונות גישה ישירה לדפי הקטלוג של NLI. לפיכך 0 רשומות סומנו כמאומתות על ידי הסקריפט האוטומטי. זהו חסם גישה של הסורק, לא הוכחה שהרשומות אינן בנחלת הכלל.
באותה הרצה, בדיקת Sefaria API לשני מועמדים קיימים הצליחה ברמת המראה, המהדורה, הרישיון, הייחוס והתאמת הטקסט:
- Genesis 1:1 — CC-BY-SA; נשאר pending.
- Shulchan Arukh Orach Chayim 117:4 — Maginei Eretz, Lemberg 1893, Public Domain; התאמת הטקסט וה-versionSource עברה; נשאר pending.

## גבולות ההרצות החדשות
ההרצות החדשות מאמתות את חלוקת התחומים, את שדות הראיה הקטלוגית ואת שורות הקרדיט, ומפרידות רישיונות שאינם מסחריים. הן אינן טוענות שהטקסט עצמו כבר מוכן לאימון:
- לא הורדו סריקות.
- לא הושלם תמלול או OCR.
- לא נבדקה שלמות כל מהדורה ולא אומתו מראי המקום לכל שורה.
- יש להפריד גמרא, רש״י, תוספות, הגהות ופירושים.
- כל המקורות נשארים מועמדים בלבד עד לבדיקת נוסח/מהדורה/ייחוס והיקף שימוש.
- מספר הרשאות אימון: 0.
- לא נוצר dataset, לא הופעל SFT/LoRA ולא השתנו משקולות.

## קבצים
- `public_domain_source_evidence.jsonl` — רישום ראיות ומועמדים, כולל החרגות non-commercial.
- `run_public_domain_group.py` — runner המאפשר להריץ כל תחום באופן עצמאי.
- `test_run_public_domain_group.py` — בדיקות בידוד תחומים, החרגות וייחוס.
- `.github/workflows/public-domain-*.yml` — חמישה workflows נפרדים.

## הרחבה שנייה ואימות טקסט מדויק — 27 בדצמבר 2026
### מניפסט חדש: 49 רשומות
הקובץ עודכן ל-49 רשומות, לאחר הוספת כתבי יד נוספים, כרכים מודפסים מעורבים והחרגות רישוי נוספות:
- סה״כ 43 רשומות שמסומנות בקטלוג PD לשימוש חופשי, ו-6 שסומנו לשימוש לא מסחרי בלבד.
- תנ״ך 15/2 (PD/החרגה); בבלי 14/2; ירושלמי 10/0; שולחן ערוך 3/2; רמב״ם 1/0.
- רשומת שולחן ערוך שהכותרת שלה כוללת לשון יידיש סומנה מחדש כ-`yiddish_translation_or_adaptation`; היא לא נחשבת טקסט עברי בסיסי בלי בדיקת סריקה והפרדה.
- רשומת משנה תורה NLI `NNL_ALEPH990017718130205171` נפתחה ישירות: התיאור מזהה את משנה תורה לרמב״ם, ודף הקטלוג מציין Public Domain, העתקה ושימוש לכל מטרה. היא נפרדת מגרסת Sefaria `Torat Emet 363`, שבה ה-API החזיר CC-BY-NC.

### הרצות NLI — לאחר ההרחבה ל-49
כל חמש ההרצות העצמאיות הסתיימו ב-success:
- [Tanakh — 52100534537](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52100534537): 17 רשומות; 15 מועמדות PD ו-2 noncommercial מוחרגות; 3 שכבות דורשות הפרדה.
- [Bavli — 52100534567](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52100534567): 16 רשומות; 14 PD ו-2 noncommercial מוחרגות; 4 שכבות דורשות הפרדה.
- [Yerushalmi — 52100534529](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52100534529): 10 רשומות; 10 PD; 8 שכבות דורשות הפרדה.
- [Shulchan Aruch — 52100534540](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52100534540): 5 רשומות; 3 PD ו-2 noncommercial מוחרגות; רשומה אחת ביידיש דורשת הפרדה.
- [Rambam — 52100534538](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52100534538): רשומה אחת PD.

### Sefaria — חמש הרצות עצמאיות של מראה מקום/מהדורה/רישיון/טקסט
כל חמש ההרצות עברו:
- [Tanakh — 52100029241](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52100029241): Genesis 18:1, `Tanach with Text Only`, Public Domain, קטע אחד 52 תווים; SHA-256 `9030f4ffbf13ed54148de1dd802be91627c2842074eae4c93073168ea68b44a9`.
- [Shulchan Aruch — 52100029237](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52100029237): Orach Chayim 117:4, Maginei Eretz Lemberg 1893, Public Domain, קטע אחד 92 תווים; SHA-256 `b3b318d99cab385171f0b36487b6c1164ebc5a162a53c76d400648a84e228112`.
- [Bavli — 52100029213](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52100029213): Bava Batra 2a, exact version and text returned; license CC-BY-SA, 6 segments/701 chars. Open-license alternative only, not PD.
- [Yerushalmi — 52100029198](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52100029198): Berakhot 1:1, Guggenheimer/De Gruyter; CC-BY, 38 segments/23,223 chars. Open-license alternative only, not PD.
- [Rambam — 52100029352](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52100029352): Foundations of the Torah 5:1 in `Torat Emet 363`; API returned CC-BY-NC, despite general Sefaria version-page snippets indicating PD. Rejected from PD route; the separate NLI scanned Mishneh Torah record remains a PD scan candidate.

### קובצי pending text ו-CI
- `public_domain_text_candidates.jsonl` — שני הקטעים המדויקים ב-PD, ללא הרשאת אימון, pending לבדיקת מקור/מהדורה.
- `open_license_text_alternatives.jsonl` — שני מקורות CC-BY/CC-BY-SA מופרדים ממאגר PD.
- `validate_public_domain_text_candidates.py` ו-`test_validate_public_domain_text_candidates.py` — אימות SHA-256, שפה, רישיון ומצב pending; חסימה מפורשת של training authorization ויצירת dataset.
- [CI candidate integrity run 52100653435](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52100653435) הסתיימה ב-success: 6 בדיקות יחידה עברו, גיבובי שני הטקסטים אומתו, והם נשארו pending.

### מגבלות ומעמד
- סריקת 49 רשומות הקטלוג עדיין אינה שקולה להורדת כל הסריקות או לתמלולן. ה-scraper הישיר של NLI קיבל HTTP 403, ולכן לא נטען שכל 49 התמונות/הדפים נקראו.
- 16 פריטים מעורבים דורשים הפרדת גוף המקור מפירושים, תרגומים, יידיש, רי״ף או שכבות אחרות.
- טקסטים שהוחזרו מ-Sefaria API עדיין דורשים בדיקת מהדורה/נוסח מול צילום או מקור מהימן; שני המועמדים ב-PD לא קודמו לאישור.
- CC-BY/CC-BY-SA נשארים מסלול רישוי פתוח נפרד, לא נחלת הכלל. CC-BY-NC מוחרג מהמסלול הנוכחי.
- אין הרשאת אימון מאומתת, אין dataset, לא הופעל SFT/LoRA ולא שונו משקולות.

## הרחבת סריקות חיצוניות — 27 בדצמבר 2026
- מניפסט נפרד `external_public_domain_scan_sources.jsonl` נבנה כדי שלא לערבב זכויות סריקות עם אישור תמלול או אימון.
- נוספו 4 מועמדי סריקה:
  1. כתב יד ליידן של הירושלמי Or. 4720 — 1,341 קבצי עמוד ב-Commons, סופר/מעתיק 1289; שלוש דוגמאות דף נבדקו עם PD-scan ו-PDM 1.0.
  2. דפוס סלאוויטא של הבבלי משנת 1800 — PDF בן 3 עמודים, מקור אוסף הספרייה הלאומית, Public Domain ו-PDM 1.0.
  3. כתב יד תימני של הבבלי מאוסף Columbia University Libraries / IA `ldpd_11549094_000` — 266 עמודים; מסכתות מגילה, מועד קטן וזבחים. קטלוג מתעד חוסרים, סדר עלים שגוי בכמה מקומות, ונוסח תימני שונה מן הדפוס.
  4. כתב יד תימני של הבבלי מאוסף Columbia University Libraries / IA `ldpd_11549093_000` — 240 עמודים; מסכתות ביצה ופסחים. קטלוג מתעד חוסרים ושילוב של הרי״ף, שאילתות, רמב״ם ורש״י.
- דפי Commons של כל שלוש סריקות הבבלי מציגים Public Domain ו-PDM 1.0. עדיין יש לבדוק את ההודעה הספציפית לכל קובץ מול ה-API בזמן ההורדה.
- כתבי היד מקולומביה הם נוסח תימני/עדות נוסח נפרדת, ולא מהדורת דפוס. אין לשלב וריאנטים, חוסרים או פירושים בנוסח הבסיס.
- ה-runner של Leiden עודכן להאט קצב בקשות Commons ולכבד Retry-After אחרי HTTP 429. בדיקה חדשה מוסיפה קריאת href מ-LicenseUrl, משום ששדה זה עשוי להיות קישור HTML.
- Workflow Leiden העדכני: [52135335296](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52135335296). בעת כתיבת עדכון זה עדיין in_progress; אין לטעון שהסריקה הושלמה.
- נבנה downloader נפרד לשלוש סריקות הבבלי עם שער רישוי, בדיקת PDF, מספר עמודים, מספר בתים ו-SHA-256. הרצה ראשונית [52135058778](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52135058778) נכשלה בשער הרישוי לפני הורדה; היא לא הורידה ולא שמרה PDF. בוצע תיקון לחילוץ URL מתוך קישור HTML ב-ExtMetadata; יש להפעיל מחדש לאחר בדיקת הסריקה.
- כל מקורות הסריקה נשארים pending להיקף, תמלול והשוואת נוסח. אין OCR, אין הרשאת אימון ואין dataset חדש.

## מלאי כתב יד ליידן והורדת סריקות בבלי — תוצאות מאומתות
### מלאי מלא של כתב יד ליידן
הרצה [52136293002](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52136293002) הסתיימה ב-success:
- 1,341 קובצי עמוד בקטגוריית Commons.
- 1,341/1,341 קבצים מסווגים `verified_public_domain_scan`.
- 0 רישומים שדורשים בירור נוסף, 0 noncommercial, 0 לא פתורים.
- 6/6 קובצי דוגמה מפורשים (שלושה דפי ליידן ושלוש סריקות בבלי) עברו בדיקת רישוי קובץ.
- מלאי הזכויות לא הוריד תמונות ולא יצר תמלול. הוא מאמת את מטא-נתוני הרישוי של דפי הקבצים בלבד.
- סיכום נשמר: `leiden_yerushalmi_scan_inventory_summary_2026-12-27.json`. Artifact מלא #17987135886.

### הורדות PDF מקוריות
1. **דפוס סלאוויטא 1800 — הצלחה**
   - PDF בן 3 עמודים.
   - גודל: 2,011,476 bytes.
   - SHA-256: `13dd06ebc20bd1f1f9b7c2c7ef245a4f17826af3130806d0de668321b3accaba`.
   - Artifact [17986347857](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52136215257/artifacts/17986347857).

2. **כתב יד תימני, Columbia / ldpd_11549094_000 — הצלחה**
   - PDF בן 266 עמודים.
   - גודל: 16,560,641 bytes.
   - SHA-256: `2533dc360c2eccddefc73a5bf46352f2c71e70fe1714f325ba8ec5e8010fc9ec`.
   - Artifact [17986612274](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52136901452/artifacts/17986612274).
   - מדובר בעדות נוסח תימנית למסכתות מגילה, מועד קטן וזבחים. יש חוסרים וסידור עלים שדורש בדיקה, והיא נשארת נפרדת מהדפוס.

3. **כתב יד תימני, Columbia / ldpd_11549093_000 — עדיין בתהליך**
   - צפוי PDF בן 240 עמודים. אין לסמן הצלחה עד קבלת artifact ואימות SHA-256/מספר עמודים/גודל.
   - Workflow [52136901452](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52136901452).

### הגנות
- שלושת הקבצים דרשו/דורשים אימות Public Domain ברמת דף Commons הספציפי לפני הורדה.
- בקובצי קולומביה יש חוסרים ו/או חומר משולב (רי״ף, שאילתות, רמב״ם, רש״י). חובה לבודד שכבות לפני תמלול.
- אין OCR, אין תמלול, אין dataset, אין הרשאת אימון מאומתת ולא שונו משקולות.

## סיום בדיקות הזכויות והורדת סריקות — 27 בדצמבר 2026
- כתב יד ליידן Or. 4720: [הרצה 52136293002](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52136293002) השלימה מלאי של 1,341 קובצי עמוד ב-Commons. כל 1,341 סווגו Public Domain scan; 6/6 דוגמאות מפורשות (שלושה דפי ליידן ושלושה קובצי PDF של הבבלי) עברו בדיקת רישוי. לא הורדו 1,341 הדפים; זהו מלאי מטא-נתוני זכויות.
- דפוס סלאוויטא 1800: 3 עמודים, 2,011,476 bytes, SHA-256 `13dd06ebc20bd1f1f9b7c2c7ef245a4f17826af3130806d0de668321b3accaba`; artifact #17986347857.
- כתב יד תימני Columbia `ldpd_11549094_000`: 266 עמודים, 16,560,641 bytes, SHA-256 `2533dc360c2eccddefc73a5bf46352f2c71e70fe1714f325ba8ec5e8010fc9ec`; artifact #17986612274.
- כתב יד תימני Columbia `ldpd_11549093_000`: 240 עמודים, 14,670,420 bytes, SHA-256 `f4832b1dbe77a98ea2896aa9937847fa84669370c60251dc9dbdd69a65369200`; artifact #17987570595. הורד מ-Internet Archive אחרי HTTP 429 ב-Commons, לאחר בדיקת רישוי בדף Commons/ב-API. גודל ומספר עמודים תאמו למטא-נתוני Commons.
- גודל, MIME, חתימת PDF, מספר עמודים ו-SHA-256 נבדקו בכל הורדה. ב-mirror IA הגיבוב מתייחס לעותק שהורד בפועל, ולא הושוותה זהות byte-for-byte מול עותק Commons.
- כל הסריקות נשארות מקורות סרוקים בלבד. כתבי היד התימניים הם עדויות נוסח נפרדות, עם חוסרים ותוכן משולב בחלק מהכרכים. אין OCR/תמלול, אין dataset, אין הרשאת אימון, לא הופעל SFT/LoRA ולא שונו משקולות.

## עדכון סריקות — תוצאות נוספות מ-27 בדצמבר 2026

הרצת audit #24 (52148305312) בדקה 1,341 פריטי Leiden ו-7 קובצי סריקה מפורשים:
- 1,341/1,341 קובצי Leiden סווגו `verified_public_domain_scan`.
- 7/7 קובצי סריקה מפורשים סווגו `verified_public_domain_scan`, כולל דפוס בומברג 1523.
- אותו audit לא הוריד bytes ולא יצר תמלולים, מאגר או משקולות: scan_bytes_downloaded=0; transcriptions_created=0; training_authorized_count=0; dataset_created=false; model_weights_changed=false.

הורדת בומברג מ-Commons נחסמה ב-HTTP 429 אחרי שבעה ניסיונות. הוגדר fallback ממוקד לכתובת HebrewBooks downloadhandler של פריט 45298; הכתובת עדיין pending לאימות. בדיקת ההורדה החדשה רצה בנפרד ללא חזרה על קובץ Columbia שכבר אומת בעבר.

## תוצאת הורדת סריקת בומברג — 27 בדצמבר 2026

הורדת פריט בומברג 1523 דרך מקור המראה של HebrewBooks הושלמה בהצלחה ב-run #21:
[52148967848](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52148967848). ה-Artifact נשמר ב-[yerushalmi-bomberg-venice-1523-scan](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52148967848/artifacts/17990719009).

אימות עצמאי לאחר ההורדה:
- PDF תקין, 528 עמודים, לא מוצפן.
- 68,608,467 bytes.
- SHA-256: `a301825dc3dc0426ea15223d75709b71403525a07795dd3dd1c4125f6cabd8d7`.
- SHA-1 של הקובץ שהורד: `4012827cdee4d7a8ea0f442aeb196fc7fa565be6`.
- SHA-1 במטא־נתוני Commons: `e743f2516c6e8c597d4d5396544982f107f46645` — **אינו תואם** לקובץ המראה שהורד. לכן אומתו שלמות PDF ומספר עמודים בלבד; זהות בינארית/שקילות תוכן מול קובץ Commons עדיין לא הוכחה.

אין OCR או תמלול, אין dataset ואין אימון. סטטוס הסריקה נשאר pending להשוואת תוכן/מהדורה. הרשאות אימון 0; משקולות לא שונו.

## אימות חוזר לאחר עדכון המניפסט

הרצת audit #25:
[52148813557](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52148813557) — success:
1,341 קובצי Leiden ו-7 קבצים מפורשים, כולם סווגו כ-Public Domain scan metadata. הבדיקה אינה מורידה bytes ואינה יוצרת תמלול, dataset או משקולות. הרשאות אימון 0.


## עדכון נוסף — preflight עצמאי ל-44 טקסטי נחלת הכלל — 27 בדצמבר 2026

נוסף workflow ייעודי שמפריד בין מסלול נחלת הכלל לבין תור 14 המקורות שממתינים להרשאות נפרדות:
- Validator: lab/training_data/validate_public_domain_training_candidates.py
- Tests: lab/training_data/test_validate_public_domain_training_candidates.py
- Workflow: .github/workflows/public-domain-training-candidates.yml
- CI: [52151957106](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52151957106) — success
- Artifact: [17992509781](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52151957106/artifacts/17992509781)

תוצאות מהלוג:
- 44/44 מועמדים עברו את בדיקת המטא־נתונים והטקסט; 0 שגיאות.
- 41 מועמדי תנ״ך ו-3 מועמדי שולחן ערוך.
- נבנו מחדש 34,772 מקטעים מדויקים ו-4,634,694 תווים; גיבובים, מבנה מקונן, מראי מקום ושימור Unicode נבדקו.
- שבע בדיקות יחידה עברו.
- מצב התוצאה נשאר pending_jurisdiction_and_source_review; לא הוענקה הרשאת אימון, לא נוצר dataset ולא השתנו משקולות.

יש לפרש הצלחה זו כ-preflight טכני עצמאי בלבד, לא כאישור משפטי או אישור סופי לנוסח/מהדורה. 44 הטקסטים הם תנ״ך ושולחן ערוך בלבד. בבלי וירושלמי עדיין דורשים מסלול טקסט ואימות ייעודי; רשומות NLI/סריקות לבדן אינן תמלול מאומת.

## השלמת בדיקות Leiden קודמות

- Audit #26 [52149304925](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52149304925) הסתיים בהצלחה: 1,341/1,341 קובצי קטגוריית Leiden ו-7/7 קבצים מפורשים במניפסט סריקות עברו בדיקת זכויות ברמת מטא־נתונים.
- שלוש הורדות הדוגמה ב-run #13 [52149304884](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52149304884) הסתיימו בהצלחה: Nedarim artifact 17992726986; Berakhot 9 artifact 17992032485; Berakhot 2 artifact 17991633368.
- ההורדות מאשרות זמינות ושלמות קבצים כפי שנבדקו ב-workflow; הן אינן מאמתות עדיין תמלול, נוסח מלא, או התאמה לכל שורה במאגר.
## אימות חוזר לאחר תיקון workflow — 27 בדצמבר 2026, 18:26 UTC

נמצא ותוקן תו בריחה מיותר בביטוי concurrency של ה-workflow. לאחר התיקון workflow רץ מחדש והסתיים בהצלחה:
- [Run 52152287125](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52152287125) — success.
- Job 161265761940 — success.
- Artifact: [17992428438](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52152287125/artifacts/17992428438).
- תוצאות זהות: 44/44 מועמדים עברו, 0 שגיאות, 34,772 מקטעים, 4,634,694 תווים; training_authorized_count=0; לא נוצר dataset ולא השתנו משקולות.
## תור זכויות אימון ייעודי ל-44 מועמדי PD — 27 בדצמבר 2026, 18:39 UTC

### הפרדת מסלולי הזכויות
נמצא שהוולידטור דרש בעבר אישור מבעל זכויות גם למקור שמסומן Public Domain. התיקון מפריד בין:
- Public Domain: בסיס נחלת הכלל, תחום שיפוט, ראיית זכויות מדויקת והערכת הכיסוי של SFT/LoRA ושל עדכון המשקולות; ללא דרישת תיבת permission מבעל זכויות.
- CC/מקורות מוגנים: מסלול ההרשאה המפורשת הקיים נשמר. NC דורש הרשאה ישירה; ShareAlike נשאר תנאי בהתאם לתוכנית ההפצה.

גם לאחר מעבר הטופס/validator, הרשומה מוכנה רק לביקורת זכויות עצמאית ואינה מאושרת לאימון.

### תור עצמאי ל-44 מועמדי הטקסט
- Builder: `lab/training_data/build_public_domain_training_rights_queue.py`.
- Tests: `lab/training_data/test_build_public_domain_training_rights_queue.py`.
- Workflow: `.github/workflows/public-domain-rights-review-queue.yml`.
- CI סופי לאחר תיקון regex וסידור Node check: [52153802559](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52153802559) — success.
- Artifact: [public-domain-training-rights-review — 17993875923](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52153802559/artifacts/17993875923).
- התור כולל 44 רשומות: 41 תנ״ך ו-3 שולחן ערוך. לכל אחת נשמרים source text, SHA-256, מהדורה, מראה מקום, source/version URLs, source_group_id וגיבוב תמונת-מצב מטא־נתונים.
- סטטוס כל הרשומות: `pending_public_domain_basis_review`. תור זה אינו מעניק rights_basis, אינו ממלא תחום שיפוט ואינו מסמן ראיה חיצונית כאילו נבדקה.

### אימות אוטומטי
- 7 בדיקות preflight עברו.
- 6 בדיקות builder עברו.
- 20 בדיקות rights-decision validator עברו, כולל מקרה PD ללא אישור מבעל זכויות, אך עם הערכות scope נפרדות ל-SFT/LoRA ולעדכון משקולות.
- בדיקת תחביר JavaScript של טופס זכויות האימון עברה באמצעות Node 22.
- `external_rights_evidence_verified_count=0`, `jurisdiction_reviews_complete_count=0`, `training_authorized_count=0`; לא נוצר dataset ולא השתנו משקולות.

### מסקנה ומגבלה
הושלם כעת צינור נפרד שמאפשר להעביר את 44 מועמדי ה-PD לביקורת בסיס משפטי מדויקת בלי להמתין ל-14 ההרשאות האחרות. השלב הבא הוא אימות מהדורה/סריקה/תחום שיפוט וביקורת עצמאית של מועמדים נבחרים. אין לקדם את כל 44 אוטומטית. כרגע הקורפוס הדיגיטלי עדיין מכיל טקסטי תנ״ך ושולחן ערוך בלבד; טקסט בבלי/ירושלמי מאומת עדיין חסר.
## ביקורת רשומות NLI מדויקות — שלושת מועמדי שולחן ערוך — 27 בדצמבר 2026

דוח ביקורת מלא: `SHULCHAN_ARUCH_PD_EXACT_EDITION_AUDIT_2026-12-27.md`; manifest sidecar: `public_domain_exact_source_audit_2026-12-27.jsonl`.

### ממצאים
- **חושן משפט, למברג 1898** — Sefaria exact-version page marks Public Domain, but the NLI record linked by the candidate source ID (`NNL_ALEPH990020977730205171`) is explicitly marked copyright-restricted/no use license. This conflict is now hard-blocked in the PD review queue. Two distinct NLI Choshen Mishpat records marked PD unrestricted were found as alternative scan candidates, but neither has yet been identified as the same Lemberg 1898 edition or text-matched.
- **אורח חיים, מגיני ארץ, למברג 1893** — Sefaria exact-version metadata says Public Domain; the matching NLI Maginei Eretz/Orach Chayim item (`NNL_ALEPH990020840800205171`) says Public Domain unrestricted. The item is a composite volume with 25 commentaries; exact printed year/scan match and base-text layer extraction remain pending. Other NLI Maginei Eretz copies with noncommercial-only conditions have different record IDs and are not applied to this candidate.
- **יורה דעה, אשלי רברבי, למברג 1888** — Sefaria exact-version metadata says Public Domain; the NLI Ashlei Ravrevei/Yoreh Deah item (`NNL_ALEPH990020977650205171`) says Public Domain unrestricted. Exact print year and base-text/commentary layer separation remain pending.

### Queue integration and CI
- The PD queue builder now reads `public_domain_exact_source_audit_2026-12-27.jsonl`, checks candidate ID + edition + text SHA-256, and enforces a hard block for conflicting NLI rights metadata.
- Final CI: [run 52155040449](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52155040449) — success.
- Artifact: [public-domain-training-rights-review — 17993099951](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52155040449/artifacts/17993099951).
- Queue result: 44 entries; 1 blocked source-rights conflict; 2 pending exact edition/base-layer review; 41 exact catalogue records not yet audited. Only the 2 audited-but-pending candidates are counted for preliminary independent review.
- 37 unit/validator tests and the Node syntax check passed. `training_authorized_count=0`; no decisions submitted; no dataset; no training; no weight changes.

## תיקון התאמת טופס ל־eligibility ולמסלול PD — 27 בדצמבר 2026

נמצא פער בין תור ה־PD לבין טופס ההחלטות:
- תור ה־PD מסמן רק שני מועמדים (אורח חיים ויורה דעה) כראויים להעברה ראשונית לביקורת בסיס PD; חושן משפט חסום ו־41 רשומות נוספות עדיין לא עברו ביקורת קטלוג מדויקת.
- טופס הדפדפן הציג אפשרות "העברה לביקורת עצמאית" לכל 44 הרשומות, דרש תיבות של בעל זכויות גם ממקורות PD, ולא הציג את שתי הערכות היקף ה־PD.
- הוולידטור לא בדק את שדה eligibility של תור המקור, ולכן היה עלול לקבל חבילה מלאה ממקור שעדיין לא עבר ביקורת קטלוג מדויקת.

תיקון:
- ה־validator חוסם כל החלטת העברה לביקורת אם eligible_for_independent_pd_basis_review אינו true.
- הטופס מציג אפשרות העברה לביקורת רק למועמד eligible; למקורות האחרים נשארות אפשרויות המתנה/החרגה בלבד.
- מקורות PD מקבלים שדות הערכה נפרדים ל־SFT/LoRA ולעדכון משקולות; מקורות CC/הרשאה ישירה ממשיכים לדרוש אישור מפורש מבעל זכויות.
- הטופס מציג את הערת המקור, קישורי המקור/המהדורה ואת חסמי הביקורת מתוך שדות התור בפועל.
- נוספו בדיקות Python ל־validator ובדיקות Node ללוגיקת הטופס; ה־workflow מריץ אותן.
- התיקון אינו משנה את תור המקורות או את ה־sidecar, אינו מסמן מקור כמאושר, ואינו יוצר dataset או משנה משקולות.

## תוצאות CI לאחר תיקון eligibility — 27 בדצמבר 2026, 18:53 UTC

- Public Domain rights queue: [run 52155464244](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52155464244) — success. עברו 7 בדיקות candidate preflight, 10 בדיקות queue builder, 21 בדיקות rights validator, בדיקת תחביר JS, ובדיקת Node של טופס PD/CC (5 מקרי מדיניות + בדיקות שדות UI).
- Torah training-rights gate: [run 52155464274](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52155464274) — success. עברו 8 בדיקות שער, 21 בדיקות validator ו־12 בדיקות מתאם SFT; נבנתה חבילת בדיקה ונבדק preflight מול train/validation בלבד.
- תור ה־PD נשאר 44 רשומות: 1 חסומה בסתירת זכויות, 2 ממתינות להתאמת מהדורה/שכבת טקסט, 41 ללא ביקורת קטלוג מדויקת; 2 בלבד זכאיות להעברה ראשונית לביקורת עצמאית.
- חבילת ההחלטות ריקה: decision_records=0; training_authorized_count=0; dataset_created=false; training_started=false; model_weights_changed=false.
- מבחן העיוור ומפתח התשובות לא נקראו. ה־PR נשאר פתוח ולא מוזג, ו־main לא השתנה.

## השלמת ביקורת ביבליוגרפית וכיסוי טקסט לשולחן ערוך — 27 בדצמבר 2026, 19:03 UTC

- אורח חיים, מגיני ארץ, למברג 1893: שני קטלוגי מכירה עצמאיים מתארים חלק א׳ סימנים 1–416 וחלק ב׳ סימנים 417–697 (25 מפרשים). הטקסט הקיים מכיל את כל סימנים 1–697 ללא חוסרים, 4,171 מקטעים, 943,151 תווים. התאמה לסריקה הספציפית של NLI והפרדת גוף הטקסט עדיין pending.
- יורה דעה, אשלי רברבי, למברג 1888: RSL מאשר ביבליוגרפית חלק ב׳, 292+38 דפים, 20 מפרשים וקישור למערכת NLI 2097765; NLI כולל רשומות PD לשני החלקים. טקסט המועמד חסר סימן 169 בטווח 1–403. חובה לברר מול הסריקה אם זה חוסר אמיתי או חוסר בתמלול.
- חושן משפט: נשמרו ארבע רשומות NLI PD unrestricted חלופיות; אחת נוספת non-commercial-only הוחרגה. אין עדיין התאמת מהדורה/טקסט אלטרנטיבית, ולכן המועמד הקיים נשאר חסום בגלל סתירת זכויות.
- CI לאחר הכנסת ראיות הכיסוי והמהדורות לתור: [52156718045](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52156718045) — success; artifact [17995096659](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52156718045/artifacts/17995096659).
- בדיקות: 7 preflight, 13 queue-builder, 21 rights-validator; Node syntax/UI test passed. תור 44: 1 blocked, 2 pending edition/layer, 41 exact catalog records unaudited; 2 בלבד מוכנים להמשך ביקורת ראשונית. No training rights, no dataset, no weights changed.
## מגבלת גישה לסריקות — 27 בדצמבר 2026, 19:05 UTC
- רשומות NLI המדויקות לאורח חיים/יורה דעה מסומנות PD unrestricted, אך דפי HTML לא חשפו URL סריקה ישיר; בכרטיס אורח חיים מופיע כפתור קריאה מקוונת.
- Merhav מציין שחלק מהפריטים הדיגיטליים ניתנים לצפייה מהבית וחלקם רק בספרייה. לכן status נשאר pending עד השגת סריקה שניתן לבדוק.
- רשומת RSL לאשלי רברבי חלק ב׳ מספקת פרטי MARC מדויקים ואפשרות להזמנת העתק, אך לא נמצא בה קישור פתוח לסריקה מלאה.
- רשימת Sefaria digitized מציינת את מהדורות למברג כטקסטים שעברו דיגיטציה, לא כראיה מספקת להתאמת הסריקה הספציפית.
- אין עדיין שער/קולופון שנבדק, אין השוואת טקסט לסריקה ואין הפרדת שכבות מאומתת.

## השלמת בדיקת סריקות קשורות ומראה מקום קס״ט — 27 בדצמבר 2026

- במגיני ארץ אורח חיים נבדקו חזותית שני שערי סריקה קשורים, חלק ראשון וחלק שני; שניהם מציינים במפורש את דפוס למברג תרנ״ג ואת ההדפסה החוזרת בירושלים תשכ״א. דפי הקבצים מציגים PD/PDM; 325 ו-369 עמודים בהתאמה. הסריקות מפנות ל-NLI scan record NNL_ALEPH001157672, שאינו זהה למזהה רשומת הזכויות של המועמד. לא הורדו PDFs, לא חושבו hashes, לא הושווה טקסט ולא הופרדו שכבות הפירוש. המועמד נשאר pending.
- ביורה דעה אשלי רברבי 1888, Kavanot מציג את קס״ט כערך עצמאי עם 0 סעיפים והודעת חסר דיגיטלי, ומקשר לקס״ח בעל כותרת משולבת קסח־קסט עם 27 סעיפים. missing_simanim=[169] נשאר בשדה הגולמי; זו אינדיקציה למראה מקום דיגיטלי משולב, לא הוכחה לתוכן הדפוס בלי התאמה לסריקה.
- חלופות חושן משפט נשארות thumbnail-only; אין שער/קולופון, שנת דפוס או טקסט תואם. המקור למברג 1898 נשאר חסום.
- ה-builder מעביר כעת את ראיות שערי הסריקה הקשורים, ממצאי locator דיגיטלי ותוצאת בדיקת thumbnail חלופי ל-Artifact. נוספו ספירות נפרדות שמבחינות בין שערי סריקה קשורים שנצפו לבין PDFs מלאים/התאמת טקסט שלא אומתו.
- אין שינוי בזכויות או באימון: 44 מועמדי PD, 1 חסום, 2 pending, 41 לא נבדקו; 0 הרשאות אימון.
