# שמירת מפתח והפצת בדיקה עיוורת — 28 בדצמבר 2026

## מצב המאגר
המאגר `kerenliron123-collab/GemachStationBuild` ציבורי. לכן כל Actions artifact שמתפרסם בו חייב להיחשב גלוי לכל מי שיכול לקרוא את המאגר. מפתח blind או דוח שממפה A/B ל-baseline/memory לא יועלו כטקסט גלוי.

## מה מותר להעביר למעריך
רק ארטיפקט `torah-blind-reviewer-package`, הכולל:
- `blind-review.html` — דף עברי שמציג את המקור ושתי הצעות A/B, ללא מזהה מקור, שם מודל או שיוך זרוע.
- `BLIND_REVIEW_INSTRUCTIONS.txt` — הוראות למילוי ולהפקת `blind-ratings.jsonl`.

אין להעביר למעריך את מפתח הפענוח, דוח הניסוי הפנימי, מסדי הנתונים, או ארטיפקטים פנימיים אחרים.

## שמירת מפתח פרטית
1. בעל המאגר מגדיר secret ב-GitHub: Settings → Secrets and variables → Actions → New repository secret.
2. שם הסוד: `TORAH_BLIND_MAPPING_PASSPHRASE`.
3. הסוד צריך להיות passphrase אקראי וחזק. אין לשמור אותו בקוד, במסמך, ב-commit או בלוג.
4. ה-workflow מצפין את דף המעריך ואת `blind-review-private-key.json` באותו פרופיל מאומת: AES-256-CBC, PBKDF2-HMAC-SHA256 ב-600,000 iterations ו-HMAC-SHA256. כל קובץ מקבל salt ו-IV אקראיים; רק מעטפות ciphertext מורשות לעלות כ-artifact.
5. אם secret אינו מוגדר, ה-workflow אינו מעלה מפתח; הוא מוחק את המפתח הגולמי ומדווח שהערכת הדירוג לא תוכל להתבצע עד להרצה חוזרת עם secret.

## פענוח מפתח המיפוי לבעל המאגר בלבד

שמור את הסוד במשתנה סביבה מקומי, ולא כטקסט קבוע בשורת הפקודה. המעטפת מאמתת HMAC לפני הפענוח; אין להשתמש ב-OpenSSL CBC ישירות:
```bash
read -s BLIND_MAPPING_PASSPHRASE
export BLIND_MAPPING_PASSPHRASE
python lab/sentence_learning/prepare_private_blind_page.py \
  --input blind-review-private-key.json.enc \
  --output blind-review-private-key.json \
  --passphrase-env BLIND_MAPPING_PASSPHRASE \
  --decrypt-raw
unset BLIND_MAPPING_PASSPHRASE
```
הפענוח נכשל לפני כתיבת plaintext אם התג אינו תקין או שהסיסמה שגויה. הקובץ המפוענח מכיל את מיפוי A/B; יש לשמור אותו מקומית בלבד ולמחוק אותו לאחר הפקת הדוח.

## הפקת scorecard אחרי קבלת דירוגים
```bash
python lab/sentence_learning/apply_blind_reviews.py \
  --ratings blind-ratings.jsonl \
  --key blind-review-private-key.json \
  --output blind-ratings-mapped.jsonl

python lab/sentence_learning/learning_scorecard.py \
  --input blind-ratings-mapped.jsonl \
  --output blind-quality-scorecard.json \
  --min-paired-sources 20 \
  --bootstrap-samples 10000
```

## שערי החלטה
- נדרשים לפחות 20 מקורות מזווגים מלאים ודירוג אנושי עיוור.
- נדרש שיפור ממוצע חיובי במדד quality_score.
- נדרש גבול תחתון חיובי ב-bootstrap 95% CI.
- גם אם שער האיכות יעבור, הוא אינו מהווה אישור להרצת אימון. אישור פרויקט נפרד ו-GPU preflight נפרד נדרשים.
- שום תהליך זה אינו משנה משקולות; כל ההצעות נותרות pending.

## עדכון שילוב מעל HEAD עדכני
- ה-workflow מעלה רק קובץ reviewer מוצפן ומפתח mapping מוצפן. שני הקבצים נוצרים באותו שלב ורק כאשר שני Secrets נפרדים מוגדרים.
- אם אחד משני הסודות חסר, קובצי plaintext נמחקים ולא מועלה אף Artifact של הערכה.
- שלב cleanup מסיר HTML/JSONL/מפתח גלויים מסביבת ה-runner.
- ההצפנה אינה מסתירה את עצם קיום הקובץ המוצפן במאגר ציבורי; מעבר המאגר ל-Private נדרש להגבלת הרשאות הורדה.
## תיקון אבטחה נוסף — אימות שלמות למפתח המיפוי
- מפתח A/B אינו מוצפן עוד ב-AES-CBC ללא MAC. הוא נארז במעטפת JSON ייעודית ומוצפן באותו פרופיל מאומת כמו דף המעריך: AES-256-CBC, PBKDF2-HMAC-SHA256 ב-600,000 איטרציות ו-HMAC-SHA256.
- המפתח נגזר באמצעות salt אקראי; IV אקראי; תג HMAC נבדק לפני כל פענוח. הקשר קריפטוגרפי נפרד (`TORAH-BLIND-MAPPING-V1`) מונע החלפה בין payload של reviewer ל-payload של mapping.
- פענוח מקומי מתבצע באמצעות `prepare_private_blind_page.py --decrypt-raw`; אין להשתמש ב-OpenSSL CBC ישיר ללא אימות.
- נוספו בדיקות round-trip, שינוי תג, סיסמה שגויה והפרדת הקשר. יש להמתין לאימות CI לפני שימוש ב-envelope החדש.

הצפנת מפתח המיפוי הבלתי-מאומתת של OpenSSL CBC הוסרה מה-workflow. אין להשתמש בארטיפקטים היסטוריים של מפתח CBC ללא HMAC; הפענוח הנוכחי בודק את תג HMAC לפני פענוח וכתיבת plaintext.
