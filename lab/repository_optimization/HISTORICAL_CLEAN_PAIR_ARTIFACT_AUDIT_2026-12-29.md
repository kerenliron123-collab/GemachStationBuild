# בדיקת זוגות היסטוריים לארבעת מקורות ה-holdout הנקיים — 29.12.2026

## ממצא מרכזי

נמצא ארטיפקט היסטורי מלא של ניסוי DictaLM, ובו **20/20 זוגות baseline/memory הושלמו**. מתוכם ארבעה זוגות הם מקורות הרמב״ם היחידים מבין 17 הרשאות ה-Blind הפעילות שלא נמצאה להם חפיפה ל-train, validation או לשאלות ה-Blind הציבוריות שנבדקו.

ארבעת המקורות תואמים בדיוק בשלוש שכבות: approval_id של אישור שימור המקור המקורי, SHA-256 של הטקסט במאגר המקורות הנוכחי, ו-SHA-256/approval ID שבהרשאת ה-Blind הנפרדת שאושרה ב-29.12.2026.

## מקור הארטיפקט וה-provenance

- Workflow run: [#51652592224](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/51652592224), הסתיים success.
- Artifact ID: `17796591186`; שם: `dicta-two-round-memory-smoke.zip`; גודל: 422,760 bytes.
- SHA-256 של קובץ ה-ZIP שנבדק: `ec280d8bef0c0454f7f8b105c2ce0d0e5fc9a9e4a4d8b3a4d1414d8abff211c7`.
- Commit המקור של הריצה: `cca8464a70d5097e98841893e802fb2903a2cd26`.
- קובץ הניסוי: `multi-source-memory-experiment.json`.
- מודל: `dicta-il/DictaLM-3.0-1.7B-Instruct`; prompt: `sentence-lab-v3`.
- סטטוס הדוח: `multi_source_memory_comparison_completed`;‏ 20 נבחרו, 20 נוסו, 20 הושלמו, 0 נכשלו; `source_coverage_complete=true`.
- הניסוי נוצר ב-24.12.2026. הרשאות ה-Blind הפרטיות לארבעת המקורות ניתנו בנפרד ב-29.12.2026.

## זהירות לגבי תזמון ההרשאה

הזוגות נוצרו ב-24.12 תחת אישורי שימור המקור המדויקים שהיו אז. הרשאות ההערכה העיוורת הנפרדות ניתנו ב-29.12 לאותם source_id ולאותם source_text_sha256. הבדיקה הנוכחית מוכיחה שהזוגות ההיסטוריים תואמים למקורות שאושרו כעת להערכה עיוורת; היא **אינה** טוענת שהרצת היצירה עצמה ב-24.12 בוצעה תחת הרשאת Blind שניתנה רק לאחר מכן. אין כאן inference חדש.

## ארבעת הזוגות המתאימים ל-private holdout

| מקור | source_id | SHA-256 תואם | Blind permission | Baseline | Memory |
|---|---|---|---|---:|---:|
| משנה תורה, מכירה י״ט:א׳ | `rambam-cbd2cd997cb2aad9034c` | כן | מאושר | 0/1 | 1/1 |
| משנה תורה, מעשר שני ונטע רבעי ז׳:ב׳ | `rambam-3b2155fcce1a08a3bf5b` | כן | מאושר | 1/1 | 1/1 |
| משנה תורה, ערכין וחרמין ד׳:כ״ח | `rambam-01d3a81648ce5276f727` | כן | מאושר | 1/1 | 1/1 |
| משנה תורה, חובל ומזיק ג׳:י״א | `rambam-e26d206d4963e10b2a84` | כן | מאושר | 0/2 | 1/1 |

Baseline עבר strict mechanical fidelity בשניים מארבעת המקורות; Memory עבר בארבעה מארבעת המקורות. המדד הוא התאמה מדויקת/סדר אותיות ומעברי gate מכניים כפי שנשמרו בדוח; לא בוצעה הערכה אנושית או סמנטית. במקרה חובל ומזיק, ב-Baseline נוצרו שתי הצעות ואף אחת לא עברה; ב-Memory נוצרה הצעה אחת שעברה.

## מקור ההרשאה והגבלות

| מקור | source approval ID | blind permission ID |
|---|---|---|
| מכירה י״ט:א׳ | `human-source-preservation-source-preservation-rambam-cbd2cd997cb2aad9` | `blind-eval-permission-rambam-cbd2cd997cb2aad9034c` |
| מעשר שני ונטע רבעי ז׳:ב׳ | `human-source-preservation-source-preservation-rambam-3b2155fcce1a08a3` | `blind-eval-permission-rambam-3b2155fcce1a08a3bf5b` |
| ערכין וחרמין ד׳:כ״ח | `human-source-preservation-source-preservation-rambam-01d3a81648ce5276` | `blind-eval-permission-rambam-01d3a81648ce5276f727` |
| חובל ומזיק ג׳:י״א | `human-source-preservation-source-preservation-rambam-e26d206d4963e10b` | `blind-eval-permission-rambam-e26d206d4963e10b2a84` |

כל ארבע הרשאות ה-Blind מאושרות; `blind_evaluation_allowed=true`,‏ `private_blind_holdout_eligible=true`,‏ `public_test_overlap=false`. הרשאות שליפה בזמן ריצה, SFT,‏ LoRA, שכתוב ועדכון משקולות נשארו false.

## יתר 16 הדוחות שבארטיפקט

- 12 מהדוחות הם מקורות בעלי הרשאת Blind פעילה אך עם חפיפת train/validation; אין לסווג אותם כ-private holdout.
- בראשית ל״א:ל״ט אינו מקור Blind נקי לשימוש חוזר: קיים exclusion מפורש `previous_blind_review_used` עבור מחקר עיוור מ-23.12.2026.
- ברכות ב׳ ע״א/משנה נשאר עם אישור מקור לא שלם.
- חושן משפט שפ״ח:ג׳ חסום בגלל סתירת זכויות.
- בראשית א׳:ג׳ מסומן `public_test_overlap=true` ולכן אינו private holdout.

ארבעת הדוחות האחרונים אינם חלק מארבעת הזוגות שאושרו. אין להסיק שמספר 20 בדוח הניסוי פירושו 20 זוגות holdout נקיים.

## תוקף והגבלות של התוצאה

- כל ההצעות שנוצרו נשארו `pending`; לא אושרו לשימוש או לאימון.
- `human_blind_ratings_collected=false`; לא בוצעו דירוגים אנושיים עיוורים.
- `independent_semantic_review=false`; לא נבדקה משמעות, הלכה או סמנטיקה.
- `quality_claim=Not evaluated`; אין טענה לשיפור מוכח.
- משקולות המודל לא השתנו; זו הרצת inference/השוואת זיכרון היסטורית, לא fine-tuning ולא אימון LoRA.
- ארבעה זוגות אינם עומדים ברף 20 זוגות ואינם מאפשרים טענה סטטיסטית. נדרשים לפחות 16 זוגות נוספים עם הפרדה מלאה והיתרים מתאימים.

## החלטה תפעולית

ארבעת הזוגות נשמרים כ-**4/20 זוגות נקיים ומאושרים פוטנציאליים** לשלב blind review. לא נוצר packet חלקי, לא נפתח answer key, ולא נשלחו דירוגים. כדי להשלים את הסף יש לאתר 16 מקורות נוספים שאינם חופפים ל-train/validation/public blind, להשיג אישור מקור והרשאת Blind נפרדת, ולהפיק/למחזר זוגות רק במסגרת scope מפורש. אין inference חדש מכוח הרשאת Blind בלבד.

## גבולות ביצוע

הבדיקה קראה רק את multi-source experiment artifact ואת מרשמי המקורות/ההרשאות. לא נפתח answer key ולא שונו קובצי stage-c, main, production, workflows, permissions, secrets, checkpoints או weights. לא נוצר Blind packet ולא בוצע אימון.

## עדכון המשך — מיקומי ליידן מועמדים, לא זוגות — 29.12.2026

נוספה רשימת 16 מוקדי סריקה מטא־נתוניים ב־16 מסכתות כתב־יד ליידן. הם אינם תוצאות ניסוי ואינם מצטרפים ל-4 הזוגות הקיימים. ההשוואה מול train/validation נעשתה לפי reference מובנים בלבד; לא נקראו טקסטי מקור ולא נפתח answer key. כל 16 נשארו ללא exact reference verification, text-overlap verification, source retrieval authorization או private blind eligibility. פרטים: `LEIDEN_YERUSHALMI_METADATA_CANDIDATE_SHORTLIST_2026-12-29.md`.
