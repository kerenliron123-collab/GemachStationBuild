# שמירת מפתח והפצת בדיקה עיוורת — 28 בדצמבר 2026

## מצב המאגר
המאגר `kerenliron123-collab/GemachStationBuild` ציבורי. לכן כל Actions artifact שמתפרסם בו חייב להיחשב גלוי לכל מי שיכול לקרוא את המאגר. מפתח blind או דוח שממפה A/B ל-baseline/memory לא יועלו כטקסט גלוי.

## מה מותר להעביר למעריך
רק את הקובץ המוצפן `blind-reviewer-access.html`. המעריך מקבל את סיסמתו בערוץ נפרד, פותח את הקובץ מקומית, מדרג את A ואת B, ומוריד `blind-ratings.jsonl`.

אין להעביר למעריך את מפתח המיפוי, סיסמת המיפוי, דוח הניסוי הפנימי או מסדי הנתונים. אין להעלות דף HTML או JSONL גלויים ל-repository ציבורי.

## שני Secrets נפרדים — חובה לפני הפקת חבילת הערכה
ב-GitHub: Settings → Secrets and variables → Actions → New repository secret.

1. `TORAH_BLIND_REVIEWER_PASSPHRASE` — סיסמה אקראית חזקה באורך 20 תווים לפחות; מיועדת להצפנת דף המעריך. את הסיסמה מוסרים למעריך בערוץ נפרד.
2. `TORAH_BLIND_MAPPING_PASSPHRASE` — סוד נפרד, לבעל הפרויקט בלבד. הוא מצפין את מיפוי A/B ל-baseline/memory.

אין להשתמש באותה סיסמה לשני התפקידים. אין לשמור סיסמאות בקוד, במסמך, ב-commit או בלוג. שני הסודות חייבים להיות מוגדרים יחד; אם אחד מהם חסר, ה-workflow מוחק את קובצי ה-plaintext ואינו מעלה אף אחד משני ה-artifacts.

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

## אימות אחרון — 28 בדצמבר 2026
- CI [52387258659](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52387258659) הסתיים SUCCESS: 19/19 בדיקות עברו ב-2.709 שניות.
- נבדקו הצפנת דף המעריך, מעטפת מיפוי מאומתת עם HMAC, דחיית תג ששונה, דחיית סיסמה שגויה, הפרדת הקשרי ההצפנה, seed אקראי, ותקינות תו NUL המשותף ל-Python ול-WebCrypto.
- בדיקת Chromium מלאה הושלמה בהצלחה ב-run [52388183584](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52388183584): פתיחת קובץ מקומי מוצפן, סירוב לסיסמה שגויה, פענוח WebCrypto בסיסמה נכונה, מילוי כל הדירוגים והורדת JSONL. זו בדיקת זרימת תוכנה עם נתוני בדיקה, לא דירוג של 21 המקורות האמיתיים.
- ערכי שני ה-Secrets אינם ניתנים לקריאה דרך החיבור המחובר; אין אישור שהם הוגדרו. יש להגדירם ידנית ב-GitHub לפני הרצת ניסוי.
- המאגר נשאר Public. ה-artifacts המוצפנים גלויים להורדה אך תוכנם מוגן בסיסמה; העברת Visibility ל-Private דרושה להגבלת ההורדה ברמת GitHub.
## בדיקת דפדפן מלאה — נוספה ל-CI
- נוסף test ייעודי שמפעיל Chromium במצב headless ופותח את קובץ המעריך כקובץ מקומי `file://`, ללא שרת או שירות חיצוני.
- הבדיקה מוודאת שתוכן המקור וההצעות אינו גלוי לפני פתיחה, שסיסמה שגויה נדחית, ושסיסמה נכונה מפענחת את הדף באמצעות WebCrypto.
- הבדיקה ממלאת את כל שדות הדירוג עבור A ו-B, מאשרת שהכפתור מופעל, ומוודאת שההורדה `blind-ratings.jsonl` מכילה שני דירוגים תקינים בלבד ללא מיפוי הזרועות.
- Playwright מקובע לגרסה 1.66.1; התקנת Chromium ובדיקת הדפדפן הן job נפרד מהבדיקות המהירות. פרטי הגרסה והרישוי: PyPI, גרסה 1.66.1 שפורסמה ב-18 בדצמבר 2026. <https://pypi.org/project/playwright/1.66.1/>
- ה-job `browser-test` ו-job היחידה הסתיימו שניהם SUCCESS; שער המימוש הטכני של דף המעריך עובר. שער האיכות האנושי נשאר נפרד וסגור.


## תוצאת Chromium מאומתת — 28 בדצמבר 2026
- ריצה [52388183584](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52388183584) הסתיימה SUCCESS בשני jobs: `test` ו-`browser-test`.
- Chromium פתח את הקובץ המוצפן מקומית ללא שרת. מחרוזות המקור והמועמדים לא הופיעו לפני פתיחה; סיסמה שגויה נדחתה; סיסמה נכונה פתחה את הדף דרך WebCrypto.
- כל שדות A/B מולאו, כפתור ההורדה הופעל, וקובץ `blind-ratings.jsonl` הורד ונבדק: שני דירוגים, מזהי המעריך נכונים, אין שדה `arm` ואין מיפוי זרועות.
- זה מאשר את הזרימה הטכנית עם נתוני בדיקה בלבד. הוא אינו מחליף יצירת חבילת 21 המקורות, שני Secrets בפועל או דירוג אנושי.
