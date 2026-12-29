# כלי audit חוזר לחפיפות בין חלוקות — 29.12.2026

## מטרה
הכלי audit_split_content_collisions.py מאפשר להריץ מחדש בדיקת חפיפת תוכן בין train, validation ומבחן עיוור לפני שימוש בהערכת איכות. הוא נועד למסלול המחקר; הוא אינו בונה קורפוס, אינו משנה נתונים ואינו חלק מ-workflow פעיל.

## הגנה על blind
- קלט blind הוא קובץ השאלות בלבד (questions.jsonl), לא מפתח תשובות. הכלי תומך גם במעטפת ZIP חיצונית של GitHub שמכילה ZIP פנימי בשם torah-blind-test-questions.zip.
- הכלי בודק רק שאלות מסוג reference_lookup_exact_excerpt, שבהן הקטע עצמו מופיע בתוך נוסח השאלה.
- שאלות verbatim_retrieval_exact_reference מכילות מראה מקום ולא את נוסח המקור, ולכן אינן משמשות לבדיקת חפיפת קטעים.
- עבור תוצאת blind נשמר question_id בלבד. הכלי אינו מחפש או טוען record_id, תשובות, מפתחות מיפוי, סודות או טקסט תשובה צפוי.
- שם קובץ שמזוהה בבירור כ-answer key נדחה. בתוך ZIP ישיר או ZIP פנימי נפתח רק questions.jsonl; שום member אחר, ובפרט answer_key, אינו מפוענח או נקרא.

## נרמול
1. Unicode NFKC.
2. פענוח HTML entities.
3. lowercase.
4. הסרת תווי Unicode מסוג Mark (לרבות ניקוד וטעמים).
5. המרת punctuation וסמלים לרווח.
6. איחוד whitespace.

בנוסף מחושב SHA-256 על הטקסט הגולמי כפי שהופיע בקלט, בלי נרמול. לכן הדוח מפריד בין התאמה גולמית מלאה לבין חפיפה לאחר נרמול. התאמה מנורמלת אינה הוכחה לאותו מקור או לדליפת אותו record; נוסחאות חוזרות וטקסטים מקבילים עשויים להיות תקינים. התאמות קצרות מ־30 תווים מסומנות לבדיקה אנושית.

## קבצים וקלטים
- --train: קובץ train או ZIP המכיל member יחיד בשם train.jsonl או train.jsonl.gz.
- --validation: קובץ validation או ZIP המכיל member יחיד בשם validation.jsonl או validation.jsonl.gz.
- --blind-questions: קובץ שאלות JSONL או ZIP המכיל member יחיד בשם questions.jsonl.

ב־ZIP המשותף של train/validation ניתן להפנות את שני הארגומנטים לאותו קובץ; הכלי בוחר את ה-member לפי סוג החלוקה.

## הפעלה
~~~bash
python lab/repository_optimization/audit_split_content_collisions.py \
  --train artifacts/torah-training-validation.zip \
  --validation artifacts/torah-training-validation.zip \
  --blind-questions artifacts/torah-blind-test-questions.zip \
  --out-json audit/split-collisions.json \
  --out-md audit/split-collisions.md
~~~

הפעלה עם --fail-on-cross-split-collisions תחזיר exit code 2 כאשר נמצאה חפיפה מנורמלת בין חלוקות. אין לחבר flag זה ל-CI/חסם אימון לפני החלטת המסלול האורכי לגבי טיפול בנוסחאות מקבילות, כפילויות לגיטימיות וחריגים קצרים.

## שחזור מול Artifacts מ־26.12.2026
| מדד | תוצאה |
|---|---:|
| train | 101,539 |
| validation | 12,480 |
| שאלות blind מסוג excerpt שנבדקו | 12,326 |
| train ↔ validation — התאמות מנורמלות | 10 |
| train ↔ blind — התאמות מנורמלות | 7 |
| validation ↔ blind — התאמות מנורמלות | 1 |
| התאמות SHA של טקסט גולמי בין חלוקות | 0 בכל המעברים |
| קבוצות כפילות מנורמלת בתוך train | 35 |
| קבוצות כפילות מנורמלת בתוך validation / blind | 0 / 0 |

נמצאו 8 שאלות excerpt עיוורות בעלות קטע זהה לאחר נרמול לקטע ב־train או validation. יש לספור אותן כשמונה שאלות excerpt מושפעות, לא 16: לכל רשומה קיימת גם שאלת reference-only, אך היא אינה מכילה את אותו קטע ולכן אינה חפיפת טקסט בבדיקה זו.

זמן ריצה בשחזור מול מעטפת ה־ZIP המקורית של GitHub: 15.79 שניות; peak RSS ‏266,700 KB (כ־260.4 MiB). אלו נתוני ריצה אחת על Artifacts אלה, לא התחייבות לביצועים בסביבה אחרת.

דוח שחזור קריא: SPLIT_COLLISION_AUDIT_REPRODUCTION_2026-12-29.md.

## מגבלות
- הכלי בודק equality לאחר נרמול, לא דמיון סמנטי או fuzzy matching.
- blind question prompt עשוי לכלול עיצוב או נוסח הוראה אחר בעתיד; parser מצפה לקטע אחרי שורת ההוראה הראשונה. יש להוסיף test כאשר פורמט השאלה משתנה.
- מראי המקום מוצגים כפי שסופקו ברשומות המקור. ה-tool אינו מאמת מהדורה או locator; רשומות schema_derived_unverified נשארות לא מאומתות.
- הריצה ההיסטורית אינה מייצגת אישור לשימוש במקורות, להרשאת הערכה או להרשאת אימון.
- הכלי אינו משנה את ה־Artifacts, workflow, source approvals, train/validation/test, secrets או model weights.

## תוצאות בדיקות תוכנה
בתיקיית lab/repository_optimization להריץ:
cd lab/repository_optimization && python -m unittest -v test_audit_split_content_collisions.py
9 בדיקות עברו: נרמול ניקוד/טעמים, NFKC ו־HTML entities, שמירת גבולות מילים, JSONL.GZ, ZIP blind ישיר, ZIP חיצוני עם ZIP פנימי, הוכחה שקובץ answer_key לא מפוענח, דחיית קובץ answer key, וזיהוי חפיפות בין חלוקות.
