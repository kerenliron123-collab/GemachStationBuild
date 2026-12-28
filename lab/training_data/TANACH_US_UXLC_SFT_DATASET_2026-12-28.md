# מאגר SFT ראשון — Tanach.us UXLC 2.6 build 27.7

תאריך: 28 בדצמבר 2026  
ענף: torah-lab-stage-c  
Workflow: [run 52366804501](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52366804501) — SUCCESS

## הרשאה והיקף
המאגר הופק אך ורק מתוך Tanach.xml.zip הרשמי של Tanach.us UXLC 2.6 build 27.7, בהתאם לאישור הכתוב של המפרסם ולהוראת המשתמש מ-28.12.2026 להכין את המאגר. לא נכללו גרסאות Sefaria ישנות, מקורות אחרים או חמשת קובצי DH.

- SHA-256 לארכיון: 423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e
- SHA-256 לאינדקס: 572ebac6d0249fbabaf808bf32377cab1b7b43fbb7ab0e6a5b2856c019a2278e
- 39 קובצי XML, 929 פרקים, 23,213 פסוקים.
- 1,111 פסוקים עם וריאנטים כתיב/קרי; ה-XML המקורי נשמר ללא flattening.

## מבנה הדוגמאות
כל פסוק הפיק שתי דוגמאות:
1. מראה מקום עברי → ה-XML המדויק של הפסוק.
2. מראה מקום אנגלי → אותו XML מדויק.

סה״כ 46,426 דוגמאות. החלוקה בוצעה לפי קבוצות פרקים, ולאחר איחוד קבוצות שיש ביניהן יעד XML זהה, כדי למנוע זליגה של פסוק זהה בין מחיצות.

| מחיצה | דוגמאות | קבוצות מקור |
|---|---:|---:|
| train | 37,190 | 747 |
| validation | 4,774 | 94 |
| test | 4,462 | 88 |
| **סה״כ** | **46,426** | **929 קבוצות לפני איחוד; 834 רכיבים לאחריו** |

בדיקות המאגר קבעו:
- source_groups_are_disjoint=true
- identical_verse_xml_targets_are_disjoint=true
- פלט המקור נשמר ב-XML המקורי.
- train ו-validation אומתו מול SHA-256 של המניפסט.

## ייחוס
קובץ ATTRIBUTION.txt כולל את השורה המדויקת:
Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), Tanach.us Inc., West Redding, CT, USA, Oct 2026.

## תוצאות CI
- הרשאת מפרסם: 10 בדיקות עברו.
- בונה מאגר Tanach: 5 בדיקות עברו.
- בדיקות קדם־אימון DictaLM: 13 עברו.
- בדיקות sentence lab: 257 בדיקות Python עברו; בדיקות Node עברו.
- ריצת build: [52366804501](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52366804501).
- Artifact למסירת train+validation: [18079108150](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52366804501/artifacts/18079108150).

אימות חוזר מתוך הארטיפקט שהורד:
- train.jsonl: 48,462,779 bytes; SHA-256 תואם למניפסט.
- validation.jsonl: 6,254,930 bytes; SHA-256 תואם למניפסט.
- ATTRIBUTION.txt מכיל את ייחוס Tanach.us המדויק.
- Preflight: sft_training_preflight_passed.

## גבולות שאינם נפתחים
- project_training_run_authorized=false
- blind_quality_gate_passed=false
- training_started=false
- model_weights_changed=false
- אין עדיין הוכחה לשיפור מודל.
- זהו dataset מוכן וקדם־בדיקת מאמן, לא הרצת אימון.

## הפרדת מבחן — מגבלת פרסום חשובה
ב-run 52366804501 הועלה תחילה גם ארטיפקט נפרד tanach-us-uxlc-sft-blind-test (ID 18079962632). מאחר שהמאגר ב-GitHub ציבורי, כל בעל גישת קריאה למאגר יכול להוריד ארטיפקטים; לכן ההפרדה בשם הארטיפקט אינה סודיות או בקרת גישה. תיעוד GitHub: https://docs.github.com/en/actions/how-tos/manage-workflow-runs/download-workflow-artifacts

בעקבות זאת, ה-workflow עודכן כך שבהרצות הבאות לא יעלה את טקסט test כארטיפקט ציבורי; הוא נשאר זמנית על runner ונבדק רק לנוכחות/גודל במהלך preflight. המניפסט כולל count/fingerprint/SHA בלבד. את ארטיפקט 18079962632 מהריצה שכבר הסתיימה יש למחוק ידנית דרך ממשק GitHub Actions לפני שימוש בו כערכת מבחן עיוורת. כלי GitHub המחוברים בשיחה זו אינם מספקים פעולת מחיקת Actions artifact, ולכן המחיקה עצמה לא בוצעה כאן.

בנוסף, מאחר שמקור הפסוקים וקוד החלוקה ציבוריים, ערכת המבחן הקיימת אינה סוד קריפטוגרפי. לפני הערכה עיוורת סופית יש לייצר מחיצת מבחן חדשה עם seed/מפתח שאינם מפורסמים, ולשמור אותה במיקום פרטי או בסביבת הערכה מוגנת. החלוקה הנוכחית עדיין מאומתת כלא-חופפת, והמאמן לא קרא את תוכנה.

## המשך
1. להחזיק את train+validation כמאגר הנתונים המוכן.
2. ליצור סביבת הערכה מוגנת וערכת מבחן חדשה שלא נחשפה.
3. לבצע מדידות baseline מול שיטת ההזרקה/השליפה המבוססת על המקור, בלי שינוי משקולות, ולהפריד בין נאמנות XML/תווים לבין ציון איכות אנושי.
4. לאשר הרצת SFT/LoRA רק לאחר שער העיוור ואישור פרויקט נפרד.


## אימות סופי ועדכונים נוספים — 28.12.2026

### מאגר Tanach.us לאחר חסימת פרסום test
- ריצת CI מעודכנת: [52367658475](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52367658475) — SUCCESS.
- נוצר רק artifact אחד למסירה: [18080137961 — train + validation](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52367658475/artifacts/18080137961); לא נוצר artifact נפרד ל-test.
- הארטיפקט הורד ונבדק מחדש. train.jsonl הוא 48,462,779 bytes עם SHA-256 e85ed608a2c26cb1bb62eae4967e49449a74c672dad3bc150155a723433092d8; validation.jsonl הוא 6,254,930 bytes עם SHA-256 48787fbb8ff3cb6ccf85ad2211394b9e048bb6c02b813ea92527f4cd05c7ee33. שני הגיבובים תואמים למניפסט.
- ATTRIBUTION.txt נבדק ומכיל את נוסח Tanach.us המדויק. tanach-sft-preflight.json מאשר 37,190 train, 4,774 validation, 4,462 test verified-but-not-trained, ו-test_split_read_for_training=false.
- שערי הרצה ומשקולות נשארו false.

### הסרת artifact המבחן שפורסם בהרצה הראשונה
- הרצת ניקוי חד־פעמית: [52368074171](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52368074171) — SUCCESS; מחקה את artifact 18079962632 בלבד.
- בדיקה חוזרת של artifacts בריצה המקורית 52366804501 מציגה כעת רק את artifact train-validation 18079108150; artifact המבחן אינו מופיע עוד.
- קובץ workflow הניקוי החד־פעמי הוסר מיד לאחר ההצלחה, ב-commit fd207b65dad0861fbf880f058712a7197329855f.
- מאחר שהנתונים המקוריים וה-builder פומביים, מחיצת test הישנה אינה סודיות תוכן אמיתית גם לאחר מחיקת הארטיפקט. היא נשארת הפרדה טכנית של split בלבד; לא נספור אותה כמבחן עיוור סודי.

### בדיקות חמשת תחומי המועמדים
- התגלה כי שתי רשומות NLI חדשות השתמשו בתווית pending חדשה, שאינה מקובלת על בודק הקורפוס. לא היתה זו בעיית זכויות ולא היתה העברה לאימון.
- תווית הסטטוס הותאמה לערך pending התקני בלבד; כל שדות training_authorized, dataset_imported, model_weights_changed נשארו false.
- חמש הרצות הבדיקה עברו לאחר התיקון:
  - בבלי: [52367956471](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52367956471) — 22 מועמדים PD metadata, 4 החרגות לא־מסחריות, 0 מאושרים לאימון.
  - תנ״ך: [52367956488](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52367956488) — 15 מועמדים PD metadata, 2 החרגות לא־מסחריות, 0 מאושרים לאימון.
  - ירושלמי: [52367956551](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52367956551) — 10 מועמדים PD metadata, 0 החרגות לא־מסחריות, 0 מאושרים לאימון.
  - שולחן ערוך: [52367956492](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52367956492) — 3 מועמדים PD metadata, 2 החרגות לא־מסחריות, 0 מאושרים לאימון.
  - רמב״ם: [52367956637](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52367956637) — מועמד PD metadata אחד, 0 החרגות לא־מסחריות, 0 מאושרים לאימון.
- אלה בדיקות קטלוגיות/מטא־נתונים בלבד, לא אישורי מהדורה/נוסח/אימון. לא נוצר dataset ממקורות אלו.

### מצב ענף
- ענף מחקר בלבד: torah-lab-stage-c.
- ראש ענף לאחר הסרת workflow הניקוי: fd207b65dad0861fbf880f058712a7197329855f.
- main נשאר bfb7827401f5cbdcad1e8818e56100ff68855a87; PR #1 פתוח ולא מוזג.


## אימות חוזר של המאגר וקדם־בדיקת המאמן — 28.12.2026
- [Workflow 52377879959](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52377879959) — SUCCESS.
- המאגר נבנה מחדש מאותו snapshot רשמי וה-workflow אימת את מלוא הספירות, ה-provenance, גיבובי הקבצים והמצב הסגור של שערי ההרצה.
- נבדקו 41,964 רשומות provenance של train+validation מול הדוגמאות בפועל.
- המאמן החזיר `sft_training_preflight_passed`; ‏`test_split_read_for_training=false`, ‏`project_training_run_authorized=false`, ‏`training_started=false`, ‏`model_weights_changed=false`.
- artifact train+validation: [18082804757](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52377879959/artifacts/18082804757), ‏3,737,694 bytes, digest ‏`sha256:da1b95e99da64e12b015cd9d624dbcafe282cd4eab332fa74bd07c09b4188e98`, תפוגה 28 במרץ 2027.
- לא הועלה artifact של test.


## בנייה חוזרת ואימות — run 52381144557
- ריצת Build authorized Tanach.us SFT dataset and preflight #11 — SUCCESS.
- נבנו מחדש 46,426 דוגמאות מ-23,213 פסוקים: train 37,190; validation 4,774; test 4,462.
- בדיקות הרשאת מפרסם, בונה, provenance, גיבובי train/validation, trainer preflight והפרדת test עברו.
- test_split_read_for_training=false; project_training_run_authorized=false; blind_quality_gate_passed=false; training_started=false; model_weights_changed=false.
- artifact train+validation בלבד: 18084434133, ‏3,737,694 bytes, digest sha256:9fcd11c831b7d4394d6f2c2e877e21f84502e1353e81f5564753f2e376af2573, תפוגה 28.3.2027.
- בדיקת DictaLM software preflight נפרדת עברה גם היא ב-run 52381144699. היא מאמתת תאימות תוכנה ו-metadata, לא GPU או אימון בפועל.
