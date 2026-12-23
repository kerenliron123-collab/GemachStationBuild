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

מודל ברירת המחדל בקוד הוא DictaLM-3.0-1.7B-Instruct הרשמי של DICTA. הוא זמין בגרסה מלאה, ויש גם המרת GGUF של צד שלישי למודל Instruct, בגודל כ-1.11GB ב-Q4_K_M. ההמרה אינה פרסום רשמי של DICTA, ולכן יש לתעד את מקור הקובץ ואת בדיקת ה-hash בהורדה.

דוגמה להפעלת גרסת GGUF המומרת ב-Windows:

    winget install llama.cpp
    llama serve -hf Aminadaven/DictaLM-3.0-1.7B-Instruct-GGUF:Q4_K_M --alias dicta-il/DictaLM-3.0-1.7B-Instruct --port 8080

אם משתמשים בשרת או במודל אחר, מעבירים את שם המודל המתאים באמצעות --model ואת הכתובת באמצעות --endpoint. כרטיסי המודל מציינים תמיכה ב-Hebrew, משימת Text Generation ורישיון Apache 2.0 למודל המקורי.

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

אפשר גם להפעיל מודל שני בתפקיד מבקר, בנפרד ממודל שמציע את הניסוחים:

    python lab/sentence_learning/sentence_lab.py propose --text "טקסט מקור" --domain gemara --review-model "review-model-name" --review-endpoint "http://127.0.0.1:8090/v1/chat/completions"

אם לא מוגדר מודל שני, אותו מודל מבצע גם הצעה וגם ביקורת, והדוח מציין שהביקורת אינה בלתי תלויה.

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


## הוכחת למידה מצטברת — שלב עדיפות ראשון

הבדיקה `test_approved_memory_is_injected_into_the_next_generation_round` מדמה שני סבבי יצירה:
בסבב הראשון אין זיכרון; לאחר אישור אנושי של גרסה, הסבב השני חייב לקבל את אותה גרסה כהקשר.
זו הוכחה של זרימת הזיכרון בתוכנה בלבד, ולא הוכחה שהניסוח השתפר איכותית.

לניסוי איכות אמיתי יש להשוות, על אותם טקסטי מקור ובאותו מודל:
- מסלול בסיס ללא דוגמאות מאושרות.
- מסלול עם דוגמאות שאושרו בעבר לאותו מקור והקשר.
- הערכה עיוורת על ידי בודק אנושי שאינו יודע מאיזה מסלול התקבלה כל תוצאה.
- מדדים נפרדים: נאמנות למקור, שמירת מונחים, בהירות, מספר תיקונים אנושיים ושיעור אישור.
- חלוקה מראש לסט פיתוח וסט בדיקה שלא משמש לבחירת ניסוח או לשינוי פרומפט.

אין להכריז על שיפור עד שמתקבלת תוצאה חוזרת ועקבית על סט בדיקה שלא שימש את המערכת ללמידה. אישור אנושי של משפט הוא זיכרון ניסוח, ולא אימון מחדש של משקולות המודל.


## ניסוי שיתוף פעולה בין DictaLM ל-Gimmel

הקובץ `expanded_test_sources.jsonl` כולל חמישה מקורות ניסוי — אחד לכל תחום: תנ״ך, בבלי, ירושלמי, רמב״ם ושולחן ערוך. הם נשמרים כנתוני ניסוי ולא כאישורים אנושיים.

הרצה:
```bash
python lab/sentence_learning/run_source_batch.py \
  --sources lab/sentence_learning/expanded_test_sources.jsonl \
  --db smoke/torah-five-domain.sqlite3 \
  --output torah-five-domain-model-collaboration.json \
  --endpoint http://127.0.0.1:8080/v1/chat/completions \
  --model dicta-il/DictaLM-3.0-1.7B-Instruct \
  --gimmel-dir models/gimmel
```

DictaLM יוצר הצעות; Gimmel מוסיף ציון pseudo-likelihood לשוני. הציון נועד לאבחון שטף בלבד ואינו מחליף השוואה למקור. שער ביטויי המקור הוא בקרה לקסיקלית, לא בדיקת משמעות מלאה. כל הצעה נשארת `pending` עד החלטה אנושית מפורשת.

תוצאות הריצה מ-23 בדצמבר 2026 מתועדות ב-`MULTI_MODEL_FIVE_DOMAIN_RESULTS.md`.


## שער שימור ניקוד וטעמים במקור עברי

נוסף `source_mark_gate` לצד שער ביטויי המקור. אם מקור מכיל ניקוד או טעמי מקרא, השער משווה את רצף האותיות שעליהן מופיעים סימני ניקוד/טעם ואת הסימנים הצמודים לכל אות. השער חוסם אישור רגיל כאשר הסימנים הוסרו או שויכו באופן שונה.

- שער ביטויי המקור בודק רצפי מילים מפורשים.
- שער הסימנים בודק שימור טיפוגרפי של אותיות מסומנות וסימניהן.
- אף אחד מהשערים אינו בודק משמעות או נכונות תורנית.
- חריגה משער שנכשל מחייבת החלטה אנושית מפורשת והערה שמתחילה ב-`override:`.

בדיקות: `test_source_mark_gate_detects_dropped_niqqud_and_taamim`, `test_source_mark_gate_accepts_exact_marked_source_and_ignores_unmarked_text`, `test_source_mark_gate_blocks_normal_approval_but_allows_recorded_human_override`.
