# מעבדת ניסוח ולמידה מצטברת — ניסוי מחקרי

המודול נפרד ממסלול זיהוי הדיבור ומקובצי הייצור. הוא מעביר לעורך שיטות עבודה מסודרות:
יצירת כמה חלופות, ביקורת נפרדת, ניקוד לשוני אופציונלי, החלטה אנושית וזיכרון גרסאות מצטבר.

## חלוקת תפקידים

1. **DictaLM 3.0 1.7B Instruct** — מודל עברי מחולל שמציע חלופות על בסיס טקסט שהמשתמש סיפק.
2. **hebrew-gimmel-model הקיים** — אפשר לצרף אותו כמודד pseudo-likelihood של שטף/סבירות לשונית. הציון אינו בדיקת משמעות ואינו אישור.
3. **בקרת שימור משמעות** — המודל מתבקש לסמן תוספת, השמטה או שינוי מונח. זהו דוח עזר בלבד.
4. **אישור אנושי** — רק אדם יכול להעביר גרסה מ-pending ל-approved.
5. **זיכרון** — SQLite שומר כל גרסה בנפרד. גרסה חדשה אינה מוחקת קודמת. רק גרסאות מאושרות נכנסות לייצוא.

המערכת לא יוצרת מקורות או תוכן תורני חדש. היא עוסקת בניסוח מחדש של טקסט שסופק, ושומרת על מקור/הקשר כדי לא לערבב נוסחים.

## הפעלת מחולל עברי מקומי ב-Windows

המודול משתמש בממשק OpenAI-compatible מקומי, כברירת מחדל:
http://127.0.0.1:8080/v1/chat/completions

אפשר להשתמש ב-llama.cpp ולהגיש מודל GGUF מקומי. מודל ניסוי מוצע:
dicta-il/DictaLM-3.0-1.7B-Thinking-GGUF:Q4_K_M

לפי כרטיס המודל ב-Hugging Face אפשר להתקין llama.cpp באמצעות WinGet ולהפעיל שרת מקומי. יש גם מודל Instruct רשמי בגודל 1.7B; אפשר לחבר כל שרת שתואם לממשק Chat Completions.

דוגמה להתקנה ולהפעלה ב-Windows:

    winget install llama.cpp
    llama serve -hf dicta-il/DictaLM-3.0-1.7B-Thinking-GGUF:Q4_K_M --port 8080

המודל והשרת מורדים ומופעלים במחשב המקומי; אין צורך לשלוח את טקסטי המקור לשרת מרוחק. כברירת מחדל הקוד חוסם endpoint שאינו localhost. הפעלה מרחוק דורשת --allow-remote מפורש.

## שימוש

מתוך תיקיית המאגר:

    python lab/sentence_learning/sentence_lab.py propose --text "הדבק כאן משפט מקור שסיפקת" --domain gemara --source-ref "מראה מקום שהמשתמש מסר" --count 4

הפקודה מחזירה מספרי גרסאות. כל הצעה נשמרת כ-pending ואינה נחשבת מאושרת.

להציג הצעות שממתינות לבדיקה:

    python lab/sentence_learning/sentence_lab.py list --status pending

לאשר או לדחות:

    python lab/sentence_learning/sentence_lab.py approve --id 1 --approved-by reviewer
    python lab/sentence_learning/sentence_lab.py reject --id 2 --rejected-by reviewer --reason "שינוי משמעות"

לייצא רק נוסחים שאושרו:

    python lab/sentence_learning/sentence_lab.py export --output data/approved_sentence_pairs.jsonl

אפשר לחבר את חבילת Gimmel המקומית לציון לשוני משני:

    python lab/sentence_learning/sentence_lab.py propose --text "טקסט מקור" --domain gemara --gimmel-dir "models/hebrew-gimmel-model"

## עקרונות בטיחות ומדידה

- המודל אינו מאשר את עצמו.
- ציון Gimmel אינו מוכיח משמעות או נכונות.
- ביקורת המודל אינה ביקורת בלתי תלויה אם אותו מודל משמש ליצירה ולביקורת.
- אין אימון מחדש אוטומטי של משקלי DictaLM או Gimmel.
- קובץ ה-JSONL המאושר הוא בסיס נתונים לבדיקת fine-tuning עתידית, אחרי יצירת סט אימות נפרד.
- יש למדוד שיעור אישור אנושי, שיעור תיקון ידני, שינויים במונחי מפתח, זמן עריכה, ושיעור דחייה לפי סוג טקסט.
- אין להשתמש בנתוני מבחן נעולים לצורך יצירת הצעות, בחירת ספים או אימון.

## בדיקות

    cd lab/sentence_learning
    python -m unittest -v

המודול אינו מחובר עדיין למסך הייצור של העורך. בשלב זה הוא מעבדת ניסוי נפרדת, עם API שניתן לשלב לאחר אישור התוצאות.
