# מאגרי תנ״ך/תורה, גמרא ושולחן ערוך — Stage C

ה-workflow ב-GitHub Actions מריץ בדיקות, מאמת מדגם מראי מקום מול Sefaria, מוריד את Artifact המקור ומייצר שלושה Artifacts נפרדים:
1. torah-training-validation-corpus — אימון ואימות בלבד.
2. torah-blind-test-questions — שאלות מבחן ללא תשובות.
3. torah-blind-test-answer-key — מפתח תשובות; אין לצרף אותו לאימון.

להרצה ידנית: Actions → Prepare Torah training and blind-test corpora → Run workflow. ברירת המחדל משתמשת בריצת המקור 51358867399 וב-seed 42.

הבונה והבדיקות שמורים כקובצי gzip כדי לשמר את הגרסה המדויקת שנבדקה. ב-GitHub Actions הם נפרסים לקובצי Python לפני הבדיקה. פקודות מקומיות:
```bash
gzip -dc build_torah_corpora.py.gz > build_torah_corpora.py
gzip -dc test_build_torah_corpora.py.gz > test_build_torah_corpora.py
python -m unittest -v
python build_torah_corpora.py --input extra_text.jsonl --output out --seed 42
```

מראי המקום ברובם schema-derived ולא אומתו פרטנית. שאלות המבחן בודקות העתקה ואיתור מראה מקום בלבד. מפתח המבחן נפרד. אין אימון מודל או שינוי משקולות.
