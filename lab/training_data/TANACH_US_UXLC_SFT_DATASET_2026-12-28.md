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
