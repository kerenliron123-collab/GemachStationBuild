# הצעת ייעול CI: הסרת בדיקות Blind כפולות תוך שמירת כיסוי — 29 בדצמבר 2026

## החלטה מוצעת

להשאיר שני workflows נפרדים, אך לחלק נכון את האחריות:

- **מעבדת הלמידה הכללית** תהיה הבעלים של הרצת כל חבילת הבדיקות, כולל 24 בדיקות Blind.
- **workflow אבטחת Blind** יישאר שער push ייעודי לאימות שרשרת הרשאות, קומפילציית המודולים וזמינות OpenSSL. 24 בדיקות ה-unittest יישארו בו להפעלה ידנית בלבד (`workflow_dispatch`).
- להרחיב את path filters כך ששינויים בקבצי המקור שהמאמת קורא ובקובצי workflow קריטיים יפעילו את שערי ה-CI המתאימים.
- להתקין Node.js 22 ב-job הכללי של Python, משום שאחת מבדיקות Python מפעילה Node WebCrypto.

**לא הוחל שינוי ב-workflows.** זהו מסמך הצעה למסלול האורכי; מימוש יחייב את בעלות הענף `torah-lab-stage-c`.

## בסיס הבדיקה ונתוני המדידה

- ענף stage-c שנבדק: `torah-lab-stage-c`
- commit קוד/הרשאות: `9797dc677cb7e8737eab448096234b94311b3bdb`
- workflow כללי: `.github/workflows/torah-sentence-learning-lab.yml`, blob `a7d854229cf4a654a1012e994031a76991a7ea01`
- workflow Blind: `.github/workflows/blind-private-eval-tests.yml`, blob `dc03c971c76e082a7716274fa90a7dad3692aa0c`
- CI על אותו commit קודם: [מעבדה #450](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52598347032) ו-[Blind #34](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52598347029).

באותו commit:
- המעבדה הכללית הריצה **301 בדיקות Python** ב-9.775 שניות, וגם **95 בדיקות Node**.
- workflow Blind הריץ **24 בדיקות Python** ב-2.490 שניות.
- 24 הבדיקות הן בדיוק המודולים `test_blind_review` (8), `test_blind_evaluation_permissions` (8), `test_prepare_private_blind_page` (7), `test_private_blind_webcrypto` (1).
- לכן אותן 24 בדיקות הופעלו פעמיים באותו commit: פעם אחת בתוך `python -m unittest` הכללי ופעם אחת ב-workflow הייעודי.
- המדגם האחרון כלל 33 ריצות מעבדת למידה, 9 מהן cancelled (27.3%). הסיבה התפעולית תואמת להגדרת `cancel-in-progress: true` ול-push רצופים; אין צורך לשנות את מדיניות הביטול כדי לפתור את הכפילות.

החיסכון המדיד הוא 24 הרצות בדיקה ו-2.490 שניות CPU של בדיקות לכל push שמפעיל את שני ה-workflows. זה לא מבטיח קיצור זהה בזמן הקיר הכולל, משום ש-workflow Blind עדיין צריך לרוץ כדי לאמת הרשאות.

## מפת תלות וכיסוי נתיבים

### חבילת בדיקות Blind

| מודול בדיקה | בדיקות | קוד/תלות ישירה | כיסוי נוכחי |
|---|---:|---|---|
| `test_blind_review.py` | 8 | `prepare_blind_review.py`, `apply_blind_reviews.py`, `validate_blind_evaluation_permissions.py`, `learning_scorecard.py` | כל קובצי `.py` ב-`lab/sentence_learning/**` מפעילים את המעבדה הכללית |
| `test_blind_evaluation_permissions.py` | 8 | `validate_blind_evaluation_permissions.py`, `validate_runtime_memory_permissions.py` | כיסוי Python כללי; המאמת הייעודי צריך לרוץ בשינויי source registry/approvals |
| `test_prepare_private_blind_page.py` | 7 | `prepare_private_blind_page.py`, OpenSSL | כיסוי Python כללי; נדרש OpenSSL |
| `test_private_blind_webcrypto.py` | 1 | `prepare_private_blind_page.py`, Node WebCrypto | כיסוי Python כללי, אך Node מוגדר ב-workflow הייעודי ולא מוגדר במפורש ב-job Python הכללי |
| `test_blind_review_html.py` | 4 (נוסף) | `prepare_blind_review_html.py` | רץ במעבדה הכללית; אינו אחד מ-24 הבדיקות הייעודיות |

דפוסי הנתיבים הקיימים במעבדת הלמידה הכללית מכסים את כל קובצי הבדיקה והקוד לעיל:
- `lab/sentence_learning/**/*.py`
- `lab/sentence_learning/**/*.json`
- `lab/sentence_learning/**/*.jsonl`
- `lab/sentence_learning/**/*.js`
- `lab/sentence_learning/**/*.cjs`
- `lab/sentence_learning/**/*.html`

המאמת `validate_blind_evaluation_permissions.py` קורא את קובצי ברירת המחדל הבאים:
- `blind_evaluation_source_permissions.json`
- `human_approvals.jsonl`
- `approved_runtime_source_memory_data.js`
- `blind_evaluation_source_exclusions.json`

הוא מייבא את `parse_runtime_js` ואת `read_jsonl` מתוך `validate_runtime_memory_permissions.py`.

### פערי Path Filter שנמצאו ב-workflow Blind

בקובץ `blind-private-eval-tests.yml` כבר קיימים נתיבים ל-permission JSON, exclusion JSON, request JSONL, validator, tests, prepare scripts ו-workflow ה-smoke. אך חסרים שלושה קובצי תלות שהמאמת בפועל קורא/מייבא:

1. `lab/sentence_learning/approved_runtime_source_memory_data.js`
2. `lab/sentence_learning/human_approvals.jsonl`
3. `lab/sentence_learning/validate_runtime_memory_permissions.py`

אם אחד מהם משתנה לבדו, מעבדת הלמידה הכללית מופעלת בגלל path filters הרחבים שלה, אבל מאמת ההרשאות העיוורות אינו מופעל דרך ה-workflow הייעודי. זהו פער הגנתי אמיתי שיש לסגור, גם אם מסירים את unit tests הכפולים.

### פערי Path Filter סביב הגדרות workflows

המעבדה הכללית מופעלת כשמשתנה ה-workflow שלה עצמה; היא אינה מופעלת כיום כשמשתנה workflow האבטחה או workflow ה-smoke הכבד. מומלץ להוסיף ל-paths של המעבדה הכללית:
- `.github/workflows/blind-private-eval-tests.yml`
- `.github/workflows/torah-dictalm-sentence-smoke.yml`

כך שינוי בהגדרת שער האבטחה או pipeline ה-smoke מפעיל את חבילת המעבדה המלאה. workflow Blind ימשיך להיות מופעל ישירות על שינוי בקובץ שלו או בנתיבי האבטחה.

## שינויי YAML מוצעים

### 1. מעבדת למידה כללית

ב-job `python-tests`, להוסיף Node.js 22 באופן מפורש, ולוודא ש-OpenSSL זמין לפני הרצת החבילה:

```yaml
      - uses: actions/setup-node@v4
        with:
          node-version: "22"
      - name: Confirm OpenSSL availability
        run: openssl version
```

להוסיף ל-`on.push.paths`:

```yaml
      - .github/workflows/blind-private-eval-tests.yml
      - .github/workflows/torah-dictalm-sentence-smoke.yml
```

לא לשנות את `python -m unittest`; הוא נשאר מריץ המקור לכל 301 בדיקות המעבדה, כולל בדיקות Blind.

### 2. Workflow אבטחת Blind

להוסיף ל-`on.push.paths` את שלושת הנתיבים החסרים:

```yaml
      - lab/sentence_learning/approved_runtime_source_memory_data.js
      - lab/sentence_learning/human_approvals.jsonl
      - lab/sentence_learning/validate_runtime_memory_permissions.py
```

להשאיר את השלבים הבאים פעילים ב-push וב-`workflow_dispatch`:
- setup-python 3.11
- בדיקת OpenSSL
- py_compile לשלושת המודולים הרלוונטיים
- `validate_blind_evaluation_permissions.py`

להעביר את `setup-node@v4` ל-conditional step שרץ רק ב-`workflow_dispatch`, ולהוסיף לאותו תנאי את הרצת 24 בדיקות ה-unittest:

```yaml
      - name: Set up Node.js for focused Blind tests
        if: github.event_name == 'workflow_dispatch'
        uses: actions/setup-node@v4
        with:
          node-version: "22"

      - name: Run focused Blind unit tests
        if: github.event_name == 'workflow_dispatch'
        working-directory: lab/sentence_learning
        run: |
          python -m unittest -v \
            test_blind_review \
            test_blind_evaluation_permissions \
            test_prepare_private_blind_page \
            test_private_blind_webcrypto
```

המשמעות:
- ב-push: המאמת והקומפילציה עדיין רצים; חבילת 24 הבדיקות מתבצעת פעם אחת בלבד במעבדה הכללית.
- ב-`workflow_dispatch`: אפשר להריץ את 24 בדיקות Blind באופן ממוקד ועצמאי.

אין להסיר את `validate_blind_evaluation_permissions.py` מה-workflow הייעודי. הוא בודק את מאגר ההרשאות החי ואינו מוחלף בבדיקות יחידה עם fixtures.

### 3. מה לא לשנות

- לא לשנות `cancel-in-progress: true` במעבדה הכללית; הוא מונע בזבוז על commits שהתיישנו.
- לא לשנות concurrency של workflow Blind, שנועד למנוע ביטול ריצת אימות פעילה.
- לא להסיר את מאמת ההרשאות, py_compile או OpenSSL check.
- לא לצמצם את 301 בדיקות Python או 95 בדיקות Node.
- לא לשנות את ספי Blind, זכויות מקור, הרשאות SFT/LoRA, holdout או משקולות.

## בדיקות קבלה לאחר אימוץ במסלול האורכי

1. שינוי ב-`test_blind_evaluation_permissions.py` מפעיל את המעבדה הכללית (301 Python) ואת workflow Blind (validator/compile), אבל 24 בדיקות היחידה אינן רצות שוב ב-push.
2. שינוי ב-`human_approvals.jsonl` מפעיל גם את המאמת Blind וגם את המעבדה הכללית.
3. שינוי ב-`approved_runtime_source_memory_data.js` מפעיל גם את המאמת Blind וגם את המעבדה הכללית.
4. שינוי ב-`validate_runtime_memory_permissions.py` מפעיל את שני ה-workflows, כי הוא תלות של מאמת Blind.
5. שינוי ב-`blind_evaluation_source_permissions.json` או `blind_evaluation_source_exclusions.json` מפעיל את שני ה-workflows.
6. שינוי ב-`blind-private-eval-tests.yml` או ב-`torah-dictalm-sentence-smoke.yml` מפעיל את חבילת המעבדה המלאה.
7. הרצת `workflow_dispatch` של Blind עדיין מריצה את כל 24 הבדיקות הממוקדות.
8. בלוג Python הכללי מופיע test של WebCrypto שאינו skipped, וריצת Node שלו היא Node 22.
9. הוולידטור ב-push ממשיך לדווח את מספר ההרשאות הפעילות ולסרב לנתונים לא עקביים; מאמת זה נשאר עצמאי מ-unit tests.

## תוצאה צפויה וגבולות

- הסרת 24 הרצות unittest כפולות בכל push המפעיל את שני ה-workflows.
- שמירת workflow אבטחה מהיר שמוודא הרשאות וקומפילציה בכל שינוי רלוונטי.
- שימור הרצת בדיקות ממוקדת לפי דרישה.
- סגירת שלושה נתיבי תלות חסרים למאמת Blind והבטחת Node 22 ל-WebCrypto.
- לא נמדד עדיין חיסכון לאחר שינוי, כי לא בוצע מימוש או CI חדש.

הצעה זו נשמרת בענף `torah-lab-repo-optimization` בלבד. היא אינה משנה את `torah-lab-stage-c`, `main`, production, workflows, נתוני ניסוי, הרשאות, secrets, checkpoints או משקולות. אין PR או merge.
