# קליטת דירוגים עיוורים — 31 בדצמבר 2026

## חומרים למדרגים
- חבילת ההשוואה: 40 מועמדים עבור 20 זוגות.
- כל מדרג עובד על עותק עצמאי של טופס ה־XLSX ומזין מזהה מדרג קבוע.
- אין לשנות blind_id, pair_code, תווית A/B, מראה מקום או טקסט.
- יש להשלים את כל 40 השורות. לכל שורה יש למלא faithfulness, clarity, terminology (1–5), approved (true/false), edits_required (מספר שלם שאינו שלילי).
- מומלץ לפחות שני מדרגים עצמאיים; כל מדרג מגיש קובץ נפרד. אין לאחד קבצים ולשנות מזהים ידנית.

## שער קליטה
הסקריפט `validate_blind_ratings.py` בודק את חבילת המקור ואת כל הקבצים לפני פתיחת מפתח ההסוואה:
```bash
python lab/sentence_learning/validate_blind_ratings.py \
  --packet blind-review-packet.jsonl \
  --ratings reviewer-01.jsonl \
  --ratings reviewer-02.jsonl \
  --output blind-ratings-validated.jsonl \
  --report blind-ratings-validation.json
```

הבדיקה דורשת:
- בדיוק 20 זוגות ו־40 מזהים עיוורים ייחודיים בחבילה.
- שתי תוויות A/B בכל זוג, עם אותו מקור ומראה מקום.
- קובץ מלא של 40 דירוגים לכל מדרג, כל blind_id בדיוק פעם אחת.
- מזהה מדרג יחיד בכל קובץ, ושני מזהי מדרגים שונים לפחות.
- ציונים בטווחים ובסוגי הנתונים שנקבעו.

הסקריפט אינו קורא את מפתח ההתאמה, אינו חושף זרועות ואינו מחשב איכות.

## עיבוד אחרי נעילת הדירוגים בלבד
רק לאחר שהתקבלו כל ההגשות, אומתו, וננעלה גרסת הדירוגים:
```bash
python lab/sentence_learning/apply_blind_reviews.py \
  --ratings blind-ratings-validated.jsonl \
  --key <PRIVATE_MAPPING_KEY.json> \
  --output mapped-blind-ratings.jsonl

python lab/sentence_learning/learning_scorecard.py \
  --input mapped-blind-ratings.jsonl \
  --output learning-scorecard.json \
  --min-paired-sources 20 \
  --bootstrap-samples 4000
```

מפתח ההתאמה הוא פרטי: אין להעביר אותו למדרגים, לצרף אותו לחבילת הדירוג או לפרסם אותו ב־GitHub. אין להריץ את שלב המיפוי לפני נעילת הדירוגים.

## סטטוס
נכון ל־31 בדצמבר 2026, חבילת 20 הזוגות הוכנה, אך עדיין לא התקבלו דירוגים אנושיים. שער איכות נשאר סגור עד לקליטת דירוגים תקינים וחישוב רווח סמך 95% עם גבול תחתון חיובי. אין להסיק הצלחת איכות מעצם השלמת 20 הזוגות.
