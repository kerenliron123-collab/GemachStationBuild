# העברת מצב — ענף Rambam Train/Validation — 30 בדצמבר 2026

## מצב נוכחי

**הסתיים:** בניית Train/Validation למאגר הרמב״ם, שמירת כל תשעת המקורות המוגנים, נשיאת 15 גיבובי קטעי השאלות, ויישור מחיצות מול מפת הגיבובים של Stage C.

- ענף: `torah-ws2-rambam-holdout-20261230`
- תוצאת CI: [run 52847551297](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52847551297) — SUCCESS.
- ארטיפקט: [18279644344 — rambam-train-validation-only-9sources-15excerpts](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52847551297/artifacts/18279644344).
- ZIP SHA-256: `7552bbb7d2a7bd64c8b457ca5196621581838ab87d0abbdb54a1be80dd5f15e3`.
- גודל: 4,135,145 bytes.
- קובץ תוצאות מפורט: `RAMBAM_TRAIN_VALIDATION_ONLY_RESULT_2026-12-30.md`.

## מקור ומחיצות

- מאגר מקור: `Sefaria/database_export`, revision `bcae86630cee5a81feb9126d7e60142468188465`.
- מהדורה: `Wikisource Mishneh Torah`, Hebrew, CC-BY-SA.
- 84 קובצי טקסט ראשי בלבד; 1,004 פרקים; 15,055 מקטעים.
- Train: 11,854.
- Validation: 1,487.
- Test withheld: 1,490; לא נוצר קובץ Test.
- Reserved holdout withheld: 224 מקטעים / 16 רכיבים.

## שמירת מקורות

- כל תשעת הקטעים המוגנים נמצאו במאגר המקור המלא.
- שבעה כשירים למדד עצמאי; שניים נשארים מוחרגים ממדד עצמאי בגלל חפיפה ציבורית.
- כל 15 קטעי השאלות הציבוריים נשמרו באמצעות גיבובים בלבד.
- רכיבי פרקים מחוברים נשמרים יחד.
- מראי המקום ברשומות המאגר מסומנים במפורש כ-locator לקובץ/פרק/מערך מקור, ולא כמראה מקום פורמלי מאומת.

## יישור גלובלי ל-Stage C

בונה הרמב״ם קורא את מפת הגיבובים החתומה של Stage C:

- 5 רכיבים הוצמדו ל-Train.
- רכיב אחד הוצמד ל-Validation.
- 2 רכיבים הועברו ל-holdout בגלל התאמה ל-Test או ל-holdout של Stage C.
- אפס רכיבים התנגשו בין Train ל-Validation.
- בדיקה חיצונית אחרי הורדת שני הארטיפקטים מצאה 6 כפילויות באותו Train/Train וזוג אחד באותו Validation/Validation; אפס זליגה בין מחיצות שונות.

## גבולות והרשאות

- לא נוצרו Test, שאלות Blind, answer key, packet, תוצאות scoring או inference למאגר זה.
- לא הורץ SFT/LoRA, אימון או שינוי משקולות.
- לא הורחבו הרשאות שליפה/שכתוב/אימון.
- לא בוצע merge; אין שינוי ב-main או production.

## הצעד הבא

המעבר הבא הוא בדיקה עיוורת של זוגות baseline/memory שהושלמו, תוך הסתרת מיפוי הזרועות מן המעריך. יש להשתמש רק בזוגות שאושרו ושלא הורצו בעבר. שער איכות המודל נשאר false עד דירוגים עיוורים ועמידה בסף המדידה שנקבע מראש.
