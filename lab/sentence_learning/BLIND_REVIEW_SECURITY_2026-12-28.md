# שמירת פרטיות בבדיקה עיוורת — 28 בדצמבר 2026

## מצב המאגר
המאגר `kerenliron123-collab/GemachStationBuild` ציבורי. לכן כל Actions artifact גלוי לקוראי המאגר, גם אם שמו כולל "reviewer-only". אין להעלות אליו דף הערכה, נוסח מועמדים, מפתח או שיוך זרועות בטקסט גלוי.

## שני סודות נפרדים — חובה לפני הפקת חבילת הערכה
ב-GitHub: Settings → Secrets and variables → Actions → New repository secret.

1. `TORAH_BLIND_REVIEWER_PASSPHRASE` — סיסמה אקראית חזקה באורך 20 תווים לפחות. היא מגינה על דף ההערכה שהמעריך פותח. יש למסור אותה למעריך בערוץ נפרד.
2. `TORAH_BLIND_MAPPING_PASSPHRASE` — סוד נפרד, לבעל הפרויקט בלבד. הוא מצפין את קובץ המיפוי A/B ל-baseline/memory.

אין להשתמש באותה סיסמה לשני התפקידים. אין לשמור סיסמאות בקוד, במסמך, ב-commit או בלוג.

## מה מותר להעלות למאגר הציבורי
- רק `blind-reviewer-access.html` כשהוא מוצפן ב-AES-256-CBC, עם מפתח שנגזר מ-PBKDF2-HMAC-SHA256 ומאומת ב-HMAC-SHA256.
- רק `blind-review-private-key.json.enc` כשהוא מוצפן ב-AES-256-CBC + PBKDF2, ונגיש לפענוח לבעל הסוד בלבד.

לא מעלים HTML גלוי, JSONL של החבילה, דוח ניסוי, מסדי נתונים, או מפתח מיפוי גולמי. אם אחד הסודות חסר, קובץ ההערכה המתאים נמחק מסביבת ה-runner ולא מועלה.

## אקראיות A/B
כל הפקה רגילה יוצרת seed חדש ואקראי בן 256 סיביות באמצעות מחולל אקראיות קריפטוגרפי. ה-seed נרשם רק בתוך קובץ המיפוי הפרטי המוצפן. האפשרות `--seed` נשארת לצורכי בדיקות יחידה ושחזור מבוקר בלבד; אין להעביר אותה בהרצת הערכה אמיתית.

## תהליך הערכה
1. להפיק חבילת A/B מוצפנת.
2. למסור למעריך את קובץ ה-HTML המוצפן ואת סיסמת המעריך בערוץ נפרד. אין למסור לו את סוד המיפוי.
3. המעריך פותח את הקובץ בדפדפן, מזין סיסמה, מדרג כל מועמד בנפרד ומוריד `blind-ratings.jsonl`.
4. רק לאחר שהדירוגים ננעלו, בעל הפרויקט מפענח את מפתח המיפוי במחשב מקומי, ממפה את הדירוגים ומפיק scorecard.

## פענוח מפתח המיפוי לבעל הפרויקט בלבד
מפתח המיפוי מוצפן בנפרד מדף המעריך, עם סיסמה אחרת, PBKDF2-HMAC-SHA256 (600,000 איטרציות), AES-256-CBC ו-HMAC-SHA256. נוסף גם הקשר קריפטוגרפי ייעודי `TORAH-BLIND-MAPPING-V1`, כך שקובץ מיפוי לא יתקבל בטעות כקובץ דף מעריך.

שמור את הסוד במשתנה סביבה מקומי, ולא כטקסט קבוע בשורת הפקודה:
```bash
read -s TORAH_BLIND_MAPPING_PASSPHRASE
export TORAH_BLIND_MAPPING_PASSPHRASE
python - <<'PY'
import json, os
from pathlib import Path
from prepare_private_blind_page import MAPPING_CONTEXT, decrypt_payload

encrypted = json.loads(Path("blind-review-private-key.json.enc").read_text(encoding="utf-8"))
plaintext = decrypt_payload(
    encrypted,
    os.environ["TORAH_BLIND_MAPPING_PASSPHRASE"],
    context=MAPPING_CONTEXT,
)
target = Path("blind-review-private-key.json")
target.write_bytes(plaintext)
try:
    os.chmod(target, 0o600)
except OSError:
    pass
print("Owner mapping decrypted and authenticated locally.")
PY
unset TORAH_BLIND_MAPPING_PASSPHRASE
```
הפענוח מאמת HMAC לפני ניסיון AES. אם הסיסמה שגויה, ההקשר אינו מתאים או הקובץ שונה — הפענוח נעצר. הקובץ המפוענח מכיל את מיפוי A/B ואת ה-seed; יש לשמור אותו מקומית בלבד ולמחוק לאחר הפקת הדוח.

## שערי החלטה
- נדרשים לפחות 20 מקורות מזווגים מלאים ודירוג אנושי עיוור.
- נדרש שיפור ממוצע חיובי במדד quality_score.
- נדרש גבול תחתון חיובי ב-bootstrap 95% CI.
- שער איכות שעבר אינו אישור להרצת אימון. אישור פרויקט נפרד ובדיקת GPU נפרדת עדיין נדרשים.
- שום תהליך זה אינו משנה משקולות; כל ההצעות נשארות pending.


## הבהרה חשובה — מאגר ציבורי לעומת מאגר פרטי
ההצפנה מגינה על תוכן הקובץ, אך אינה משנה את הרשאות המאגר: כל אדם עדיין יכול לראות ולהוריד את הארטיפקט המוצפן. הסיסמה אינה כלולה בו. זו הגנה קריפטוגרפית על הסודיות, לא בקרת גישה של GitHub. לפרטיות מלאה ברמת GitHub יש להפוך את המאגר לפרטי דרך הגדרות GitHub (פעולה שלא בוצעה במסגרת השינוי הזה).

ה-workflow נסגר כעת אם אחד משני ה-Secrets חסר: לא יועלה דף הערכה מוצפן ללא מפתח מיפוי שמור, ולא יועלה מפתח בלי שהדף המוצפן הופק.


## אימות מימוש
- בדיקת CI [52384902128](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52384902128) — SUCCESS; 14/14 בדיקות עברו.
- בדיקת AES-CBC round-trip מול OpenSSL ותג HMAC עברה; wrapper HTML אינו כולל מחרוזות בדיקה מהמקור או מהמועמד.
- בדיקת default seed אקראי 256-bit עברה; הזרע כלול רק במפתח המיפוי הפרטי.
- שני Secrets נפרדים נדרשים יחד; workflow לא יעלה דף מעריך אם אחד חסר.
- טרם נבדק פתיחה ידנית בדפדפן של קובץ מוצפן שהופק בפועל; בדיקות CI מאמתות את ההצפנה/פענוח בממשק הקריפטוגרפי ואת מבנה ה-wrapper, לא בדיקת UX חיה ב-Chrome.


## בדיקת תאימות לדפדפן — 29 בדצמבר 2026
נוספה בדיקת WebCrypto באמצעות Node.js WebCrypto API: היא מייצרת payload ב-Python/OpenSSL, מאמתת את HMAC בדומה לדפדפן, מפענחת AES-CBC ובודקת שה-HTML שהתקבל זהה לבייטים המקוריים לאחר UTF-8. הבדיקה אינה משתמשת בטקסט תורני אמיתי או בסודות הפרויקט. היא בודקת תאימות קריפטוגרפית בין היצרן למימוש הלקוח, אך אינה תחליף לבדיקה ידנית של UX ב-Chrome.


## אימות מפתח מיפוי — 29 בדצמבר 2026
נוספה בדיקת round-trip למפתח המיפוי עם הקשר נפרד `TORAH-BLIND-MAPPING-V1`, HMAC-SHA256, דחיית סיסמה שגויה ודחיית שינוי ciphertext לפני פענוח. שתי סיסמאות שונות נדרשות בשלב ההפקה; אין להעלות plaintext או מפתח גלוי לארטיפקט.
