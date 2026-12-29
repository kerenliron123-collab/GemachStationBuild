# ביקורת חפיפות CI וביטולי הרצות — 29 בדצמבר 2026

## תקציר

נבדקו ה-workflows בענף `torah-lab-stage-c`, 100 ריצות Actions האחרונות שהוחזרו עבור הענף, והלוגים של שתי הריצות שנוצרו בעקבות אותו commit.

נמצאו שני מקורות ברורים לבזבוז משאבים:

1. **24 בדיקות Python מורצות פעמיים** כאשר שינויי Blind מפעילים את שני ה-workflows. המעבדה הכללית מריצה את כל 301 בדיקות החבילה; workflow האבטחה מריץ במפורש 24 בדיקות מתוך אותן בדיקות.
2. **9 מתוך 33 ריצות** של מעבדת הלמידה במדגם האחרון הסתיימו ב-cancelled. ה-workflow מוגדר עם `cancel-in-progress: true`, ולכן רצף pushes מהיר מבטל הרצות ישנות.

המלצה: לשמור על שני שערי האימות הייחודיים, אך להפסיק להריץ את אותו unittest suite בשני workflows על אותו push; בנוסף, לאחד שינויים קשורים ל-commit אחד לפני push. לא שונו workflows או קוד במסלול הזה.

## Snapshot שנבדק

- ענף stage-c: `torah-lab-stage-c`
- ראש הענף בזמן הבדיקה: `9906590cf1b186fcc697dd92a137120cd074e81b`
- workflow כללי: `.github/workflows/torah-sentence-learning-lab.yml`
- workflow ייעודי: `.github/workflows/blind-private-eval-tests.yml`

## ממצא 1 — חפיפה של 24 בדיקות

### הגדרות ההרצה

ה-workflow הכללי מופעל ב-push כאשר משתנים קובצי Python, JSON, JSONL, JS, CJS או HTML תחת `lab/sentence_learning/**`. ב-job `python-tests` הוא מבצע:

```bash
cd lab/sentence_learning
python -m unittest
```

פקודה זו מריצה את כל חבילת הבדיקות. בריצה האחרונה נרשמו **301 בדיקות**.

ה-workflow הייעודי ל-Blind מפעיל, בין היתר, את ארבעת המודולים הבאים במפורש:

- `test_blind_review`
- `test_blind_evaluation_permissions`
- `test_prepare_private_blind_page`
- `test_private_blind_webcrypto`

בלוג שלו נמצאו **24 בדיקות**: 8 + 8 + 7 + 1.

### הוכחת חפיפה באותו commit

שני workflows הופעלו על אותו SHA:
`9906590cf1b186fcc697dd92a137120cd074e81b`.

- [מעבדת הלמידה #450 — Run 52598347032](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52598347032): **301 בדיקות Python עברו**, בזמן בדיקות של 9.775 שניות; גם 95 בדיקות Node עברו.
- [אבטחת Blind #34 — Run 52598347029](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52598347029): **24 בדיקות עברו**, בזמן בדיקות של 2.490 שניות; מאמת ההרשאות דיווח 17 מקורות מורשים.

מאחר שה-workflow הכללי מריץ את כלל בדיקות החבילה, ארבעת המודולים הייעודיים כבר נכללים ב-301. לכן באותו push בוצעו 325 הרצות בדיקה מצטברות, אך רק 301 בדיקות ייחודיות — 24 הרצות כפולות. זמן 2.490 שניות הוא זמן הבדיקה הנמדד ב-job הייעודי בלבד; הוא אינו כולל את זמן הקמת ה-runner והשלבים הנוספים.

במדגם 100 הריצות האחרון נמצאו:
- 33 הרצות של מעבדת הלמידה הכללית.
- 10 הרצות של workflow אבטחת Blind.
- 6 commits שבהם שני ה-workflows הופעלו על אותו SHA.

### המלצת תיקון — ללא שינוי אוטומטי

האפשרות הפשוטה ביותר, בכפוף לאימוץ במסלול האורכי:

- להשאיר ב-workflow הייעודי את בדיקת OpenSSL, קומפילציית המודולים ואת `validate_blind_evaluation_permissions.py`. אלה שלבים ייחודיים וחשובים.
- ב-push רגיל לא להריץ שוב את ארבעת מודולי ה-unittest ב-workflow הייעודי, משום שה-workflow הכללי כבר מריץ אותם כחלק מכל 301 הבדיקות.
- להשאיר את הרצת 24 בדיקות ה-unittest ב-workflow הייעודי להפעלה ידנית (`workflow_dispatch`), כדי שתישאר אפשרות לבדיקה ממוקדת ועצמאית.
- לפני אימוץ, לשמר בדיקת כיסוי שמוודאת שכל קובצי הקוד/הבדיקות שמשפיעים על ארבעת המודולים עדיין מפעילים את ה-workflow הכללי. אם פילטרי הנתיבים ישתנו, יש לעדכן את מפת האחריות.

המלצה זו אינה מבטלת את שער Blind: בדיקת ההרשאות הייעודית תישאר נפרדת, ורק ביצוע unittest כפול יוסר.

## ממצא 2 — ביטולי ריצות עקב pushes תכופים

ב-workflow הכללי מוגדר:

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

ב-100 הריצות האחרונות שהוחזרו עבור stage-c:
- 33 ריצות של מעבדת הלמידה.
- 9 הסתיימו ב-`cancelled` — כ-27.3%.
- 16 הצליחו ו-8 נכשלו.

דוגמה בולטת: ריצות #425, #426, #429, #430, #431, #432 ו-#433 בוטלו בתוך רצף pushes צפוף, בין 18:12 ל-18:20 UTC; ריצה #434 שלאחר הרצף הצליחה.

GitHub מתעד ש-`cancel-in-progress: true` מבטל workflow פעיל באותה קבוצת concurrency כאשר מגיעה הרצה חדשה. לכן המדגם תואם להתנהגות המוגדרת, ולא מצביע בפני עצמו על כשל בבדיקות.

### המלצת תפעול

- לרכז שינויים קשורים לקובצי הרשאות, קוד ותיעוד ב-commit אחד לפני push.
- כאשר משתמשים ב-GitHub Contents API, עדיף לבנות commit מרובה-קבצים במקום ליצור מספר commits קטנים ברצף.
- להשאיר `cancel-in-progress: true` ב-CI הכללי: בדרך כלל חשוב לבדוק את מצב הענף האחרון ולא להמתין להרצות של commits שכבר הוחלפו.
- לא להעביר workflow בדיקות ל-`queue: max` רק כדי למנוע ביטולים; הדבר עלול להריץ בדיקות רבות על מצבי ביניים שכבר אינם רלוונטיים. מדיניות תור נפרדת ל-workflows שכותבים לענף נשארת עניין אחר, ואין לשנותה על סמך audit זה.

## ממצא עדכני נוסף — הרשאות הערכה עיוורת

באותו ראש ענף `9906590cf1b186fcc697dd92a137120cd074e81b` נמצאו כעת **17 הרשאות מאושרות** בהיקף `private_blind_evaluation_only`:

- 17/17 עם `blind_evaluation_allowed=true` ו-`private_blind_holdout_eligible=true`.
- בכל 17 הרשומות `runtime_retrieval_allowed=false`, `sft_eligible=false`, `lora_eligible=false` ו-`model_weights_update_allowed=false`.
- התור מכיל 17 החלטות `approved_by_user`.
- נשמרה החרגת Genesis 31:39 בשל שימוש בהערכה עיוורת קודמת; Genesis 1:3 נשארת מחוץ למועמדי holdout בשל חפיפה ל-test ציבורי.

[CI אבטחת Blind #34](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52598347029) אימת בפועל:
- `status=validated`
- `approved_blind_evaluation_sources=17`
- `packet_generation_authorized_sources=17`
- `excluded_prior_blind_review_sources=1`
- 24/24 בדיקות עברו.

חשוב: `packet_generation_authorized_sources=17` מציין הרשאות ליצירת חבילה, ולא חבילה שנוצרה בפועל. לפי דוחות stage-c שנבדקו, עדיין אין holdout פרטי, אין packet ואין דירוגים חדשים. שער האיכות מחייב לפחות 20 מקורות מזווגים; כרגע קיימות 17 הרשאות מקור, ולכן השער עדיין לא הושלם. אין להסיק מכך דבר על שיפור איכות.

## מצב האימון — נשאר חסום

- הרשאות SFT/LoRA: 0.
- זכויות אימון: 14 החלטות ממתינות לפי דוח stage-c.
- `project_training_run_authorized=false`
- `blind_quality_gate_passed=false`
- `gpu_training_ready=false`
- `training_started=false`
- `model_weights_changed=false`
- התקדמות כוללת מדווחת: 43%.

## גבולות

זהו audit סטטי של הגדרות workflows ושל לוגי Actions קיימים. לא נערך שינוי ב-`torah-lab-stage-c`, `main`, production, workflows, נתוני train/validation/test, הרשאות, secrets, checkpoints או משקולות. לא הורצו בדיקות חדשות, inference או אימון. לא נוצר holdout או packet. אין PR או merge.

## מקורות תיעוד רשמיים

- GitHub Actions workflow syntax — path filters, negative patterns ו-concurrency: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- GitHub Actions concurrency control: https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency



## עדכון snapshot לאחר שינוי תיעוד ב-stage-c — 29.12.2026

ראש ענף stage-c העדכני הוא `9797dc677cb7e8737eab448096234b94311b3bdb`. ההשוואה מול commit `9906590cf1b186fcc697dd92a137120cd074e81b` מצאה שינוי בשני קובצי תיעוד בלבד: `PROJECT_PROGRESS_2026-12-29.md` ו-`HANDOFF_2026-12-29.md`. לא השתנו קובצי workflows, קוד, הרשאות או בדיקות. לא נוצרו workflows חדשים ל-commit התיעודי.

המסמכים המעודכנים מאשרים:
- 17 הרשאות Blind פעילות; 0 בקשות ממתינות.
- לא נמצאו זוגות baseline/memory מוכנים עבור 17 המקורות.
- אין holdout, packet או דירוגים חדשים.
- יצירת מועמדים חדשים באמצעות inference אינה כלולה בהרשאת evaluation-only ונדרשת הרשאה נפרדת.

לכן מדידת כפילות ה-CI נשארת מבוססת על ה-workflows והלוגים של commit `9906590...`; אין שינוי במסקנת 24 בדיקות כפולות. צעד ההמשך למסלול האורכי הוא לפתור את היעדר זוגות ההשוואה במסגרת הרשאות תקפות, ולא להפעיל inference אוטומטי.


## הצעה מפורטת למימוש בטוח ולתיקון כיסוי נתיבים

בדיקת תלות נוספת הראתה שלושה נתיבים חסרים ב-`blind-private-eval-tests.yml`, למרות שהם נקראים/מיובאים ב-validator:
- `approved_runtime_source_memory_data.js`
- `human_approvals.jsonl`
- `validate_runtime_memory_permissions.py`

בנוסף, `test_private_blind_webcrypto.py` מפעיל Node.js מתוך Python, אך job ה-Python הכללי אינו מתקין במפורש Node 22; אם Node אינו זמין, הבדיקה מדלגת. הצעת היישום מוסיפה Node 22 ו-OpenSSL ל-job הכללי, מעבירה את 24 בדיקות היחידה ב-workflow Blind ל-`workflow_dispatch` בלבד, ומשאירה את validator/compile ב-push.

הצעה מלאה עם מפת תלות, YAML מוצע ו-9 בדיקות קבלה: [CI_BLIND_TEST_DEDUPLICATION_PROPOSAL_2026-12-29.md](CI_BLIND_TEST_DEDUPLICATION_PROPOSAL_2026-12-29.md).

**סטטוס:** הצעה בלבד. לא שונו workflows; המימוש וה-CI שאחריו שייכים למסלול האורכי.
