# דוח העברה — מאגר האימון הראשון של Tanach.us UXLC
תאריך: 30 בדצמבר 2026  
ענף: `torah-ws1-training-corpus-20261230`  
סטטוס: **הפקת המאגר והאימות הושלמו; הרצת אימון נשארה חסומה.**

## 1. הרשאות והכרעה בסתירה

ההרשאה להכנת מאגר נובעת מהוראת המשתמש המפורשת מ־28.12.2026, המתועדת בקובץ:
`lab/training_data/tanach_us_uxlc_sft_dataset_preparation_approval_2026-12-28.json`.

הרשאת בעל הזכויות של Tanach.us נבדקה בנפרד במסמך:
`lab/training_data/tanach_us_uxlc_authorization_2026-12-28.json`.

השדה הישן `eligible_for_dataset_creation=false` היה חלק מרישום rights-only שקדם לאישור ההכנה הנפרד. הוא תוקן ל-`true` לצורך הכנת המאגר בלבד. אין בכך הרשאה להריץ SFT/LoRA:
- `dataset_preparation_authorized_by_user=true`
- `eligible_for_dataset_creation=true`
- `dataset_created=true`
- `project_training_run_authorized=false`
- `blind_quality_gate_passed=false`
- `training_started=false`
- `model_weights_changed=false`

פירוט ההכרעה נמצא גם ב-`TANACH_US_UXLC_DATASET_PREPARATION_RECONCILIATION_2026-12-30.md`.

## 2. מקור מדויק והחרגות

המקור הישיר שאומת:
- מפרסם: Tanach.us Inc.
- גרסה: UXLC 2.6, build 27.7.
- קובץ: `https://www.tanach.us/Books/Tanach.xml.zip`
- גודל: 2,395,050 bytes.
- SHA-256 לארכיון: `423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3`.
- SHA-256 לאינדקס הפסוקים: `572ebac6d0249fbabaf808bf32377cab1b7b43fbb7ab0e6a5b2856c019a2278e`.

בדיקת המקור והאינדקס עברה:
- 39 קובצי ספר XML לא מסומנים — ורק הם שימשו חומר מקור למאגר.
- 929 פרקים ו־23,213 פסוקים באינדקס.
- חמשת קובצי DH הוחרגו.
- קובצי metadata לא הוכנסו כחומר אימון.
- גופנים חיצוניים, קובצי אתר/עיצוב האתר וגרסאות Sefaria היסטוריות הוחרגו.
- לא הונחה התאמה בין גרסאות Sefaria ישנות לבין תמונת UXLC זו.

ייחוס מקור מחייב שנשמר בכל הדוגמאות:
`Unicode/XML Leningrad Codex: UXLC 2.6 (27.7), Tanach.us Inc., West Redding, CT, USA, Oct 2026.`

## 3. תוצאות המאגר

המשימה בכל דוגמה היא `exact_reference_to_xml`: קלט מראה מקום באנגלית או בעברית, ופלט XML מלא של הפסוק. כל פסוק שנכלל מפיק שתי דוגמאות.

| נתון | תוצאה |
|---|---:|
| פסוקי מקור שנכללו | 22,537 |
| דוגמאות Train | 38,444 |
| דוגמאות Validation | 6,630 |
| סך דוגמאות | 45,074 |
| קבוצות פרקים ב־Train | 770 |
| קבוצות פרקים ב־Validation | 135 |
| פסוקים שהוחרגו בשל הפרדת המבחן העיוור | 676 |

החלוקה נעשתה לפי קבוצות ספר/פרק. נעשה שימוש בזרע קבוע:
`tanach-us-uxlc-2.6-27.7-corpus-split-2026-12-30-v1`.
יעד Validation היה 15%; בפועל התקבלו כ־14.71% מהדוגמאות.

כל דוגמה שומרת:
- XML מסודר של הפסוק בלי flattening או נרמול.
- מראה מקום עברי ואנגלי.
- מזהה רשומת מקור.
- קובץ הספר המקורי וגיבובו.
- גיבוב הארכיון וגיבוב XML הפסוק.
- גרסה, build, ייחוס, מצב כתיב/קרי וספירות רכיבים.

בדיקה עצמאית על הארטיפקט קראה ופיענחה XML בכל הדוגמאות שסומנו כבעלות כתיב/קרי; תגי `k` ו-`q` נספרו בהתאמה מלאה למטא־נתוני המקור. לא נמצאו שגיאות parsing או אי־התאמות בספירות אלה.

## 4. הפרדה מהמבחן העיוור

הבונה קרא רק את מטא־נתוני ההרשאות של המבחן העיוור — לא את טקסט המבחן.

- 4 מקורות Tanakh מאושרים למבחן העיוור זוהו ושוריינו.
- כל פרק רלוונטי הוצא מ־Train ומ־Validation.
- בנוסף, 20 קבוצות פרקים נוספות הוצאו משום שהכילו יעדי XML זהים לאלו שבפרקי המבחן.
- 111 גיבובי XML ייחודיים הקשורים ליעדי holdout נשמרו מחוץ למאגר.
- סך קבוצות הפרקים ששוריינו: 24.

תוצאת בדיקת ההפרדה:
- חפיפת מזהי מקור: 0.
- חפיפת הפניות: 0.
- חפיפת גיבובי XML: 0.
- פרקי holdout בתוך Train/Validation: 0.
- טקסט מבחן עיוור שנפתח: false.
- מחיצת Test שנוצרה או נארזה: false.

המחיצה `test.jsonl` אינה קיימת בארטיפקט. הדוח המפורט הוא `blind_holdout_overlap_audit.json`; טביעת האצבע של מקורות ה-holdout היא:
`d39c6b83894a928b8f773bf1772d5f5ad73904c73f488394d0650ac66fb6d737`.

## 5. בדיקות תקינות ושחזור

ריצת GitHub Actions המוצלחת:
- Run ID: `52825229528` (Run #9).
- URL: https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825229528
- Commit: `f40faccd0393350333f0aa2d3abfe458fa0d8c69`
- תוצאה: `success`.

בדיקות יחידה עברו: 29 בדיקות בסך הכול (5 מקור, 7 אינדקס, 10 הרשאות, 7 בניית מאגר). בנוסף עברו הורדת המקור ובדיקת SHA/ZIP CRC, בניית האינדקס, בדיקת הרשאות, בניית המאגר, אימות חפיפות עצמאי והעלאת הארטיפקט.

הארטיפקט נבדק שוב לאחר הורדה:
- ZIP CRC: תקין.
- 13 קבצים.
- אין `test.jsonl` ואין קובץ מבחן אחר.
- גיבובי Train, Validation, provenance וייחוס תואמים למניפסט.

בדיקת שחזור נוספת בוצעה לאחר עדכון רישום המאגר:
- Run #10: https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825568839
- תוצאה: `success`.
- Artifact ID: `18271618763`.
- גיבובי `train.jsonl`, `validation.jsonl`, קובץ ה-provenance, `manifest.json`, דוח ההפרדה וקובץ הייחוס היו זהים לחלוטין לאלו של Run #9.
- גיבוב ה-ZIP החיצוני שונה עקב אריזה במועד אחר; תכולת הקבצים והגיבובים הפנימיים זהים. זה מאמת שחזור דטרמיניסטי של נתוני המאגר.

## 6. ארטיפקט והגיבובים

שם: `tanach-us-uxlc-sft-corpus-train-validation-20261230`  
Artifact ID: `18271418983`  
גודל ZIP: 9,229,789 bytes  
SHA-256 ל-ZIP: `bd6598177a0cf3686fc57d82af6b470535a588a6ed36ce70430ff92d1c125c9f`  
קישור: https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52825229528/artifacts/18271418983  
תוקף לפי GitHub: 30.03.2027.

גיבובי קובצי הנתונים:
- `train.jsonl`: `2d048c69df98fe538d2593434cc8beb3a762df6d3482fcc509273b89a74cec43`
- `validation.jsonl`: `ffc4730f09327a2baa90b644afa40900c308285958ef1b1dff61344d64491ec8`
- `provenance/train_validation_provenance.jsonl.gz`: `b550ed42d3a98afd4fb38c9b98a7f605ffb681d4f21b73c34e1e63ee2320a8cc`
- `manifest.json`: `b37abab315eb88080fe8e9b6bad2654b7a6de1b8fcdb63aaf5c4a9d187b2d7ad`
- `blind_holdout_overlap_audit.json`: `ef032c28f49a975778b7d03c46764c1703b9d77ca765d45ea4cb1850e4a7115f`

הארטיפקט כולל את קובצי Train ו־Validation, provenance, manifest, דוח הפרדה, ייחוס, scope, סיכום מקור, סיכום אינדקס, preflight הרשאות, קוד הבונה, מדיניות ההפרדה ואישור הכנת המאגר. הוא אינו כולל את ארכיון המקור, את טקסט המבחן העיוור או מחיצת Test.

## 7. גבול ביצוע והרשאות שנותרו חסומות

בענף העבודה הזה לא הופעל SFT/LoRA, לא הופעל optimizer ולא שונו משקולות. בדיקת preflight מוגנת שבוצעה ב-workflow הקיים החזירה:
- `sft_training_preflight_passed`
- `test_split_read_for_training=false`
- `training_execution_blocked_pending_project_approval=true`
- `project_training_run_authorized=false`
- `training_started=false`
- `model_weights_changed=false`

בדיקת preflight זו אינה אימון ואינה פותחת את שער ההרצה.

ההרשאות שנותרו חסומות: הרצת אימון בפרויקט, מעבר שער האיכות העיוור ושינוי משקולות. אין לבצע SFT/LoRA לפני אישור נפרד ועמידה בשער האיכות.

העבודה נשמרה בענף `torah-ws1-training-corpus-20261230` בלבד. `main` והייצור לא שונו; בזמן האימות SHA של main היה `87ade0f988e725881e3b2f0e16c33061d462707e`.

## 8. שחזור

פקודות שחזור המאגר (ללא כל פקודת אימון):

```bash
python lab/training_data/fetch_tanach_us_uxlc_snapshot.py \
  --output-dir build/tanach-us-uxlc-27.7

python lab/training_data/build_tanach_us_uxlc_exact_verse_index.py \
  --archive build/tanach-us-uxlc-27.7/Tanach.xml.zip \
  --output-dir build/tanach-us-uxlc-27.7/exact-verse-index

python lab/training_data/validate_tanach_training_permission.py \
  --authorization lab/training_data/tanach_us_uxlc_authorization_2026-12-28.json \
  --output build/tanach-us-uxlc-27.7/rights-preflight.json

python lab/training_data/build_tanach_us_uxlc_corpus.py \
  --index build/tanach-us-uxlc-27.7/exact-verse-index/tanach_us_uxlc_exact_verse_index.jsonl \
  --blind-permissions lab/sentence_learning/blind_evaluation_source_permissions.json \
  --publisher-authorization lab/training_data/tanach_us_uxlc_authorization_2026-12-28.json \
  --project-preparation-authorization lab/training_data/tanach_us_uxlc_sft_dataset_preparation_approval_2026-12-28.json \
  --output-dir build/tanach-us-uxlc-corpus
```

הפקודות האחרונות יוצרות ומאמתות את המאגר בלבד. אין להריץ כאן סקריפט אימון.
