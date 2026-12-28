# הקשחת תוסף שליפת המקורות לקריאה בלבד — 28.12.2026

## מה נמצא
החבילה הקודמת כללה את `editor_feature_integration.js`, את `editor_runtime_integration.js` ואת ה-bootstrap הכללי. ה-runtime הכללי יצר מרכז עבודה עם כפתורים להפעלת הגהה, ניקוד, פיסוק, הכתבה, שמירה ונעילת מסמך. נוסף על כך, המניפסט הגדיר `world: MAIN`, כך שקוד התוסף רץ במרחב JavaScript המשותף לדף.

תיעוד Chrome קובע שברירת המחדל לתוכן של תוסף היא מרחב `ISOLATED`, שאינו נגיש לדף; שימוש ב-`MAIN` משתף את המרחב עם הדף ומאפשר לו להתערב בקוד התוסף. לכן שונתה החבילה לברירת המחדל המבודדת, והוסרו ממנה הרכיבים הכלליים.

## מה שונה בענף המחקר
- נוצר `browser_extension/approved_source_retrieval_bootstrap.js`: הוא מאתר רק את `#toolbar`, מוסיף מתחתיו מארח לפאנל הקריאה בלבד, ומאמת את רשומת המקור דרך `approved_source_retrieval.js`.
- חבילת ההתקנה כוללת כעת שלושה קובצי JavaScript בלבד: מנוע שליפה, נתוני המקור היחיד שאושר, ו-bootstrap ייעודי.
- הוסרו מהחבילה המופצת רכיבי אינטגרציה כלליים שמספקים פעולות עריכה.
- המניפסט אינו מגדיר `world: MAIN`; Chrome מפעיל את התוסף במרחב המבודד כברירת מחדל.
- נוספו בדיקות שמוודאות שאין כפתורי מרכז עבודה כללי, שאין חשיפת משתני התוסף לדף, שהעתקת הנוסח עובדת, שמראה מקום שגוי נדחה, ושגוף המסמך נשאר ללא שינוי.
- חוברת ההתקנה עודכנה בהתאם.

## גבולות הבדיקה
הבדיקות רצות על fixture מדומה שמכיל את מזהה סרגל הכלים `toolbar` ואת אזור העריכה. הן אינן בדיקה על קובץ העורך המקומי של המשתמש. לא שונתה אף שורה במאגר העורך המקורי. נדרשת עדיין בדיקה מקומית של המשתמש לאחר התקנת התוסף.

## זכויות ואימון
- המקור היחיד בפאנל: שולחן ערוך, אורח חיים קי״ז:ד׳, מהדורת מגיני ארץ, למברג תרנ״ג.
- תחום השימוש: שליפה מדויקת וקריאה בלבד; אין אישור לשכתוב, SFT/LoRA או עדכון משקולות.
- `trainingAuthorized=0`; `modelWeightsChanged=false`.
- `main`, סביבת הייצור והקוד הקנייני של העורך לא שונו.


## תוצאת CI סופית — 28.12.2026
- run #15 [52242824350](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52242824350) — success.
- בדיקת Chromium החזירה PASS: `isolatedWorld=true`, `verifiedSources=1`, `exactCopy=true`, `wrongReferenceRejected=true`, `editorUnchanged=true`, `genericEditingPanelAbsent=true`, `trainingAuthorized=0`, `modelWeightsChanged=false`.
- ארטיפקט: [18029376005](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52242824350/artifacts/18029376005), 15,962 bytes; SHA-256 `e69610337acc36fbc8c70a81866803e2a0389c88d8f4736ff6cec65b50af92c4`.
- עדיין נדרשת בדיקת משתמש בקובץ העורך המקומי. בדיקת CI היא על fixture מדומה בלבד.
