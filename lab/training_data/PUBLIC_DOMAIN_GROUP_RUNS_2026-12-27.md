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
