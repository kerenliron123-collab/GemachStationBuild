# אימות שלושה מקטעים — שולחן ערוך אורח חיים, מגיני ארץ (31.12.2026)

תאריך בדיקה: 31 בדצמבר 2026  
היקף שאושר על ידי המשתמש: `source_metadata_and_exact_text_verification_only`  
ענף: `torah-ws1-sft-format-20261231`  
מצב: **אימות מראה מקום, טקסט ורישוי דיגיטלי — PASS; התאמת סריקה פיזית לכל הכרכים — PENDING; הרשאת Blind — לא ניתנה.**

## תקציר החלטה

שלושת מראי המקום נמצאו במבנה המקור המדויק של מועמד הטקסט `shulchan-aruch-oc-full-maginei-1893`; הטקסט העברי בכל אחד מהם תואם לטקסט המוצג באותו מראה מקום ב-Sefaria. Sefaria מציינת לגרסת אורח חיים הנוכחית את `Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893`, מקור NLI, דיגיטציה Sefaria ורישיון Public Domain. רשומת NLI המקושרת מציגה נחלת הכלל — שימוש חופשי, לרבות שימוש מסחרי, אך בעמוד הנגיש לא מופיעה שנת הדפוס, והקישור לסריקה מלאה לא סיפק קובץ שניתן היה להשוותו חזותית בבדיקה זו.

לכן:
- מראה מקום: **PASS**
- התאמת הטקסט לשדה המקור הדיגיטלי של Sefaria: **PASS**
- רישוי דיגיטלי לפי Sefaria/NLI: **PASS, בכפוף לבדיקת מגבלות חוקיות נוספות**
- שנת ההדפסה וההתאמה הפיזית של כרך א׳ לסריקת NLI: **PENDING — לא אומתה חזותית**
- הפרדת גוף השולחן ערוך/הגהות הרמ״א משכבות המפרשים בסריקה הפיזית: **PENDING**
- אישור שימור מקור/הערכה עיוורת: **לא ניתן**
- הרשאת אימון / SFT / LoRA: **לא קיימת**

אין להעביר אף אחד משלושת המקטעים למרשם ההרשאות, ל-holdout, ל-packet, ל-Train/Validation או למאגר אימון על סמך בדיקת האימות הנוכחית בלבד.

## מועמד המקור שנבדק

קובץ: `lab/training_data/public_domain_text_candidates.jsonl`  
Git blob SHA-1 של הקובץ בענף הבדיקה: `5e8a5c019555608e9aee5ea04932945e5af7e39e`  
מזהה רשומת המקור: `shulchan-aruch-oc-full-maginei-1893`  
מהדורה שמצוינת ברשומת המקור: `Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893`  
רישיון שמוחזר ברשומת המקור: `Public Domain`  
מקור/ייחוס: NLI, דיגיטציה Sefaria  
כתובת NLI שהופיעה ברשומת המקור: `https://www.nli.org.il/he/books/NNL_ALEPH002084080`  
רשומת NLI הנוכחית שנפתחה: `https://www.nli.org.il/he/books/NNL_ALEPH990020840800205171/NLI`  
גרסת מקור SHA-256: `8906655f61b309a6c800fba5c5f0a883d244dcaed280cc09f2cebd823dcaabcd`  
מבנה: `JaggedArrayNode`, עומק 2, `Siman` ואז `Seif`; 4,171 מקטעים ו-943,151 תווים.

דגלי ה-API שנשמרו ברשומת המועמד: מראה מקום אומת, גרסה מדויקת נמצאה, רישיון תואם, שפה עברית, והטקסט הוחזר מהגרסה המדויקת. אלה דגלי ביקורת של רשומת המקור; הם אינם תחליף להשוואת סריקה פיזית של כל הכרכים.

## תוצאות לפי מראה מקום

ה-SHA-256 להלן חושב על המחרוזת המלאה כפי שנשמרה במקטע `source_text_structure[siman-1][0]`, בקידוד UTF-8, ללא נרמול נוסף.

| מראה מקום | אורך תווים | SHA-256 של המקטע | התאמה לדף Sefaria |
|---|---:|---|---|
| אורח חיים ל״ט:א׳ (39:1) | 218 | `d9dd6b20afe8a740d95ce316a5e7a15ccf09e5a70b621094d5b6f948bf01e9f1` | התאמה מלאה לטקסט העברי שמוצג בדף |
| אורח חיים קנ״ו:א׳ (156:1) | 855 | `2176a7094a472d293e03d8351abc74a5242061567cecd4021d3fce2c452f3f70` | התאמה מלאה לטקסט העברי שמוצג בגרסת Maginei Eretz |
| אורח חיים תקפ״ה:א׳ (585:1) | 84 | `f6704208bb63aaf552dbc27318e6c8d81155e74781bc08f806cf6e48cc4ba1ba` | התאמה מלאה לטקסט העברי שמוצג בדף |

### אימות דפים ומראה מקום

- 39:1 — דף Sefaria מציג במפורש את מראה המקום ואת הטקסט העברי:  
  https://www.sefaria.org/Shulchan_Arukh,_Orach_Chayim.39.1?lang=he&with=Topics
- 156:1 — דף Sefaria מציג את המראה והטקסט; נבדקה גם בחירת הגרסה המפורשת `Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893`:  
  https://www.sefaria.org/Shulchan_Arukh,_Orach_Chayim.156.1?lang=he  
  https://www.sefaria.org/Shulchan_Arukh,_Orach_Chayim.156.1?lang=bi&vhe=hebrew%7CMaginei_Eretz%3A_Shulchan_Aruch_Orach_Chaim%2C_Lemberg%2C_1893&with=Translations
- 585:1 — דף Sefaria מציג במפורש את מראה המקום והטקסט העברי:  
  https://www.sefaria.org/Shulchan_Arukh,_Orach_Chayim.585.1?lang=bi&with=About

דפי About שנבדקו עבור 39:1 ו-585:1 מציגים את גרסת המקור הנוכחית כ-Maginei Eretz, Lemberg 1893, מקור NLI, דיגיטציה Sefaria, רישיון Public Domain. אותה מהדורה מופיעה גם בדף About של מקטע אורח חיים 160:1, באותו ספר.

## רישוי וייחוס

### Sefaria

דפי About של Sefaria מציגים:
- גרסה: `Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893`
- Source: `nli.org.il`
- Digitization: `Sefaria`
- License: `Public Domain`

כתובות:
- https://www.sefaria.org/Shulchan_Arukh,_Orach_Chayim.39.1?lang=bi&with=About
- https://www.sefaria.org/Shulchan_Arukh,_Orach_Chayim.585.1?lang=bi&with=About
- https://www.sefaria.org/Shulchan_Arukh,_Orach_Chayim.160.1?lang=bi&with=About

### הספרייה הלאומית

רשומת NLI `NNL_ALEPH990020840800205171` מתארת את הפריט כ-`זה שולחן הטהור`, מאת רבי יוסף קארו, ומקשרת אותו בתגיות ל-`שלחן ערוך. אורח חיים`. תנאי השימוש בעמוד מציינים **נחלת הכלל — שימוש חופשי**, לרבות שימוש מסחרי, ומבהירים שיש לבדוק מגבלות חוקיות נוספות. העמוד שנבדק אינו מציג שנת הוצאה בשדות הגלויים; קישור MARC נפתח כמערכת JavaScript ולא החזיר רשומת MARC קריאה.

רשומה:
https://www.nli.org.il/he/books/NNL_ALEPH990020840800205171/NLI

### התאמת הדפוס לשנת 1893

הקטלוג של Kedem Auction 37, פריט 318, מתאר במפורש את כרך ב׳ של Maginei Eretz, סימנים 417–697, עם 25 מפרשים, למברג 1893. בכך יש תמיכה ביבליוגרפית עצמאית לכך שמקטע 585:1 שייך לכרך ב׳ של מהדורה זו.

מקור:
https://bidspirit-images.global.ssl.fastly.net/kedemauctionDocs/420/catalog/catalog37.pdf#page=220

ביקורת המאגר הקודמת ציינה גם את קטלוג Kedem Auction 49, פריט 224, עבור כרך א׳, סימנים 1–416, למברג 1893. קישור ה-PDF שנשמר בדוח הקודם לא היה נגיש להורדה/צילום בעת האימות הנוכחי. לכן מראי המקום 39:1 ו-156:1 מסתמכים בבדיקה הנוכחית על מהדורת Sefaria המדויקת והמטא-נתונים שלה, אך התאמת כרך א׳ לסריקה פיזית עצמה נשארת pending.

### מה לא אומת בסריקה

רשומת NLI מתארת כרך עם 25 מפרשים. לא התקבל בבדיקה זו קובץ סריקה מלא או IIIF שניתן היה לפתוח ולהשוות חזותית למקטעים. לכן לא נטען:
- שהסריקה הספציפית ברשומת NLI זהה בוודאות לעותק למברג 1893 של Sefaria;
- שכל שכבות המפרשים נפרדות מן הטקסט הבסיסי בסריקה;
- שהמקטעים הועתקו ישירות מן הדפים הפיזיים ולא מן השכבה הדיגיטלית של Sefaria.

זוהי מגבלת ראיות ולא ממצא של טעות בטקסט. אין לשנות את גיבובי המקור או לסמן את הראיה כשלמה ללא בדיקה נוספת.

## החלטה תפעולית

שלושת המקטעים נשארים **מאומתים ברמת מראה מקום וטקסט דיגיטלי, אך pending ברמת התאמת סריקה מלאה ואישור שימוש נפרד**.

לא בוצעו:
- הוספת רשומות ל-`human_approvals.jsonl`;
- הוספת הרשאות ל-`blind_evaluation_source_permissions.json`;
- הוספת הרשאות שליפה ל-`runtime_memory_permissions.jsonl`;
- יצירת זוגות baseline/memory או inference;
- יצירת holdout/packet או דירוג;
- הוספת מקטעים ל-Train/Validation או ל-SFT;
- אימון SFT/LoRA, יצירת adapter/checkpoint או שינוי משקולות.

סטטוסים נשארים:
```json
{
  "source_metadata_verified": true,
  "exact_text_matches_sefaria_version": true,
  "sefaria_version_license": "Public Domain",
  "nli_catalog_rights_label": "Public Domain — unrestricted use",
  "printed_scan_match_verified": false,
  "separate_blind_permission_granted": false,
  "training_authorized": false,
  "dataset_imported": false,
  "model_weights_changed": false
}
```

## הצעד הבא הנדרש

כדי לקדם את שלושת המקורות להערכה עיוורת, נדרשים:
1. השלמת ראיית מהדורה/סריקה — לכל הפחות אימות כרך א׳ מול קטלוג/סריקה של Lemberg 1893 ואימות שהשכבות הנלוות מופרדות.
2. אישור נפרד לשימור נוסח מדויק של שלושת המקטעים.
3. אישור נפרד ומפורש להערכה עיוורת פרטית `private_blind_evaluation_only` לכל אחד מהם.

אף אחד משלושת האישורים אינו אישור לאימון. הרשאות SFT/LoRA ושינוי משקולות נשארות חסומות בנפרד.


## בדיקה משלימה — ערוץ לקבלת קובצי המקור של ספריא (31.12.2026)

נבדק גם דף האינדקס הרשמי של ספריא, **Texts Digitized by Sefaria**:

- הדף מבהיר שהרשימה כוללת חיבורים שספריא ביצעה להם דיגיטציה, וכותב שקובצי המקור של הדיגיטציה עשויים להיות זמינים לפי בקשה.
- ברשימה מופיע במפורש **Machatzit HaShekel on Orach Chayim — Vol 1** וגם **Vol 2**, ושניהם תחת הזיהוי הביבליוגרפי "Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893".
- קישור: https://www.sefaria.org/digitized-by-sefaria (הכרכים מופיעים בשורות 2939–2944 בגרסת העמוד שנבדקה).
- דף העזרה הרשמי של ספריא מציין שפניות כלליות נשלחות ל־hello@sefaria.org; בעמוד נכתב שזמן המענה הרגיל הוא עד שני ימי עסקים: https://help.sefaria.org/hc/he/articles/21806344785308-%D7%99%D7%A6%D7%99%D7%A8%D7%AA-%D7%A7%D7%A9%D7%A8-%D7%A2%D7%9D-%D7%A1%D7%A4%D7%A8%D7%99%D7%90.

**גבול הראיה:** האינדקס מוכיח שקובצי המקור עשויים להיות ניתנים לקבלה ושכרכים 1 ו־2 קיימים ברשימת הדיגיטציה; הוא אינו מספק קובץ PDF/תמונות עמודים, אינו מוכיח שהקובץ זמין בפועל, ואינו מהווה אימות חזותי של עמודי סימנים 39 ו־156. לכן printed_scan_match_verified נשאר false וסטטוס כרך א׳ נשאר PENDING.

**הצעד התפעולי הבא:** לבקש מספריא את קובצי המקור/סריקות המקור של כרך 1, ובפרט שער, דף פרטי הדפוס והעמודים שבהם מופיעים סימנים 39 ו־156, וכן תיאור של מבנה הדיגיטציה והפרדת גוף השולחן ערוך/הגהות הרמ״א משכבות 25 המפרשים. עד לקבלת קובץ ובדיקה חזותית אין לשנות גיבובים, לאשר התאמת דפוס, להוסיף הרשאות או להעביר מקטעים ל־Blind/Train.

לא נשלחה פנייה ולא בוצעה פעולה בחשבון דואר במסגרת בדיקה זו.
