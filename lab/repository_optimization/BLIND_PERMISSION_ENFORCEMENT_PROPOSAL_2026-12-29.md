# הצעת תיקון: אכיפת הרשאת Blind לפני יצירת חבילת הערכה

תאריך: 29.12.2026. בדיקת קוד לקריאה בלבד ב-torah-lab-stage-c, ראש 2e73748ad7f25fe70da45b4dad7d2bc32f59dc34.

## ממצא

נמצאה אי-התאמה בין מודל ההרשאות לבין שכבת הכנת ההערכה העיוורת:

1. ב-run_multi_source_memory_experiment.py, פונקציית select_approved_records (בערך שורות 57–163) בוחרת מקורות על בסיס runtime_retrieval_allowed ומוודאת שההרשאה היא read_only_exact_source_retrieval. זה מתאים לניסוי זיכרון/שליפה.
2. בפלט _build_report (בערך שורות 190–205), הדוח שומר permission_id, approval_id, source_id, usage_scope ודגלי אימון, אך אינו משמר blind_evaluation_allowed או private_blind_holdout_eligible.
3. prepare_blind_review.py, build_blind_packet (מתחיל בערך בשורה 49), קורא דוחות ניסוי ומאמת זוגיות, source fingerprint, מודל, גרסת prompt, strict fidelity ושתי זרועות. אין לו פרמטר או מקור נתונים של הרשאת הערכה עיוורת; הוא אינו בודק את permission_id או SHA של הרשאת Blind.
4. test_blind_review.py בודק הסתרת שיוך A/B, שחזוריות, זוגות, strict fidelity ונתונים חלקיים. לא נמצאו בו מבחני דחייה למקור עם הרשאת read-only בלבד, הרשאה חסרה או public_test_overlap.
5. blind-private-eval-tests.yml מריץ קומפילציה ובדיקות חבילת Blind/הצפנה. הוא אינו בודק כרגע שרשרת הרשאה למקור.
6. workflow ההרצה הכבד torah-dictalm-sentence-smoke.yml מושבת באמצעות if: false. לכן לא זוהתה הרצה אוטומטית פעילה שיוצרת Blind ממקורות ללא הרשאת Blind; מדובר בפער הגנתי לקראת הפעלה ידנית או הפעלה עתידית.

## מדוע זה חשוב כרגע

כל 19 הרשאות השליפה הפעילות ב-stage-c מסומנות blind_evaluation_allowed=false ו-private_blind_holdout_eligible=false. לכן אף אחת מהן אינה מורשית כרגע לשמש מקור ל-holdout או להערכה עיוורת. העובדה שניתן לשלוף את נוסח המקור לקריאה בלבד אינה מתירה לכלול אותו בדף מעריך או בחבילת Blind.

## תיקון מומלץ למסלול האורכי

### 1. מקור הרשאה נפרד

ליצור מרשם נפרד ל-Blind/holdout, ולא להרחיב בשקט את runtime_memory_permissions.jsonl. כל הרשאה תכיל לפחות:

- permission_id, approval_id ו-source_id ייחודיים.
- source_text_sha256 מדויק התואם לאישור המקור.
- blind_evaluation_allowed=true רק לאחר אישור מפורש נפרד.
- private_blind_holdout_eligible=true רק לאחר אישור מפורש ל-holdout פרטי.
- public_test_overlap=false; מקור שחופף למבחן ציבורי יידחה מ-holdout פרטי.
- permission_status=approved, תאריך, מאשר, scope וראיית אישור.
- דגלי SFT/LoRA/שכתוב/עדכון משקולות נשארים false אלא אם אושרו בנפרד; הרשאת Blind אינה הרשאת אימון.

### 2. העברת מטא-נתוני הרשאה בדוחות

להוסיף לדוח הניסוי עבור כל מקור את מזהי הרשאת השליפה, הרשאת Blind, source_id, approval_id ו-source_text_sha256. אין להסתפק ב-usage_scope בלבד. לשמור false מפורש כאשר אין הרשאת Blind.

### 3. חסימה בתוך build_blind_packet

לדרוש קובץ הרשאות Blind או provider validator ייעודי. לכל מקור בדוח:

- חייבת להיות הרשאת Blind יחידה ומאושרת לפי approval_id ו-source_id.
- ה-SHA-256 של source_text חייב להתאים להרשאה ולאישור המקור.
- blind_evaluation_allowed וגם private_blind_holdout_eligible חייבים להיות true.
- public_test_overlap חייב להיות false.
- חסר, כפילות, mismatch או שדה חסר גורמים לכשל fail-closed לפני כתיבת packet או key.
- הרשאת read_only_exact_source_retrieval לבדה אינה מספיקה ואינה מומרת אוטומטית להרשאת Blind.

### 4. שכבת בדיקות

להוסיף ל-test_blind_review.py ול-workflow blind-private-eval-tests.yml לפחות את מקרי הבדיקה הבאים:

1. דוח עם הרשאת read-only בלבד נדחה.
2. מקור עם blind_evaluation_allowed=false נדחה.
3. מקור עם private_blind_holdout_eligible=false נדחה.
4. מקור עם public_test_overlap=true נדחה.
5. permission_id/approval_id/source_id חסרים או כפולים נדחים.
6. SHA שונה בין source_text, אישור והרשאת Blind נדחה.
7. הרשאת Blind תקינה, מפורשת וחד-חד-ערכית מתקבלת; packet למעריך עדיין אינו חושף זרוע A/B או את מפתח המיפוי.
8. apply_blind_reviews מקבל רק מפתח שנוצר אחרי אימות הרשאות, ומוודא שמזהי ההרשאה וה-SHA נשמרים במטא-נתוני המחקר.

### 5. התנהגות תפעולית

- להשאיר את workflow הכבד מושבת עד שהוולידטור והבדיקות החדשות יעברו.
- לא ליצור partial packet ממקור שאינו מורשה. 'אבחוני' אינו פטור מהרשאה.
- לא לפתוח answer key או מפתח מיפוי במהלך בדיקת ההרשאות.
- לשמור הצפנה, הפרדת סודות וערוץ מסירה נפרד למעריך כפי שכבר מתועד.

## גבולות ההצעה

זהו מסמך proposal בלבד בענף torah-lab-repo-optimization. לא שונו קוד, הרשאות, workflow, מפתחות או נתונים ב-stage-c. אין כאן מתן הרשאה למקור כלשהו. בעל המסלול האורכי צריך לאמץ ולממש את השינוי בענף שלו לאחר סקירה.

## סטטוס יישום ו-gap שנותר — 29.12.2026

הפער המקורי של היעדר הרשאת Blind נפתר ב-stage-c: נוספו מרשם הרשאות נפרד, validator fail-closed ודרישת הרשאה לכל מקור בתוך build_blind_packet. לאחר תיקון באג העתקת metadata לשתי זרועות הזוג, CI הצליח: 24/24 בדיקות Blind, 301/301 Python ו-95/95 Node.

עם זאת, נמצא פער נוסף: ה-validator בודק public_test_overlap, SHA ו-scope, אך אינו בודק אם התוכן כבר קיים ב-train או validation. audit על 17 ההרשאות הפעילות מצא 13 חפיפות ו-4 מקורות ללא חפיפה שנמצאה. לכן ההצעה המקורית נחשבת מיושמת, אך נשארה דרישת המשך: split-isolation check fail-closed לפני private holdout eligibility ולפני packet. פרטי הממצא: BLIND_HOLDOUT_SPLIT_COLLISION_AUDIT_2026-12-29.md.