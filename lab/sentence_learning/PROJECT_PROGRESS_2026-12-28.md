# דוח התקדמות — העורך התורני
נכון ל־28 בדצמבר 2026

## תמונת מצב מחייבת — 28 בדצמבר 2026, 21-source blind evaluation
- התקדמות כללית נשארת **43%**: המאגר והכנת התוכנה עברו, אבל טרם בוצע אימון משקולות ולא הוכח שיפור עיוור.
- מאגר Tanach.us: 46,426 דוגמאות; train ‏37,190; validation ‏4,774; test ‏4,462. ריצה חוזרת #11 ‏52381144557 עברה; test לא נקרא לאימון.
- DictaLM software+architecture preflight #5 ‏52381466079 עבר: revision ‏`5add44d6941d6ffb9eb6cc6b516f9fb4fd472494`, Qwen3, ‏Qwen2Tokenizer, תבנית שיחה, SFTTrainer זעיר, ושבעת שמות יעדי LoRA נמצאו 28 פעמים כל אחד בשלד meta-device בלבד.
- במאגר קיימים 21 אישורים מפורשים לשימור מקור מדויק בלבד: בבלי 5, תנ״ך 6, ירושלמי 4, רמב״ם 4, שולחן ערוך 2. אין אישור לשכתוב.
- ריצת smoke מקומית בענן GitHub #75 ‏52382526364 התחילה: הורדת DictaLM/GGUF, שרת מקומי, Gimmel, והרצת בדיקה בחמשת התחומים עברו; השוואת Berakhot עברה; הרצת החזרות עדיין היתה בתהליך בבדיקה האחרונה.
- **פעולת בטיחות דחופה:** run #75 נוצר לפי workflow ישן הכולל העלאת מפתח blind plaintext כארטיפקט. יש לבטל ידנית את run #75 ב-GitHub Actions לפני שלב ההעלאה. בבדיקה האחרונה הוא עדיין בשלב 13 מתוך 23 ולא העלה artifacts.
- workflow חדש commit ‏`59eba14b861256b7afaf4e29556e332ef31c18ed` מסיר העלאת מפתח גלוי ומסיר דוחות/מסדי נתונים שמגלים שיוך זרועות מארטיפקט ציבורי. מפתח נשמר רק אם קיים Actions secret בשם `TORAH_BLIND_MAPPING_PASSPHRASE`, ובמקרה זה מועלה ciphertext בלבד.
- `gpu_training_ready=false`, ‏`project_training_run_authorized=false`, ‏`blind_quality_gate_passed=false`, ‏`training_started=false`, ‏`model_weights_changed=false`.
- לא נגעו ב-main או בייצור; PR #1 נשאר פתוח ולא מוזג.

## תמונת מצב מחייבת — אימות עדכני, 28 בדצמבר 2026, 23:00 שעון ישראל

- **התקדמות כוללת: 43% — ללא שינוי.** מאגר Tanach.us ותוכנת האימון עברו את בדיקות ההכנה, אך אין עדיין תוצאת הערכה עיוורת שעוברת את הסף, אישור פרויקט להרצת אימון, GPU מאומת או שינוי משקולות.
- **מאגר Tanach.us מוכן מבחינת נתונים:** 46,426 דוגמאות; train ‏37,190; validation ‏4,774; test ‏4,462. המאמן אינו קורא את תוכן test. ה-artifact המאומת למסירה כולל train+validation בלבד.
- **21 רשומות שימור מקור מדויק אושרו ונמצאות ב-`human_approvals.jsonl`:** בבלי 5, תנ״ך 6, ירושלמי 4, רמב״ם 4, שולחן ערוך 2. כל 21 הן `exact_source_preservation` בלבד; אין בכך הרשאת אימון משקולות או אישור לשכתוב.
- **ריצת DictaLM הבטוחה #77** (ID ‏52383776010, commit ‏`12c40cc3cb8ee31399ed2ccc91e10ea2a7a7381c`) עדיין **בתהליך** בבדיקה האחרונה: בדיקות היחידה, בניית/הפעלת llama.cpp, הורדת מודל DictaLM quantized ו-Gimmel, בדיקת חמשת התחומים והשוואת baseline מול מקור מאושר הסתיימו בהצלחה. חמש חזרות מזווגות לשימור מקור עדיין רצות; ריצת multi-source, יצירת חבילת reviewer והצפנת מפתח עדיין לא התחילו. לכן אין עדיין חבילת blind, דירוגים אנושיים או scorecard מהריצה הזאת.
- **ריצה ישנה #75** (ID ‏52382526364) בוטלה אחרי שהשלימה חמש חזרות, אך לפני השלמת multi-source ובדיקת blind. ה-artifact ‏`dicta-two-round-memory-smoke` (ID ‏18085628762) עדיין קיים ואינו מסומן כ-expired. הוא מכיל תוצרי ביניים פנימיים; יש למחוק אותו דרך GitHub Actions לפני שיתוף המאגר/ה-artifacts. אין להסתמך על ריצה #75 כתוצאת blind.
- מסלול blind החדש הוגדר כך שחבילת המעריך אינה מכילה מיפוי זרועות או מסדי נתונים פנימיים. מפתח פרטי יעלה רק כ-ciphertext כאשר מוגדר Actions secret בשם `TORAH_BLIND_MAPPING_PASSPHRASE`; ללא הסוד המפתח הגולמי נמחק ולא ניתן יהיה לפענח דירוגים. יש לוודא שהסוד מוגדר לפני שמבקשים דירוגים.
- **איחוד בדיקות Public Domain אומת:** workflow ‏52384221989 הסתיים SUCCESS בשני jobs. נבדקו 44 מועמדי טקסט (41 תנ״ך ו-3 שולחן ערוך), 34,772 מקטעים ו-4,634,694 תווים. אלה בדיקות מטא־נתונים ותור עיון; `training_authorized_count=0` ולא נוצר dataset. נשמרו שני artifacts נפרדים לתוצאות המועמדים ולתור זכויות העיון.
- איחוד מעטפות CI הוריד את מספר ה-workflows מ-70 ל-60, תוך שמירת מטריצות התחומים וה-artifacts הנפרדים. תור כתיבות משותף מונע התנגשויות בין workflows שכותבים לענף המחקר.
- ענף המחקר הנוכחי: `torah-lab-stage-c`, HEAD ‏`7afed2dc8543cce690717702dbe76246fef7bc01`. PR #1 פתוח ולא מוזג. `main` נשאר ב-SHA ‏`bfb7827401f5cbdcad1e8818e56100ff68855a87`; לא בוצע שינוי בייצור.
- שערים: `project_training_run_authorized=false`, ‏`blind_quality_gate_passed=false`, ‏`gpu_training_ready=false`, ‏`training_started=false`, ‏`model_weights_changed=false`.

## הצעד הבא המחייב
1. להשלים את ריצה #77 ולבדוק את תוצאות חמש החזרות, multi-source, חבילת reviewer והאם מפתח המיפוי הוצפן ונשמר.
2. למחוק את artifact הישן ‏18085628762 לפני שיתוף תוצרים מהמאגר הציבורי.
3. לקבל דירוג עיוור של לפחות 20 זוגות מלאים ולחשב scorecard; מעבר מחייב שיפור ממוצע חיובי וגבול תחתון חיובי ב-bootstrap 95% CI.
4. להמשיך בבדיקת GPU/התאמת מודולי LoRA על מארח מתאים. גם מעבר איכות אינו פותח אימון ללא אישור פרויקט נפרד.
5. להשאיר את `main`, הייצור ומשקולות המודל ללא שינוי.

## תמונת מצב — עדכון ממוקד 28 בדצמבר 2026
- התקדמות כוללת משוערת: **43%** — ללא שינוי; עדיין לא בוצע אימון אמיתי ולא הוכח שיפור איכות עיוור.
- מיקוד פעיל: העברת מאגר Tanach.us הראשון דרך כל בדיקות ההכשרה, בלי לפתוח מחקר מקורות כללי.
- מאגר SFT נבנה ואומת ב-CI: 46,426 דוגמאות; train ‏37,190; validation ‏4,774; test ‏4,462 (הטקסט של test לא הועלה כארטיפקט).
- אימות provenance וגיבובי train/validation עברו; המאמן עבר preflight ואינו קורא את תוכן test.
- בדיקת תוכנת האימון עברה ב-CI ‏(run 52380499716): תאימות TRL/Transformers/PEFT/Datasets, metadata של DictaLM, tokenizer ותבנית שיחה, ויצירת SFTTrainer זעיר עם הקפאת מודל הבסיס. GPU עדיין אינו זמין ב-runner.
- סביבת Dell Latitude E7470 אינה מתאימה לאימון CUDA; נדרש מארח GPU מרוחק עם לפחות 8 GiB VRAM פנויים.
- `project_training_run_authorized=false`, ‏`blind_quality_gate_passed=false`, ‏`training_started=false`, ‏`model_weights_changed=false`.
- ענף פעיל: **torah-lab-stage-c**; PR #1 פתוח ולא מוזג; `main` וסביבת הייצור לא שונו.
- הסעיפים ההיסטוריים בהמשך מתעדים את המחקר הקודם; תמונת המצב המחייבת היא העדכון הזה והנספח המפורט בסוף הדוח.


## הישג חדש מאומת — Tanach.us
- נבדקה הודעת המפרסם המקורית.
- התקבל אישור כתוב לשימוש בטקסט המקראי כנתוני SFT/LoRA, לעדכון משקולות ולהפצה/שימוש מסחרי במודל, תחת אותו ייחוס.
- ההרשאה מוגבלת לקובץ UXLC הרשמי: גרסה 2.6, build 27.7, גיבוב SHA-256 מתועד.
- אינדקס מדויק: 39 ספרים, 929 פרקים, 23,213 פסוקים.
- 10 בדיקות יחידה ייעודיות עברו ב־GitHub Actions run 52356740011.
- נוצר דוח Artifact 18075132676.
- האימות מאשר זכויות בעלים בלבד. הרשאת הרצת אימון בפרויקט עדיין false.

## סטטוס לפי שלבים
| תחום | מצב נוכחי | מה נדרש להשלמה |
|---|---|---|
| זכויות Tanach.us | אישור מפרסם מאומת עבור UXLC הישיר | אין להרחיב לגרסאות Sefaria ישנות או לקובצי אתר/גופנים |
| מקורות נוספים | כמה מקורות עברו שלבי בדיקה; רבים עדיין pending | אישור מפורש ומתועד לכל מקור ומהדורה |
| תוסף שליפה | CI עבר; צילום מסך מקומי מאשר ששני הפאנלים נטענים | בדיקת חיפוש, תצוגה והעתקה end-to-end |
| חומרי אימון | לא נוצר dataset במסלול החדש | אישורי אימון נפרדים והפרדת train/validation/test |
| איכות עיוורת | לא הוכח מעבר שער | לפחות 20 מקורות מזווגים, דירוג עיוור ושיפור עם רווח סמך חיובי |
| אימון משקולות | לא הופעל | אישור פרויקט מפורש, שער איכות פתוח ובדיקת סביבת אימון |

## חסמים מרכזיים
1. נראות שני הפאנלים אומתה בצילום מסך מקומי; עדיין נדרשת בדיקת שימוש מקצה לקצה בחיפוש פסוק/מקור, הצגה והעתקה.
2. הרשאות המקורות האחרים אינן נובעות מאישור Tanach.us; יש להמשיך לבדוק כל מקור בנפרד.
3. שער האיכות העיוור לא הוכח כעובר.
4. אישור הפרויקט להרצת אימון נשאר false. אין ליצור dataset, להפעיל SFT/LoRA או לשנות משקולות בשלב זה.

## הצעד הבא
1. להשלים בדיקת שימוש מקצה לקצה: בראשית א:א, שולחן ערוך אורח חיים קי״ז:ד׳, העתקה מדויקת ואימות שהמסמך לא השתנה.
2. להמשיך לסגור הרשאות עבור מקורות נוספים בעלי זכויות מתאימות.
3. להותיר את אימון המשקולות סגור עד לקבלת הרשאה נפרדת ומעבר שערי האיכות.

## גבולות
- לא לשנות main.
- לא למזג PR #1.
- לא לשנות ייצור.
- לא ליצור dataset או להריץ אימון ללא אישור מפורש נפרד.


## עדכון ממוקד — רישום הרשאת Tanach.us לפי קובצי מקור
- נבנה רישום נפרד ל־39 קובצי הספר XML הלא־מסומנים ב־UXLC 2.6 build 27.7.
- לכל קובץ נשמרים SHA-256 עצמאי, גודל, מספר פרקים ופסוקים, ומזהה מענק הרשאה משותף.
- מניין 39 הוא מספר קובצי XML באינדקס, ולא מניין כ״ד ספרי התנ״ך.
- אימות מקומי מול הארטיפקט המלא עבר: 5/5 בדיקות, 39 קובצי XML, 929 פרקים ו־23,213 פסוקים; קובץ הרישום הדחוס והסיכום הושוו byte-for-byte לתוצרים שנבנו מחדש.
- חמשת קובצי DH נשארו מוחרגים; גרסאות Sefaria היסטוריות לא נכללו.
- נוספו builder דחוס, בדיקות, workflow ייעודי, רישום JSONL דחוס, סיכום ומסמך תיעוד.
- זהו רישום הרשאת בעל זכויות, לא dataset ולא אישור פרויקט. אישור הרצת הפרויקט, מעבר שער האיכות, זכאות ליצירת dataset, יצירת dataset, אימון ושינוי משקולות נשארים false.
- אומדן ההתקדמות נשאר **43%** עד להצלחת CI, חיבור לשער ההרשאות/הכנת האימון והוכחת איכות עיוורת.


## אימות CI סופי — רישום זכויות Tanach.us
- [Workflow run 52362191778](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52362191778) — SUCCESS.
- אומתו 39 יחידות XML ייחודיות, 929 פרקים ו־23,213 פסוקים מול הארטיפקט הרשמי; 5 קובצי DH נשארו מוחרגים.
- חמש בדיקות יחידה עברו; גם ההשוואה בין קובץ gzip שבענף לתוצר שנבנה מחדש עברה.
- Artifact [18079345019](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52362191778/artifacts/18079345019).
- הרשאת המפרסם מאומתת עבור UXLC הישיר בלבד. אישור הרצת הפרויקט, שער העיוור, זכאות ליצירת dataset, יצירת dataset, אימון ושינוי משקולות נשארים false.
- התקדמות כללית נשארת **43%**; אין עדיין הוכחת איכות עיוורת או בדיקת שליפה מלאה בקובץ העורך המקורי.


## מאגר נתוני האימון הראשון — Tanach.us UXLC 2.6 build 27.7 (28.12.2026)
- נוצר מאגר מוכן ל-SFT, מתוך קובץ המקור הרשמי הישיר בלבד, בהתאם לאישור המפרסם ולהוראת המשתמש להכנת מאגר.
- 39 קובצי XML; 929 פרקים; 23,213 פסוקים; 1,111 פסוקים עם רכיבי כתיב/קרי.
- 46,426 דוגמאות — שתי שאלות מראה מקום לכל פסוק, בעברית ובאנגלית, עם XML המקור המדויק כהשלמה.
- חלוקה לפי קבוצות פרקים ואיחוד קבוצות עם יעד XML זהה: train 37,190; validation 4,774; test 4,462. אין חפיפת קבוצות או יעדי XML זהים בין מחיצות.
- CI [52366804501](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52366804501) — SUCCESS; הרשאת מפרסם 10 בדיקות, builder 5, trainer preflight 13; sentence lab 257 בדיקות Python ו-Node עברו.
- Artifact train+validation [18079108150](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52366804501/artifacts/18079108150). אימות מקומי של קובץ המסירה אישר התאמת SHA-256 של train ו-validation למניפסט ואת ייחוס Tanach.us המדויק.
- Preflight: sft_training_preflight_passed; test לא נטען ולא נקרא על ידי המאמן.
- עדיין false: אישור הרצת הפרויקט, מעבר שער האיכות העיוור, תחילת אימון ושינוי משקולות. לא הופעל SFT/LoRA.

### הפרדת מבחן — תיקון נדרש
ההרצה הראשונה פרסמה artifact נפרד של test (ID 18079962632). מאחר שהמאגר ציבורי, artifact נפרד אינו פרטיות; כל קורא המאגר יכול להורידו. ההרצה הבאה לא תעלה את טקסט test. את artifact שכבר נוצר יש למחוק ידנית לפני שימוש במבחן כעיוור; לא זמינה בשיחה פעולת GitHub למחיקת Actions artifact. לפני blind evaluation יש לייצר split חדש עם seed שאינו מפורסם ולהחזיק את test בסביבה פרטית. החלוקה הנוכחית עדיין מונעת זליגת קבוצות/יעדי XML לתוך train/validation.

## מסלול הרשאות מקביל — עדכון 28.12.2026
- Sefaria מסרה שיש לבדוק כל גרסה ומהדורה בנפרד ולפנות לבעל הזכויות. אין בכך אישור ספציפי ל-SFT/LoRA או למשקולות עבור Guggenheimer; ארבעת קטעי הירושלמי נשארים pending.
- De Gruyter עדיין לא השיבה מהותית; חלון הזמינות המצומצם מסתיים ב-2.1.2027.
- שתי רשומות NLI נוספות של בבלי סומנו PD unrestricted, אך הן משולבות מפרשים ושנת העותק/שער/הפרדת השכבות לא אומתו. הן pending בלבד, ללא תמלול או אישור אימון.
- הרשאת Tanach.us היא עדיין הרשאת האימון המפורשת היחידה שאומתה.

## מצב כללי
- אומדן כללי: **43%** — ללא שינוי.
- אין הוכחת שיפור איכות; אין אימון משקולות. השלב הבא: סביבת מבחן פרטית וערכת blind חדשה, ואז baseline מול מסלול השליפה/הזיכרון תחת שערי האיכות הקיימים.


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


## עדכון ממוקד: המאגר הראשון עבר בנייה, provenance וקדם־בדיקת מאמן — 28.12.2026

### תוצאה מאומתת
- ריצת [Build authorized Tanach.us SFT dataset and preflight — 52377879959](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52377879959) הסתיימה **SUCCESS**.
- נבנו 46,426 דוגמאות מתוך 23,213 פסוקים ב-39 קובצי XML, 929 פרקים; לכל פסוק דוגמת מראה מקום בעברית ודוגמת מראה מקום באנגלית, וההשלמה היא XML המקור המדויק.
- חלוקה: train ‏37,190; validation ‏4,774; test ‏4,462. קבוצות המקור ויעדי XML זהים אינם חופפים בין המחיצות.
- המאמן בדק את train ו-validation בלבד. קובץ test נבדק לנוכחות/גודל דרך ה-workflow, אך תוכנו לא נקרא על ידי המאמן ולא נמסר בארטיפקט.
- 41,964 רשומות provenance של train+validation הוצלבו מול דוגמאות המאגר. לכל רשומה אומתו מקור האוסף, הרשאת המפרסם, אישור הכנת המאגר, ייחוס, מראה מקום וגיבוב פסוק XML. גיבובי הקבצים הגולמיים תואמים למניפסט.
- פלט ה-preflight: `sft_training_preflight_passed`; בדיקות זכויות, builder, המאמן ואימות ה-workflow עברו.
- ארטיפקט מסירה train+validation בלבד: [18082804757](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52377879959/artifacts/18082804757), גודל 3,737,694 bytes, digest ‏`sha256:da1b95e99da64e12b015cd9d624dbcafe282cd4eab332fa74bd07c09b4188e98`, בתוקף עד 28.3.2027.
- בדיקות מעבדת המשפט התורני: [run 52377880037](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52377880037) — SUCCESS.

### בדיקת סביבת האימון — חסם שנמצא
- נוסף workflow לבדיקת חבילות, API, תצורת מודל ו-tokenizer: [run 52378430635](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52378430635).
- התקנת PyTorch CPU וחבילות האימון הושלמה; `pip check` דיווח שאין דרישות שבורות. הגרסאות שהותקנו כללו Transformers ‏5.27.1, TRL ‏1.20.0, PEFT ‏0.22.0, Datasets ‏5.2.0 ו-Accelerate ‏1.16.0.
- בדיקת חתימת API נכשלה לפני בדיקת revision/tokenizer של DictaLM: ‏`trl_SFTConfig_missing_parameters:warmup_ratio`. המאמן עדיין שולח `warmup_ratio`, אך ממשק `SFTConfig` בגרסה המותקנת אינו מציג פרמטר זה.
- לכן ה-smoke test של Trainer זעיר ובדיקת metadata של מודל DictaLM לא הגיעו לביצוע בריצה זו. אין לטעון שתאימות הספריות או tokenizer של DictaLM אומתו.
- הפעולה הבאה: להתאים את הגדרת ה-warmup לממשק הנתמך בפועל על ידי הגרסה הנעולה, להוסיף בדיקת יחידה, ולהריץ שוב את workflow הסביבה. אין להסתפק בהסרת בדיקת התאימות.

### שערים שעדיין סגורים
- `project_training_run_authorized=false` — הכנת המאגר אינה אישור להרצת אימון.
- `blind_quality_gate_passed=false` — טרם קיימת השוואה עיוורת חיובית של לפחות 20 מקורות מזווגים עם גבול תחתון חיובי לרווח סמך 95%.
- `training_started=false`; ‏`model_weights_changed=false`.
- בדיקת האיכות העיוורת הקיימת הקודמת כללה שני מקורות בלבד והראתה תוצאה שלילית במדד המשולב; אין להשתמש בה כאישור.
- מחשב היעד Dell Latitude E7470: ‏i5-6300U, ‏7.89 GiB RAM ו-Intel HD Graphics 520 ללא NVIDIA/CUDA. הוא מתאים להכנת נתונים ולבדיקות קוד בלבד. אימון LoRA בפועל מחייב סביבת GPU מתאימה עם לפחות 8 GiB VRAM פנויים.
- האומדן הכולל נשאר **43%**. מאגר הנתונים הראשון מוכן ומאומת; סביבת תוכנה עדיין דורשת תיקון, ושער איכות, אישור הרצת פרויקט ו-GPU טרם הושלמו.

### מצב Git
- ענף מחקר: `torah-lab-stage-c`.
- ראש הענף בזמן עדכון זה: `45a10a5606e0b6becca962ccb384eff64f5ef3e7` (לפני commit המסמכים הנוכחי).
- `main`: ‏`bfb7827401f5cbdcad1e8818e56100ff68855a87`; לא השתנה.
- PR #1 נשאר OPEN ולא מוזג. אין שינוי בייצור.


## תיקון תאימות TRL warmup — 28 בדצמבר 2026
- נבדקה חתימת `SFTConfig` של TRL 1.20.0 מול התיעוד לגרסה זו: השדה הנתמך הוא `warmup_steps`, לא `warmup_ratio`.
- בגרסת Transformers הנעולה, ערך `warmup_steps` מסוג float בתחום `[0,1)` מתפרש כיחס מתוך כלל צעדי האימון. לכן `warmup_steps=0.05` משמר את warmup של 5% שתוכנן; אין כאן שינוי בהיפר־פרמטר עצמו.
- המאמן, בדיקת API וה-smoke test הקטן עודכנו לשדה הנתמך. בדיקת היחידה מוודאת שהחוזה דורש `warmup_steps` ולא `warmup_ratio`; ה-smoke מאמת גם שהערך נשאר 0.05.
- השינוי מחכה לאימות CI. אין לסמן את סביבת התוכנה כמוכנה עד שהתקנת החבילות, בדיקת חתימת API, בדיקת metadata/tokenizer ויצירת SFTTrainer זעיר יעברו.
- לא בוצע אימון, לא נטענו משקולות DictaLM ולא השתנו משקולות. שער איכות עיוור ואישור הרצת הפרויקט נותרים סגורים.


## תוצאת CI מאומתת — מעבר שער סביבת התוכנה (28.12.2026)
- [DictaLM training software and model metadata preflight — run 52380499716](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52380499716) הסתיים SUCCESS.
- התקנת החבילות ו-`pip check` עברו. גרסאות: PyTorch ‏2.16.0+cpu, Transformers ‏5.27.1, Datasets ‏5.2.0, PEFT ‏0.22.0, TRL ‏1.20.0, Accelerate ‏1.16.0, Safetensors ‏0.8.0, Hugging Face Hub ‏2.8.0.
- נבדק snapshot קבוע של DictaLM: revision `5add44d6941d6ffb9eb6cc6b516f9fb4fd472494`; model type ‏`qwen3`; tokenizer class ‏`Qwen2Tokenizer`; chat-template SHA-256 ‏`00d3026f698ff7f844f9b489b1491b5423ed872b2e5bd7e68b0596c53f7ed784`.
- ה-smoke test יצר בהצלחה `SFTConfig`, ‏`LoraConfig` ו-`SFTTrainer` על מודל GPT-2 זעיר אקראי; אומת שכל הפרמטרים trainable הם LoRA בלבד והמודל הבסיסי קפוא.
- warmup אומת כ-`warmup_steps=0.05` (5% מכלל הצעדים). לא נקרא `trainer.train()`, לא נטענו משקולות DictaLM, ולא השתנו משקולות.
- ארטיפקט דוח+נעילת חבילות: [18086405629](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52380499716/artifacts/18086405629), ‏2,272 bytes, digest ‏`sha256:79098df340e1d53c2e2161c7f391878cb3f2e8a246515932d79443dbd9506f57`.
- תוצאת שער: `software_environment_ready=true`; ‏`gpu_training_ready=false`; ‏`training_started=false`; ‏`model_weights_changed=false`.
- משמעות ההצלחה: ממשק הספריות והגדרות המאמן מתאימים במבחן זעיר. היא אינה מוכיחה עדיין שהמודל האמיתי וה-GPU מוכנים לאימון מלא; בפרט, התאמת שמות מודולי LoRA למבנה המשקולות בפועל תידרש בבדיקת מארח GPU לפני האימון.

## הצלבה משולבת לאחר תיקון TRL — 28 בדצמבר 2026
- מאגר Tanach.us נבנה ונבדק מחדש ב-run 52381144557 — SUCCESS.
- שוב אומתו 46,426 דוגמאות: train 37,190, validation 4,774, test 4,462; המאמן עבר sft_training_preflight_passed, לא קרא את test, ולא פתח את הרשאת ההרצה.
- artifact עדכני train+validation בלבד: 18084434133, ‏3,737,694 bytes, digest ‏sha256:9fcd11c831b7d4394d6f2c2e877e21f84502e1353e81f5564753f2e376af2573.
- בדיקות מעבדת המשפט עברו ב-run 52381144612 — SUCCESS.
- בדיקת סביבת DictaLM חזרה ועברה ב-run 52381144699 — SUCCESS; אותו revision קבוע, tokenizer ותבנית שיחה, וה-smoke test יצר SFTTrainer זעיר עם LoRA בלבד.
- הוספנו שלב בדיקה נוסף: יצירת שלד מודל Qwen3 על meta device מתוך config בלבד, בלי משקולות, לאימות שקיימים שמות היעד של LoRA. השלב נבדק כעת ב-run 52381466079; טרם נספר כהצלחה.
- ה-GPU עדיין לא מוכן: CI runner הוא CPU, ומחשב E7470 אינו CUDA-capable. שער איכות עיוור ואישור הרצת הפרויקט נשארים סגורים; לא התחיל אימון.

## אימות ארכיטקטורת Qwen3 ויעדי LoRA — 28 בדצמבר 2026
- [DictaLM software and architecture preflight — run 52381466079](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52381466079) הסתיים SUCCESS.
- מתוך revision הקבוע 5add44d6941d6ffb9eb6cc6b516f9fb4fd472494 נבנה שלד Qwen3 ב-meta device בלבד, מתוך config; לא נטענו משקולות.
- כל שבעת יעדי LoRA שנקבעו במאמן נמצאו בשלד: q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj — 28 מופעים לכל אחד.
- אומת שכל פרמטרי השלד נשארו על meta device; אין הקצאת משקולות מודל אמיתיות.
- יחד עם בדיקת ה-SFTTrainer הזעיר, יש כעת ראיה לתאימות API ולשמות היעד של הארכיטקטורה. זו אינה בדיקת טעינת checkpoint אמיתי או אימון על GPU.
- artifact: [18086541547](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52381466079/artifacts/18086541547), digest sha256:ef5d17c9532c080aa0eabbcef01a0d104c337c24a3feb7b8f78f85e094334ea0.
- מצב: software_environment_ready=true; gpu_training_ready=false; training_started=false; model_weights_changed=false.
- השלב הבא: בדיקת מארח CUDA אמיתי עם לפחות 8 GiB VRAM פנויים; לאחר מכן, בנפרד, השלמת שער blind של 20 מקורות ואישור מפורש להרצת הפרויקט. אין לפתוח שערים אוטומטית.


## ייעול CI — איחוד workflows כפולים, 28 בדצמבר 2026
- בענף המחקר אוחדו חמשת workflows של ביקורת Public Domain של NLI למטריצה אחת: בדיקת יחידה משותפת פעם אחת, ולאחריה חמש עבודות תחום עצמאיות.
- חמשת workflows הנפרדים של Sefaria הוסרו; מטריצת Sefaria הקיימת שודרגה, כך שבדיקת היחידה המשותפת רצה פעם אחת במקום חמש, וחמש בדיקות המקור נשארו עצמאיות.
- נוספו שערי אימות שמוודאים שכל תוצאת Sefaria שייכת לתחום הנכון ונשארת ללא הרשאת אימון וללא ייבוא ל-dataset.
- נשמרו שמות הארטיפקטים לפי תחום והארטיפקט המאוחד של Sefaria נשאר באותו שם.
- מבנית: 10 workflows נפרדים הוסרו, workflow מטריציוני אחד נוסף, ו-workflow מטריציוני קיים שודרג. בסיס של 70 workflows הופך ל-61.
- דוח מפורט: lab/sentence_learning/CI_WORKFLOW_CONSOLIDATION_2026-12-28.md.
- בדיקת YAML מקומית עברה. יש לאמת את תוצאות GitHub Actions שהופעלו מה-commit; אין לסמן את בדיקות CI החדשות כמאומתות לפני שהן מסתיימות.
- אין שינוי במדד התקדמות המוצר: איחוד CI אינו הוכחת איכות תורנית או אימון. שערי זכויות, blind quality ו-project training authorization נשארים סגורים עד להוכחה ואישור נפרד.
- main לא שונה; PR #1 נשאר פתוח ולא מוזג.


## אופטימיזציית CI — תור כתיבות משותף, 28 בדצמבר 2026
- שלושת workflows הכותבים לענף המחקר משתמשים בקבוצת concurrency משותפת `research-branch-writes-${{ github.ref }}` וב-`queue: max` (עד 100 ממתינות).
- בוטל מצב שבו build-source-approval-queue היה יכול לבטל ריצה פעילה; record-source-review-approvals אוחד לאותו תור.
- sync-pending-pd-text-corpus הוגדר להפעלה ידנית בלבד, דורש source_run_id מפורש ואינו משתמש עוד ב-run ID קבוע.
- דוח מפורט: lab/sentence_learning/CI_WORKFLOW_CONSOLIDATION_2026-12-28.md.
- בדיקות CI של שינויי ה-workflow נדרשות לפני סימון הצלחה; יש לבדוק שאין התנגשויות commit ושלא נוצרו כתיבות לא צפויות.
- main לא שונה; PR #1 פתוח ולא מוזג. לא בוצע אימון או שינוי משקולות.


## עדכון מצב מאומת — ביטול ריצת blind ישנה והפעלת מסלול בטוח (28.12.2026, 22:56 שעון ישראל)

### ריצות GitHub Actions
- ריצה ישנה #75, מזהה 52382526364, בוטלה אוטומטית לאחר שהוכנס לענף מנגנון ביטול ריצות ישנות בעת הפעלת מסלול בטוח.
- עד הביטול הושלמו בהצלחה: בדיקות מעבדת המשפט, בניית שרת llama.cpp, הורדת DictaLM quantized, הפעלת DictaLM, טעינת Gimmel, בדיקת חמישה תחומים, השוואת Berakhot בסיס/זיכרון, חמש חזרות, שחזור תוצר קודם ובדיקת 21 אישורי העתקה מדויקת.
- שלב הרצת ההשוואה הרב־מקורית נעצר ולא הושלם. שלבי הכנת חבילת blind והעלאת מפתח הפענוח דולגו; אין תוצאת blind ואין שער איכות שעבר.
- למרות הביטול, שלב Upload שרץ תמיד העלה ארטיפקט מה-workflow הישן: `dicta-two-round-memory-smoke`, מזהה 18085628762. הוא נוצר לפני ביטול ה-job הסופי וכולל תוצרי ביניים פנימיים. יש למחוק אותו ידנית ב-GitHub Actions לפני שיתוף קבצים מהמאגר הציבורי. אין בפעולות GitHub המחוברות כאן פעולת מחיקת Actions artifact.
- ריצה #76 (52383417723) בוטלה לפני שהתחילה. ריצה בטוחה חדשה #77 (52383776010) הופעלה מה-commit 12c40cc3cb8ee31399ed2ccc91e10ea2a7a7381c; בבדיקה האחרונה היא הייתה ב-setup/restore cache. ה-workflow המעודכן מעלה את חבילת ה-reviewer ללא מיפוי זרועות, מצפין את מפתח המיפוי רק אם קיים secret בשם `TORAH_BLIND_MAPPING_PASSPHRASE`, ואינו מעלה את דוח multi-source או את מסדי הנתונים שלו.
- בנפרד, workflow אימות 21 אישורי המקור המדויק הסתיים SUCCESS (52383700377); בניית תור המקורות pending עדיין הייתה בתהליך (52383700290).

### השפעה על מדדי ההתקדמות
- אין שינוי באומדן הכללי: **43%**. הצלחת smoke של מודל וזיכרון אינה אימון משקולות ואינה הוכחת שיפור עיוור.
- בדיקת סביבת התוכנה והארכיטקטורה של DictaLM נשארה מאומתת (52381466079); היא נעשתה ללא טעינת משקולות DictaLM וללא GPU.
- GPU CUDA עם לפחות 8 GiB VRAM פנויים טרם אומת. ניסיון ההפעלה הישירה של Hugging Face Job לא יצר משימה, ולכן אין לייחס לו אימון או בדיקת checkpoint.
- `project_training_run_authorized=false`, `blind_quality_gate_passed=false`, `gpu_training_ready=false`, `training_started=false`, `model_weights_changed=false`.
- ענף מחקר בלבד: `torah-lab-stage-c`; PR #1 נשאר פתוח ולא מוזג; `main` נשאר ב-SHA `bfb7827401f5cbdcad1e8818e56100ff68855a87`.

### הצעד הבא
1. למחוק ידנית את artifact ‏18085628762 מהריצה הישנה #75.
2. לתת לריצה הבטוחה #77 להשלים את בדיקת 21 המקורות ולבחון את חבילת ה-blind שנוצרה; רק חבילת reviewer בלי מיפוי נמסרת למעריך.
3. לקבל דירוג אנושי עיוור של לפחות 20 זוגות ולחשב scorecard; לא להכריז על שיפור לפני שיפור חיובי וגבול תחתון חיובי ב-bootstrap 95% CI.
4. להמשיך להשאיר אימון LoRA אמיתי נעול עד לשער האיכות ולאישור נפרד להרצת הפרויקט. בדיקת GPU/טעינת checkpoint אמיתי היא משימה נפרדת ולא הושלמה.


## איחוד CI נוסף — Public Domain candidate + rights review, 28 בדצמבר 2026
- public-domain-training-candidates אוחד לתוך public-domain-rights-review-queue כשני jobs עצמאיים במקביל.
- בדיקת test_validate_public_domain_training_candidates.py רצה פעם אחת; הוסרה מה-job של זכויות.
- נשמרו שני הארטיפקטים הנפרדים: public-domain-text-candidate-preflight ו-public-domain-training-rights-review.
- מספר workflows ירד מ-61 ל-60; כל בדיקות התחום, היקף הנתונים והשערים נשמרו.
- דוח: lab/sentence_learning/CI_WORKFLOW_CONSOLIDATION_2026-12-28.md.
- ממתינים לאימות CI של ה-workflow המאוחד לפני סימון הצלחה.
