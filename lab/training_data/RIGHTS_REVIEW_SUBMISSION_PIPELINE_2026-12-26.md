# צינור הגשת החלטות זכויות לאימון — 26 בדצמבר 2026

## מה נוסף

השלב הזה מחזק את מסלול בדיקת הזכויות לפני כל הכנת SFT. כל השינויים נשמרו בענף `torah-lab-stage-c`.

1. `validate_training_rights_decisions.py` — וולידטור fail-closed שמצליב כל החלטה מול תור 16 המקורות לפי מזהה, SHA-256, תחום, מראה מקום ורישיון. הוא מחשב מחדש את גיבוב נוסח המקור ומזהה שינוי בקובץ התור.
2. `test_validate_training_rights_decisions.py` — 12 בדיקות יחידה: התאמה למקור, מקור לא מוכר, כפילות החלטות, גיבוב חסר/שגוי, סוגי רישיון, תחום שיפוט, תנאי ShareAlike, הרשאה מסחרית ותוכנית הפצה, ופעולה בטוחה כאשר אין קובץ החלטות.
3. `training-rights-review.html` — טופס מחודש שמבקש אסמכתת HTTPS וגיבוב שלה, בסיס זכות, גרסת רישיון או תחום שיפוט, שימוש מסחרי, אופן הפצת המודל, תוכנית ייחוס, תנאי ShareAlike, פרטי בודק והצהרת סמכות.
4. `.github/workflows/torah-training-rights-gate.yml` — מריץ את הוולידטור, שומר על preflight מול train/validation בלבד, ומפיק חבילת בדיקה מרוכזת להורדה. נשמר גם שם ה-Artifact הישן לתאימות.

## גבול הרשאות חשוב

החלטה בטופס אינה נקראת `approved_for_training`. היא יכולה להיות לכל היותר `approved_for_independent_review` — מוכנה לביקורת זכויות נפרדת. גם אחרי שכל השדות תקינים, הוולידטור משאיר:

- `training_authorized_records = 0`
- `training_started = false`
- `model_weights_changed = false`

הוולידטור בודק מבנה, עקביות וגיבובים; הוא **אינו** בודק בעצמו את אמיתות האסמכתה, אינו קובע מסקנה משפטית ואינו מעניק זכויות. נדרשת ביקורת עצמאית של האסמכתה לפני כל החלטה נוספת.

## אימות בפועל

GitHub Actions: [run 52010121365](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52010121365) — `completed / success`.

תוצאות:
- 6 בדיקות שער זכויות עברו.
- 12 בדיקות וולידטור ההחלטות עברו.
- 7 בדיקות מתאם SFT עברו.
- יצירת תור הזכויות, אימות חבילת החלטות ריקה, הורדת Artifact train/validation בלבד, preflight מול הקורפוס האמיתי והעלאת Artifacts עברו.
- בדיקת תחביר JavaScript בטופס באמצעות `node --check` עברה.

Artifact חדש: [torah-training-rights-review-package — #17935892858](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52010121365/artifacts/17935892858). החבילה כוללת את טופס הבדיקה, תור 16 המקורות, סיכום תור, דוח החלטות, סטטוס החלטות ודוח preflight. Artifact preflight הישן נשמר בנפרד לצורך תאימות.

## מצב המספרים לאחר הריצה

| מדד | תוצאה |
|---|---:|
| רשומות בתור בדיקת זכויות | 16 |
| תנ״ך / בבלי / ירושלמי / שולחן ערוך | 6 / 4 / 4 / 2 |
| CC BY-SA / CC BY / Public Domain | 10 / 4 / 2 |
| התאמות מדויקות ל-train/validation | 14 |
| התאמות שעדיין ממתינות להרשאה נפרדת | 14 |
| מקורות שאינם נמצאים ב-train/validation | 2 |
| חבילות החלטה שהוגשו בהרצה זו | 0 |
| דוגמאות כשירות ל-SFT | 0 |

הקבצים שנקראו ב-preflight היו train (101,539 רשומות) ו-validation (12,480) בלבד. מחיצת blind test, שאלות המבחן ומפתח התשובות לא נקראו. לא נוצר dataset ל-SFT.

## הפעלה בהמשך

1. להוריד את חבילת ה-Artifact ולפתוח את `training-rights-review.html`.
2. לטעון לטופס את `training_rights_review_queue.jsonl`.
3. למלא החלטות רק על בסיס אסמכתאות ממשיות, מדויקות ומתאימות למקור המסוים.
4. לייצא את `training_rights_decisions.jsonl` ולהוסיף אותו לענף המחקר בנתיב `lab/training_data/training_rights_decisions.jsonl`. שינוי הקובץ מפעיל את שער הזכויות.
5. כל רשומה שתעמוד בבדיקת המבנה תסומן רק כמוכנה לביקורת זכויות עצמאית. עד לאחר ביקורת ואישור נפרד, אין להשתמש בה לאימון.

אחרי שייווצרו הרשאות תקפות, יהיה צורך להרחיב את הקורפוס לפחות ל-50 דוגמאות, 20 קבוצות מקור ולפחות 3 קבוצות בכל אחד מארבעת התחומים; לאחר מכן יידרש עדיין שער איכות עיוור נפרד וחיובי לפני fine-tuning.

## מצב ענף ומוצר

- ענף: `torah-lab-stage-c`.
- PR #1 נשאר פתוח ולא מוזג.
- `main` והעורך הפעיל לא שונו.
- לא בוצע fine-tuning ולא שונו משקולות.

## החרגת שני מקורות לפי בקשת המשתמש — תור פעיל של 14

הבונה מסנן כעת את שתי הרשומות שבחר המשתמש שלא לכלול במחזור SFT זה לפני יצירת תור בדיקת הזכויות. לכן הטופס מציג 14 מקורות בלבד. קובץ audit נפרד שומר את שתי הרשומות ואת גיבובי המקור שלהן; קובצי המקור המקוריים לא שונו.

אימות: [run 52012000773](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52012000773) הצליח. תור בדיקה 14, audit exclusions 2, 14 התאמות מדויקות בקורפוס, 14 ממתינות להרשאה נפרדת, 0 אי-התאמות פעילות ו-0 דוגמאות כשירות. אין אימון או שינוי משקולות.

## הפרדת מסלול Public Domain מהרשאת בעל זכויות — 27 בדצמבר 2026

נמצא שהוולידטור דרש עדכון מפורש מבעל הזכויות גם במקור המסומן Public Domain. זה אינו תנאי נכון למסלול שבו בסיס הזכות הוא נחלת הכלל, בכפוף לכך שהמהדורה המדויקת אכן PD בתחום השיפוט הרלוונטי ואין מגבלה נפרדת.

התיקון:
- במקורות Public Domain נדרש `rights_basis=public_domain_verified`, תחום שיפוט, אסמכתה חיצונית מדויקת ו-SHA-256, תיאור בסיס הזכות, ותיבות בדיקה מפורשות שהבסיס מכסה SFT/LoRA וגם עדכון משקולות.
- אין דרישה לתיבת אישור מבעל זכויות במסלול PD. אלה אינן הרשאות שנדרשות מבעל זכויות אם הזכות אינה קיימת; במקום זאת נדרשת ביקורת עצמאית של הבסיס המשפטי והראיות.
- CC-BY/CC-BY-SA ונתיבים אחרים שומרים את דרישות ההרשאה המפורשת הקיימות; NC ממשיך לדרוש הרשאה ישירה; ShareAlike נשאר תנאי נפרד.
- תוצאה מלאה נשארת `ready_for_independent_rights_review`. הוולידטור אינו מעניק הרשאת אימון, אינו קובע את אמיתות הראיה ואינו משנה משקולות.

### מסלול PD עצמאי — תור של 44 מועמדים
- נוסף `build_public_domain_training_rights_queue.py`, תור החלטות נפרד ו-workflow עצמאי.
- תוצאת CI: [52153802559](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52153802559) — success.
- Artifact: [public-domain-training-rights-review — 17993875923](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52153802559/artifacts/17993875923).
- התור מכיל 44 רשומות: 41 תנ״ך ו-3 שולחן ערוך, עם מזהה, גיבוב טקסט, מהדורה, מראה מקום, URL מקור ו-gibוב snapshot של מטא־נתוני המועמד. כל הרשומות pending.
- הבדיקות באותה הרצה: 7 בדיקות preflight, 6 בדיקות queue builder, 20 בדיקות rights validator; בנוסף בדיקת תחביר JavaScript לטופס באמצעות Node 22.
- אין עדיין ראיות זכויות חיצוניות שנבדקו, אין תחום שיפוט שהושלם, אין ביקורת עצמאית ואין הרשאת אימון. לא נוצר dataset ולא השתנו משקולות.

### מסמכי מימוש
- `lab/training_data/validate_training_rights_decisions.py` — מסלול PD לעומת מסלול הרשאת בעל זכויות.
- `lab/training_data/test_validate_training_rights_decisions.py` — בדיקות שמוודאות שאין דרישת permission checkbox ב-PD אך יש דרישת הערכת scope, ועדיין אין authorization אוטומטי.
- `lab/training_data/training-rights-review.html` — שדות מותנים לפי סוג הרישיון.
- `lab/training_data/build_public_domain_training_rights_queue.py` ו-`test_build_public_domain_training_rights_queue.py` — תור PD נפרד.
- `.github/workflows/public-domain-rights-review-queue.yml` — CI מבודד, כולל בדיקת תחביר טופס.
## ביקורת רשומות המקור המדויקות לשלושת מועמדי שולחן ערוך — 27 בדצמבר 2026

נוספה ביקורת חיצונית של רשומות NLI שאליהן מפנים שלושת הטקסטים המלאים. תיעוד מפורט: `lab/training_data/SHULCHAN_ARUCH_PD_EXACT_EDITION_AUDIT_2026-12-27.md`; sidecar: `lab/training_data/public_domain_exact_source_audit_2026-12-27.jsonl`.

- **חושן משפט למברג 1898:** Sefaria exact-version metadata מציג Public Domain, אך רשומת NLI של אותו מזהה מקור (`NNL_ALEPH990020977730205171`) מציגה "כפוף לזכויות יוצרים — אין רישיון שימוש". לכן המועמד חסום במסלול PD עד בירור הסתירה או החלפת מקור בסריקת PD חלופית ואימות נוסח. אין להתעלם מהסתירה בגלל תגית Sefaria.
- **אורח חיים מגיני ארץ למברג 1893:** רשומת NLI המקבילה `NNL_ALEPH990020840800205171` מסומנת PD unrestricted ומתארת כרך עם 25 מפרשים. שנת הדפוס המדויקת עדיין דורשת שער/קולופון; נדרשת הפרדת גוף הטקסט.
- **יורה דעה אשלי רברבי למברג 1888:** רשומת NLI המקבילה `NNL_ALEPH990020977650205171` מסומנת PD unrestricted ומזהה שולחן ערוך יורה דעה. שנת הדפוס והפרדת גוף הטקסט מהמפרשים עדיין pending.
- נמצאו רשומות NLI חלופיות לחושן משפט עם PD unrestricted, אך הן לא הוכחו כאותה מהדורת 1898. הן מסומנות כחלופות לבדיקה ולא כתחליף מאושר.

התור האוטומטי עודכן כך שסתירת זכויות מפורשת יוצרת חסימה, ושאר מועמדים שאינם מבוקרים ברשומת NLI מדויקת אינם נספרים כמוכנים לביקורת. CI [52155040449](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52155040449) עבר; Artifact [17993099951](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52155040449/artifacts/17993099951). מצב התור: 1 חסום, 2 pending מהדורה/שכבות, 41 טרם נבדקו ברשומה המדויקת; 0 הרשאות אימון ו-0 שינויי משקולות.
## הרחבת ביקורת המהדורה וכיסוי הטקסט — 27 בדצמבר 2026

- אורח חיים Maginei Eretz Lemberg 1893: שני קטלוגים חיצוניים תומכים בחלוקה לשני חלקים, סימנים 1–416 ו-417–697; טקסט הקורפוס מכסה 1–697 ללא חוסרים. הוכחת זהות סריקת NLI והפרדת 25 שכבות המפרשים עדיין pending.
- יורה דעה Ashlei Ravrevei Lemberg 1888: RSL מאשר חלק ב׳ (292+38 leaves, 20 commentaries) ומקשר ל-NLI system 2097765; NLI מציגה רשומות PD לשני החלקים. בטקסט הקיים חסר סימן 169; יש לאמת מול הסריקה.
- חושן משפט: ארבע רשומות NLI חלופיות PD unrestricted נשמרו, ורשומה non-commercial-only הוחרגה. הן אינן מחליפות את מועמד למברג 1898 ללא התאמת מהדורה ונוסח.
- התור וה־Artifact כוללים כעת את הראיות הביבליוגרפיות ואת נתוני הכיסוי/החוסר. CI [52156718045](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52156718045) עבר.
- תוצאות: 44 מועמדים; 1 blocked source rights conflict; 2 pending edition/layer; 41 unaudited at exact catalogue level; 2 eligible for preliminary independent review; 0 training authorized. No dataset/training/weight changes.