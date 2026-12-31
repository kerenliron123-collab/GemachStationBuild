# דוח המשך — קדם־בדיקת SFT ל־Tanach.us (Train/Validation בלבד)
תאריך: 31 בדצמבר 2026  
ענף: `torah-ws1-sft-format-20261231`  
מצב: **PASS מקומי מלא — שחזור והמרה דטרמיניסטיים; אימון מלא עדיין חסום.**

## מה הושלם
נוסף מסלול קבוע להמרת הקורפוס המאומת של Tanach.us לפורמט DictaLM `prompt/completion`, בלי לשנות את גוף ה־XML ובלי לקרוא או ליצור מחיצת test:
- `prepare_tanach_sft_train_validation.py` — המרה מהארטיפקט הקנוני.
- `validate_tanach_sft_train_validation.py` — מאמת Train/Validation בלבד, עם בדיקה מפורשת ש־test/blind/answer אינם קיימים.
- `test_tanach_sft_train_validation.py` — שש בדיקות של תקינות מבנה, גיבובים, XML, provenance, הפרדת קבוצות וחסימת test.
- `.github/workflows/prepare-tanach-sft-train-validation.yml` — תהליך שחזור והעלאת ארטיפקט Train/Validation בלבד.

## תוצאות אימות מקומיות על הקורפוס המלא
הקלט נלקח מהארטיפקט הקנוני של Tanach.us:
- Run: `52825568839`
- Artifact: `18271618763`
- SHA-256 לארטיפקט המקור: `9ef8f602e496361fcf955df17d32ef84ac3d7921bb01cdf3d948d24a6df3205a`

תוצאות:
| בדיקה | תוצאה |
|---|---:|
| Train | 38,444 |
| Validation | 6,630 |
| סך דוגמאות | 45,074 |
| פסוקים ייחודיים | 22,537 |
| רשומות provenance שאומתו | 45,074 |
| זוגות הפניה עברית/אנגלית | 22,537 |
| זוגות שפה עם פלט XML שונה | 0 |
| חפיפת קבוצות בין Train ל־Validation | 0 |
| כשלי SHA-256 / XML / schema | 0 |
| בדיקות יחידה | 6/6 עברו |

בוצעו שתי המרות נפרדות מתוך אותו ארטיפקט מקור. קובצי Train, Validation, provenance, attribution, manifest ו־conversion audit יצאו זהים byte-for-byte בשתי ההמרות. גיבובי Train ו־Validation זהים גם לאלה של המועמד הקודם:
- Train: `f4b0f8f3cc50e92185fbb37256c966f9fb983fa5d6d13a75f5ef74b0a2293559`
- Validation: `97116316fe8a507465463777f45f8160a2a04296215f8498979209000443d70c`

גיבוב provenance בגרסה הדטרמיניסטית הנוכחית:
`7ebb145b916ad507cbdad7744d69c8cc2d10105bf394e3aee04ce27dd39c3622`.

## תוצאת קדם־בדיקה
`PASS_TRAIN_VALIDATION_PREFLIGHT_ONLY`.

המאמת וידא:
- מבנה prompt/completion תקין למקטעי Train ו־Validation.
- כל שורת SFT תואמת לרשומת provenance שלה לפי שפה, מראה מקום, גיבוב XML ופיצול.
- שני מופעי השפה לכל פסוק מצביעים לאותו פלט.
- כל פלט XML ניתן לפענוח.
- כל קובצי המקור תואמים ל־SHA של המניפסט.
- אין `test.jsonl`, `blind.jsonl` או קובץ תשובות בתיקיית המועמד.

## GitHub Actions — מצב מדויק
נוצרה ריצת Actions ראשונה: `52955103977`. היא:
- עברה את שש בדיקות היחידה;
- הורידה בהצלחה את ארטיפקט המקור עם SHA תואם;
- המירה בהצלחה את כל 45,074 הדוגמאות;
- נעצרה במאמת עקב ספרת `3` חסרה בגיבוב המקור הקבוע בקוד המאמת.

הגיבוב תוקן בענף ל־`423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3`, וה־workflow שוחזר. **טרם התקבלה ריצת Actions חוזרת המאשרת את התיקון המרוחק**; PASS של המאמת והמרה המקומית על כל הנתונים מאומתים בפועל. אין לסמן CI מרוחק כ־PASS עד ריצה מוצלחת.

## גבולות
- לא נוצרה או נכללה מחיצת Test ציבורית.
- טקסט holdout/Blind ומפתח תשובות לא נקראו.
- לא הוסף חומר ממאגר Stage C או ממקורות שטרם קיבלו הרשאת אימון נפרדת.
- `project_training_run_authorized=false`, `blind_quality_gate_passed=false`, `training_started=false`, `model_weights_changed=false`.
- לא הופעל Trainer/optimizer, לא נוצר adapter/checkpoint, ולא שונו משקולות.
- `main` לא שונה; כל הקוד והדוחות נשארים בענף המחקר.

## הצעד הבא
להריץ מחדש את workflow המתוקן ולאמת את הארטיפקט שמעלה. לאחר מכן, בנפרד, יש להשלים מחיצת הערכה פרטית ושער איכות עיוור חיובי של 20 מקורות לפני כל ניסיון אימון. אין ליצור test מדומה כדי לעקוף את החסם.
