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

## שער פלט לשימור מקור מדויק

נוסף `source_preservation_output_gate.py` כשער קשיח לפני שמירת מועמד במצב שימור מקור:
- ההשוואה נעשית על מחרוזת Unicode מלאה, ללא ניקוי רווחים, פיסוק או נרמול תווים.
- כל שינוי חוסם את המועמד לפני שמירתו ולפני שליחתו לביקורת המודל: אות/מונח, ניקוד, טעמים, סימון מהדורה כגון `[י]`, פיסוק, רווחים או קיטוע.
- כאשר יש גם מועמד מדויק וגם מועמדים ששונו, רק ההעתק המדויק ממשיך לשלב הביקורת האנושית; המועמדים השונים נרשמים בדוח חסימה.
- פלט שעבר את השער נשאר `pending`. השער אינו מאשר אוטומטית, אינו קובע נכונות הלכתית או סמנטית, ואינו בודק אם המקור עצמו נכון.

המצב מופעל כברירת מחדל בתחומי תנ״ך, גמרא, ירושלמי, רמב״ם ושולחן ערוך. אפשר להפעילו גם בטקסט עברי אחר באמצעות `--strict-source-fidelity`. מצב `general_hebrew` נשאר מסלול הפרפרזה ואינו עובר שער העתקה מדויקת.

ממשק בדיקה ישיר:
```python
from source_preservation_output_gate import evaluate_source_preservation

result = evaluate_source_preservation(source_text, candidate_text)
if not result["passed"]:
    # חסימה: אין לשמור או להעביר את המועמד הלאה במצב שימור מקור.
    ...
# גם כשהשער עבר, נדרש אישור אנושי.
```

ההשוואה גם שומרת במצב התורני רווחים ותווים בקצוות המקור; הם אינם נחתכים לפני השער או בשמירה למסד הנתונים.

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


## בידוד זיכרון לפי נוסח מנוקד

טביעת האצבע של מקור משתמשת ב-`normalize_source_identity`: פיסוק ורווחים מנורמלים, אך ניקוד וטעמי מקרא נשמרים. כך מקור מנוקד ומקור לא מנוקד, או שני נוסחים עם סימני מקרא שונים, אינם משתפים בטעות את אותו זיכרון מאושר. נרמול ביטויי העוגן ממשיך להיות נפרד ומסיר סימני ניקוד לצורך איתור ביטויים בלבד; שער שימור הסימנים בודק אותם בנפרד.


## דיוק נוסף במבחן שתי הריצות

מבחן ה-CI מפריד כעת בין שלושה אירועים:
1. זיכרון מאושר מוזרק לפרומפט של הסבב השני.
2. מודל יכול להחזיר שוב בדיוק את הנוסח המאושר.
3. מנגנון מניעת הכפילויות מסנן את ההעתק, אך עדיין שומר הצעות חדשות אחרות כ-`pending`.

העתק מאושר שסונן ככפילות אינו כישלון של זרימת הזיכרון. הדוח מסמן בנפרד שחזור העתק מדויק, סינון כפילות, ומספר הצעות חדשות שנותרו ממתינות. החלטת ה-CI נשארת זמנית בלבד ואינה אישור אנושי.


## שער מחמיר לרצף האותיות במקורות קנוניים

בניסוי חמשת התחומים (`run_source_batch.py`) מופעל כעת `strict_source_fidelity`:
- מלבד שער ביטויי המקור ושער הניקוד/טעמים, המערכת משווה את **רצף כל האותיות העבריות** במקור ובמועמד.
- השער מזהה גם השמטה, החלפה או שינוי סדר של אותיות שאינן כלולות ברשימת ביטויי העוגן.
- רווחים, סימני פיסוק, ניקוד וטעמים אינם נכללים בהשוואת האותיות; ניקוד וטעמים נבדקים בנפרד ב-`source_mark_gate`.
- כישלון חוסם אישור רגיל, אך המועמד נשאר ממתין לבדיקה אנושית. חריגה מחייבת הערת `override:` מפורשת.

זהו מצב שמרני לבדיקת נאמנות טקסט המקור, ולא מצב רגיל ליצירת פרפרזות: הוא אינו מאפשר החלפת מילים או שינוי סדר אותיות. הוא גם אינו מוכיח משמעות או נכונות; הוא רק מזהה הבדלים ברצף האותיות.

## הקשחת מצב נאמנות המקור — 23 בדצמבר 2026

מצב `strict_source_fidelity` חל כעת גם על הוראת היצירה עצמה, ולא רק על הבדיקה שאחריה:
- המודל מתבקש להחזיר את המקור בדיוק, ללא שינוי אותיות, ניקוד, טעמים, סדר או פיסוק.
- אם אינו יכול להחזיר העתק מדויק, עליו להחזיר רשימת הצעות ריקה.
- כל מועמד מקבל סיכום שערים מכניים נפרד: התאמת טקסט Unicode מדויקת, ביטויי עוגן, סימני ניקוד/טעמים ורצף אותיות מלא.
- הדוח מרכז מועמדים שנכשלו בשערים ומבדיל בין ביקורת עצמית של המחולל לבין מבקר נפרד.
- מעבר של השערים המכניים אינו אישור איכות או משמעות; כל הצעה עדיין דורשת בדיקה אנושית ישירה מול המקור.

גרסת הפרומפט עודכנה ל-`sentence-lab-v3` כדי שכל הצעה תתויג בגרסת ההוראות המדויקת ששימשה להפקתה.


## הכנת בדיקה אנושית עיוורת — בסיס לניסוי רב־מקורי

נוספו שני כלים:
- `prepare_blind_review.py` יוצר חבילת בדיקה למעריך ובה מקור ומועמד בלבד, עם מזהים אטומים. מפתח המיפוי שמבדיל בין זרוע `baseline` ל-`memory` נשמר בקובץ נפרד ואין למסור אותו למעריך לפני השלמת הדירוג.
- `apply_blind_reviews.py` מחבר את הדירוגים למפתח הפרטי ומפיק JSONL בפורמט של `learning_scorecard.py`.

דוגמת הכנה למקור אחד:
```bash
python lab/sentence_learning/prepare_blind_review.py \
  --input berakhot-memory-experiment.json \
  --study-id torah-memory-blind-study-01 \
  --packet smoke/blind-review-packet.jsonl \
  --key private/blind-review-key.json
```

המעריך ממלא JSONL בלי שדה `arm`, לדוגמה:
```json
{"blind_id":"BLIND-0001","reviewer_id":"reviewer-1","faithfulness":5,"clarity":4,"terminology":5,"approved":true,"edits_required":0}
```

לאחר השלמת הדירוג:
```bash
python lab/sentence_learning/apply_blind_reviews.py \
  --ratings smoke/blind-human-ratings.jsonl \
  --key private/blind-review-key.json \
  --output smoke/mapped-human-ratings.jsonl

python lab/sentence_learning/learning_scorecard.py \
  --input smoke/mapped-human-ratings.jsonl \
  --output smoke/blind-learning-scorecard.json \
  --min-paired-sources 20
```

כללים:
- הכלי בוחר את המועמד הראשון שהמודל החזיר בכל זרוע, לפני סינון כפילויות; אין בחירה בדיעבד של "המועמד הטוב ביותר".
- מקור שאין לו מועמד תקף בשתי הזרועות מדווח כמקור שהוחרג, ולא מקבל דירוג מלאכותי.
- כל קובצי המיפוי הפרטיים נשמרים בנפרד מחבילת המעריך.
- יש לשמור על אותו מודל ואותה גרסת prompt בכל המקורות של מחקר אחד.
- ברירת המחדל בדו"ח דורשת לפחות 20 מקורות מזווגים לפני אות חיובי.
- דירוג אנושי בודק איכות פלט. הוא אינו מאמן מחדש את משקולות DictaLM.

הכלים נועדו להרחיב את המחקר כאשר יהיו אישורים אנושיים מפורשים למקורות נוספים. כרגע יש רשומת אישור משתמש אחת בלבד, והיא מוגבלת להעתקה מדויקת של קטע ברכות; אין להרחיב ממנה אישור לנוסחים אחרים.


מחקר על מודל מבקר נוסף ותנאי המשאבים שלו מתועד ב-[REVIEWER_MODEL_RESEARCH.md](REVIEWER_MODEL_RESEARCH.md). לא הותקן מבקר נוסף בשלב זה.


## הרחבת ניסוי הזיכרון למקורות מרובים

נוספו:
- `run_multi_source_memory_experiment.py` — מריץ זרוע בסיס וזרוע זיכרון נפרדות לכל מקור שמופיע במפורש כ-`approved` בתוך `human_approvals.jsonl`. כל מקור מקבל שני מסדי SQLite מבודדים; רק זיכרון שאושר לאותו מקור נכנס לזרוע הזיכרון.
- `prepare_blind_review.py` — מקבל גם חבילת תוצאות רב־מקורית אחת, ומפיק מזהים עיוורים בלי לחשוף את שיוך הזרועות.
- `apply_blind_reviews.py` ו-`learning_scorecard.py` — מחזירים את הדירוגים למבנה ניתוח מזווג ומחשבים רווח סמך.

הרצה על כל האישורים האנושיים הקיימים:
```bash
python lab/sentence_learning/run_multi_source_memory_experiment.py \
  --approvals lab/sentence_learning/human_approvals.jsonl \
  --db-root smoke/multi-source-memory \
  --output multi-source-memory-experiment.json \
  --endpoint http://127.0.0.1:8080/v1/chat/completions \
  --model dicta-il/DictaLM-3.0-1.7B-Instruct
```

הכנת חבילת בדיקה עיוורת:
```bash
python lab/sentence_learning/prepare_blind_review.py \
  --input multi-source-memory-experiment.json \
  --study-id torah-memory-blind-study-01 \
  --packet smoke/blind-review-packet.jsonl \
  --key private/blind-review-key.json
```

מילוי הדירוגים, פענוחם וניתוחם:
```bash
python lab/sentence_learning/apply_blind_reviews.py \
  --ratings smoke/blind-human-ratings.jsonl \
  --key private/blind-review-key.json \
  --output smoke/mapped-human-ratings.jsonl

python lab/sentence_learning/learning_scorecard.py \
  --input smoke/mapped-human-ratings.jsonl \
  --output smoke/blind-learning-scorecard.json \
  --min-paired-sources 20
```

אישור העתק מדויק אינו חייב ביטויי עוגן ידניים: כאשר `required_terms` הוא רשימה ריקה, בדיקת הזיכרון עדיין מתייחסת רק למקור המדויק שאושר. רשומת האישור חייבת להישאר מפורשת, עם מזהה מאשר, תאריך והערה. רשומות `pending_human_review` אינן נכנסות לניסוי או לזיכרון.

## תור מקורות לבדיקה אנושית — 20 רשומות

נוסף `build_source_approval_queue.py`, שבונה תור מתוך קובץ המאגר `extra_text.jsonl` או מתוך ZIP של מאגר המקורות המורשה. הוא בוחר ארבעה קטעים מכל תחום, מעדיף יצירות שונות, שומר את הטקסט ללא שינוי ואת פרטי המהדורה/רישיון/ייחוס, ומסמן את כל הרשומות `pending_human_review`.

הרצה לדוגמה:
```bash
python lab/sentence_learning/build_source_approval_queue.py \
  --input licensed-canonical-torah-text-corpus.zip \
  --output lab/sentence_learning/pending_source_approval_queue.jsonl \
  --report lab/sentence_learning/pending_source_approval_report.json \
  --per-domain 4
```

**הסתייגות מחייבת:** תור זה הוא חומר לבדיקה בלבד. מועמדי מראי המקום מסומנים `candidate_unverified`; לפני אישור יש לאמת את המראה מול המקור והמהדורה. התור אינו יוצר אישורים, אינו משנה את `human_approvals.jsonl`, ואינו מוסיף שום רשומה לזיכרון המאושר.


## אימות מראה מקום ומהדורה מול Sefaria

נוסף `verify_source_reference_candidates.py`, שמבצע שתי בקשות לכל מועמד:
1. `GET /api/ref/{tref}` — בדיקת תקינות מראה המקום ומבנה הכתובת.
2. `GET /api/v3/texts/{tref}?version=hebrew|{versionTitle}` — בקשת המהדורה המדויקת שהוגדרה במאגר, והשוואת הטקסט שהוחזר לטקסט המקורי.

הכלי משווה את עומק המבנה, שמות הסעיפים וסוגי הכתובות. הוא מתרגם את `Integer` של ייצוא המקור לסוגי Sefaria המתאימים לפי שם הסעיף (למשל `Chapter → Perek`, `Verse → Pasuk`, `Siman → Siman`, `Seif → Seif`). בהשוואת הטקסט נעשה נרמול NFC ורווחים בלבד; ניקוד וטעמים אינם מוסרים.

הכלי דורש התאמה של ההפניה, המהדורה, משפחת הרישיון והטקסט עצמו. הוא כותב דוח נפרד ואינו מאשר מקורות או משנה את התור המקורי.

נוסף `enrich_pending_review_queue.py`, שיוצר קובץ נגזר עם סטטוס האימות הטכני:
- `api_verified_exact_reference_edition_license_and_text` — עבר את כל בדיקות ה-API.
- `api_check_requires_human_review` — לא עבר לפחות בדיקה אחת או שהמהדורה אינה זמינה.

גם אחרי מעבר כל בדיקות ה-API, המצב נשאר `pending_human_review` והחלטת האדם נשארת ריקה.

הרצת CI מלאה: [Build pending source approval queue — 51390050254](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/51390050254).
תוצאה: 17 מתוך 20 עברו אימות API מלא; שלושה נשארו לבירור; אפס אישורים נוצרו. הרשומות נשמרות ב-`validated_pending_source_approval_queue.jsonl`, לצד `source_reference_validation_report.json`.

## בדיקות עדכניות

הרצת מעבדת הלמידה האחרונה כוללת 80 בדיקות ועוברת. היא מכסה שערי נאמנות, זיכרון מצטבר, תור מקורות, אימות מראה מקום ומהדורה, וחיבור תוצאות בדיקה לתור הנגזר. בדיקות ASR Stage C עברו גם הן באותו שלב עבודה.

הפניות לתיעוד API:
- [Sefaria Ref API](https://developers.sefaria.org/reference/get-ref) — מאמת Ref ומחזיר מבנה טקסט.
- [Sefaria Texts v3 API](https://developers.sefaria.org/reference/get-v3-texts) — מאפשר לבקש שפה ומהדורה מדויקת לפי `versionTitle`.
## דף HTML לבדיקה עיוורת בזוגות A/B

לאחר השלמת ניסוי מזווג, אפשר ליצור חבילת בדיקה שבה שתי ההצעות של כל מקור מוצגות כ-A ו-B בסדר אקראי. דף ה-HTML עצמאי ואינו זקוק לשרת או לחיבור אינטרנט. הוא מאפשר לדרג נאמנות למקור, בהירות, שמירת מונחים, אישור ומספר תיקונים נדרשים, ולהוריד קובץ דירוגים.

יצירת חבילת הבדיקה ומפתח המיפוי הפרטי:
```bash
python lab/sentence_learning/prepare_blind_review.py \
  --input multi-source-memory-experiment.json \
  --study-id torah-memory-blind-study-01 \
  --packet smoke/blind-review-packet.jsonl \
  --key private/blind-review-key.json
```

יצירת דף הבדיקה:
```bash
python lab/sentence_learning/prepare_blind_review_html.py \
  --input smoke/blind-review-packet.jsonl \
  --output smoke/blind-review.html \
  --study-id torah-memory-blind-study-01
```

מוסרים למעריך רק את blind-review.html. אין למסור את blind-review-key.json לפני שהדירוגים הושלמו. יש לשמור את המפתח מחוץ למאגר הציבורי ולכל חבילת תוצרים ציבורית. דף ה-HTML אינו כולל את המפתח או את שיוך A/B לתנאי הניסוי.

לאחר שהמעריך הוריד blind-ratings.jsonl, ממפים את הדירוגים בעזרת המפתח הפרטי ומחשבים את הדוח:
```bash
python lab/sentence_learning/apply_blind_reviews.py \
  --ratings blind-ratings.jsonl \
  --key private/blind-review-key.json \
  --output smoke/mapped-human-ratings.jsonl

python lab/sentence_learning/learning_scorecard.py \
  --input smoke/mapped-human-ratings.jsonl \
  --output smoke/blind-learning-scorecard.json \
  --min-paired-sources 20
```

כל מקור מוצג פעם אחת עם שתי הצעות, והמעריך מדרג כל הצעה בנפרד. אם אחת הזרועות לא הפיקה הצעה תקפה, המקור מוחרג ומופיע ברשימת ההחרגות של מפתח המיפוי; אין ליצור לו ציון מלאכותי.


## הכנת נתונים לאימון משקולות — שער נפרד ל-DictaLM

נוסף `prepare_sft_dataset.py` להכנת נתונים בפורמט שיחות (`messages`) למודל DictaLM. זהו שלב הכנה בלבד; הוא אינו מפעיל fine-tuning ואינו משנה משקולות.

כל רשומה חייבת לכלול אישור אנושי מתועד, אישור מפורש `approved_for_training=true`, היקף אישור התואם בדיוק למשימה, מקור והפניה, רישיון וייחוס, ואימות נפרד של זכויות השימוש באימון. אישור `exact_source_preservation_only` מאפשר רק משימת `copy_exact_source`, שבה יעד האימון חייב להיות זהה למקור תו-לתו. הוא אינו מאשר ניסוח מחדש או סיכום.

החלוקה נעשית לפי קבוצת מקור ובאופן מאוזן בין חמשת התחומים, כך שקטעים מאותו מקור אינם מתפזרים בין אימון, אימות ובחינה. ברירת המחדל דורשת 50 דוגמאות ו-20 קבוצות מקור ייחודיות, ולפחות שלוש קבוצות בכל תחום.

לאחר שנוצר קובץ אישורים נפרד:
```bash
python lab/sentence_learning/prepare_sft_dataset.py \
  --input private/torah-sft-approved.jsonl \
  --output-dir private/torah-sft-dataset \
  --seed 42 \
  --min-examples 50 \
  --min-source-groups 20
```

התוצרים הם `train.jsonl`, `validation.jsonl`, `test.jsonl` ו-`manifest.json`. מחיצת test נשמרת לבחינה סופית בלבד. קובצי האישור והנתונים נשארים מחוץ למאגר הציבורי. הכלי מכין נתונים בלבד; שלב אימון המשקולות ייפתח רק לאחר מעבר שער האיכות והשלמת הדירוג העיוור.


## מסלול אימון LoRA ל-DictaLM — מוכן להפעלה אך נעול בשער איכות

נוסף `train_dictalm_lora.py`. ברירת המחדל היא בדיקת מוכנות בלבד; כדי להתחיל אימון נדרשים במפורש `--execute`, דו״ח בדיקה עיוורת עם לפחות 20 זוגות, אות חיובי ורווח סמך תחתון מעל אפס, וכן מערך SFT נפרד שעבר את כל אישורי האימון וזכויות השימוש.

המסלול משתמש ב-LoRA על בסיס DictaLM-3.0-1.7B-Instruct, משאיר את משקולות הבסיס קפואות, מאמן רק adapter, ומשתמש במחיצות train ו-validation. מחיצת test נבדקת לחתימה ולתקינות אך אינה מועברת למאמן. האימון דורש CUDA וזיכרון GPU מתאים; אין להניח ש-GitHub runner רגיל מסוגל להריצו.

בדיקת מוכנות בלבד:
```bash
python lab/sentence_learning/train_dictalm_lora.py \
  --dataset-dir private/torah-sft-dataset \
  --output-dir private/dictalm-lora-run
```

אימון בפועל, רק לאחר שהדו״ח העיוור עבר את שער האיכות:
```bash
python lab/sentence_learning/train_dictalm_lora.py \
  --dataset-dir private/torah-sft-dataset \
  --output-dir private/dictalm-lora-run \
  --quality-gate private/blind-learning-scorecard.json \
  --execute
```

הפלט הוא adapter חדש לצד דו״ח אימון; אין שינוי ב-checkpoint המקורי. לאחר האימון עדיין נדרשת השוואת base מול adapter על מחיצת test הנעולה ובדיקה אנושית עיוורת לפני שילוב בעורך.


## מדיניות ניסיון חוזר לכשלי מודל

במסלול הרב־מקורי מתבצע ניסיון חוזר אחד בלבד, במסדי נתונים מבודדים חדשים, כאשר תשובת המודל אינה JSON תקין או כאשר בקשת המודל הסתיימה ב-timeout זמני. שני הניסיונות נשמרים בדוח. שגיאות אחרות אינן נשלחות שוב אוטומטית, כדי לא להסתיר בעיות יציבות או ליצור עומס מיותר.


הפורמט הוא שיחת prompt/completion: הודעת system והודעת user נמצאות ב-prompt, והפלט המאושר נמצא ב-completion. אימון DictaLM מוגדר עם `completion_only_loss=True`, כך שה-loss מחושב על התשובה ולא על הוראות ההקשר.
