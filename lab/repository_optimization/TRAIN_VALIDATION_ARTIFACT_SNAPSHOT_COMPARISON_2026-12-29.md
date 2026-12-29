# השוואת snapshots של Train/Validation בין ריצות הקורפוס — 29.12.2026

## מסקנה

Training Rights Gate run 52614563785 השתמש בפועל בארטיפקט 17927781503 מריצה 51988156675, בעוד בדיקת split-isolation השתמשה בארטיפקט 17934748913 מריצה 52008908088. אלו Run IDs ו-ZIP חיצוניים שונים, אך שלושת רכיבי החלוקה הפנימיים — manifest.json, train.jsonl.gz ו-validation.jsonl.gz — נמצאו זהים byte-for-byte.

לכן ה-Rights Gate ובדיקת החפיפה התייחסו לאותו תוכן Train/Validation בפועל. ההבדל ב-SHA של ה-ZIP החיצוני אינו הבדל בקובצי החלוקה הפנימיים.

## שרשרת הריצות והארטיפקטים

| תפקיד | Run ID | Commit | Artifact ID | Artifact SHA-256 |
|---|---:|---|---:|---|
| קורפוס שנצרך ב-Rights Gate | 51988156675 | 0255ad3328d224b3f777a011101415fa0722c0d0 | 17927781503 | e6defd24e3a6580efbc6ec9ee71a05b2671e700bf1206e039cac99f458c5986f |
| קורפוס ששימש split audit | 52008908088 | e89ed83c75f5d23682b9a283e6e70e410837a14a | 17934748913 | 3a8abe7131adf766678430579fc9cb2ad96094e08d4966ddcf1a61bea1dd4fa6 |
| Rights Gate | 52614563785 | fc31db263ba49038c752ed7f7e34b8043407725a | צרך את 17927781503 | success |

לוג ה-job של Rights Gate מאשר במפורש run-id 51988156675 ואת הורדת artifact 17927781503. ה-workflow השתמש בברירת המחדל הזו בהרצת push.

## השוואת קובצי החלוקה הפנימיים

| קובץ | זהה byte-for-byte? | SHA-256 בשתי הריצות |
|---|---|---|
| manifest.json | כן | 65d4cf3b25dd30504ea723c418a76a56d4545f5488e23c1415177ad632a660e4 |
| train.jsonl.gz | כן | 4298f61e24c01cca1d1c2d09b0366442345dfaec7be9f223d4e49633277ccefb |
| validation.jsonl.gz | כן | b829f2b650a8fb9164628a3d4dd120140d043ae600339c30f6a0fe624db867cc |

בשני ה-manifests:
- Train: 101,539 רשומות.
- Validation: 12,480 רשומות.
- Test: 12,326 רשומות. תוכן test לא נפתח.

## split-isolation בשתי הריצות

הכלי verify_blind_split_isolation.py הורץ בנפרד על artifact 17927781503 (run 519881) ועל artifact 17934748913 (run 520089).

בשתי הריצות:
- נסרקו 101,539 Train ו-12,480 Validation.
- שלושה מועמדים נבדקו.
- 3/3 נחסמו עקב Train/Validation overlap.
- 0/3 עברו את בדיקת Train/Validation בלבד.
- test_split_content_opened=false.
- blind_answer_key_opened=false.

המועמדים: שמות כ׳:א׳; בבא מציעא כ״ז ע״א:א׳; ירושלמי מועד קטן א׳:ז׳:ג׳. כל אחד נמצא פעם אחת ב-Train ואפס פעמים ב-Validation.

## גבולות והחלטה

- השוואת SHA בוצעה רק ל-manifest, train ו-validation; test/answer-key לא נפתחו.
- הבדיקה אינה מאשרת זכויות, הרשאות מקור, Blind, inference או אימון.
- אין שינוי ב-workflows, הרשאות, datasets, secrets, checkpoints או משקולות; אין PR או merge.
- כלי split-isolation נמצא בענף המחקר בלבד ואינו מחובר ל-CI.

החשש ל-snapshot mismatch נשלל עבור Train/Validation. להמשך מומלץ לקשור את כל שלבי האישור לאותו artifact digest ולא להסתפק ב-Run ID בלבד.
