# שער זכויות לאימון — העורך התורני
תאריך: 26 בדצמבר 2026

## ממצא

ביומן הקיים יש 21 רשומות. אחת היא רשומת legacy. מתוך 20 הרשומות המאושרות, 16 שייכות לשלוש הקטגוריות שהוגדרו לפרויקט (תנ״ך, בבלי/ירושלמי, שולחן ערוך); ארבע רשומות הרמב״ם אינן כלולות בהיקף הנוכחי.

האישורים הקיימים מוגבלים ל-\`exact_source_preservation_only\`. הם אינם כוללים הרשאה נפרדת לאימון משקולות. אין להמיר אותם לאישור אימון באופן אוטומטי.

## תשתית שנוספה

- \`build_training_rights_review.py\` יוצר תור נפרד רק מרשומות שהעתקת המקור שלהן אושרה במלואה ושגיבוב הטקסט תואם.
- התור שומר מקור, מהדורה, מראה מקום, רישיון, קישורי מקור/ייחוס ו-SHA-256.
- כל שורה נשארת \`training_authorized=false\` ו-\`training_decision=pending\`.
- בדיקות יחידה מוודאות שאישור העתקה לא הופך להרשאת אימון ושסתירת רישוי/רשומת legacy נחסמות.

## בדיקת רישוי — קווים מנחים ולא חוות דעת משפטית

Creative Commons מסבירה כי רישיון CC אינו פותר לבדו את כל שאלות זכויות היוצרים; השימוש תלוי גם בדין החל ובאופן השימוש. בהנחייתה לאימון AI היא מציינת חובת ייחוס ברישיונות BY, השלכות ShareAlike בעת הפצה ציבורית של התאמות, והגבלת שימוש מסחרי ברישיונות NC. לכן התור מסמן CC BY/SA לבדיקת גרסה/ייחוס/ShareAlike ואינו מאשר אותם אוטומטית. במקורות שסומנו Public Domain עדיין נדרשת ראיה לנחלת הכלל בתחום השיפוט המתאים.

## מה נותר חסום

1. החלטת הרשאת אימון מפורשת ונפרדת לכל מקור, בצירוף בסיס זכות ואסמכתה.
2. אם רישיון SA חל: הגדרת אופן קיום תנאי ShareAlike אם המודל/התוצרים יופצו.
3. שער האיכות הנפרד: לפחות 20 מקורות מזווגים עם דירוג אנושי עיוור, ושיפור חיובי עם גבול תחתון של רווח סמך 95% מעל אפס.

## הרצה ובדיקות

\`\`\`bash
python lab/training_data/build_training_rights_review.py --approvals lab/sentence_learning/human_approvals.jsonl --output lab/training_data/training_rights_review_queue.jsonl
python -m unittest -v lab/training_data/test_training_rights_review.py
\`\`\`

**סטטוס:** התשתית ליישוב חסם הזכויות הוכנה. לא ניתן לסמן אף מקור כמאושר לאימון לפני קבלת החלטות נפרדות ואסמכתאות. לא בוצע fine-tuning ולא שונו משקולות.

## תוצאה מאומתת מתוך GitHub Actions — 26 בדצמבר 2026

- Workflow: [Torah training-rights gate validation — run 51987565772](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/51987565772) — הצלחה.
- Artifact: [torah-training-rights-review](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/51987565772/artifacts/17927209064), נוצר והורד ונבדק.
- 16 רשומות בתור הבדיקה: תנ״ך 6, גמרא בבלי 4, גמרא ירושלמי 4, שולחן ערוך 2.
- מסלולי רישוי: 10 CC BY-SA (נדרשת בדיקת גרסה/ייחוס/ShareAlike), 4 CC BY (נדרשת בדיקת גרסה/ייחוס), 2 Public Domain (נדרשת אסמכתה לנחלת הכלל בתחום השיפוט הרלוונטי).
- 4 רשומות רמב״ם לא נכללו כי הן מחוץ להיקף שלוש הקטגוריות. רשומת legacy אחת הוצאה כי אין בה את היקף האישור והראיות הנדרשות.
- מספר רשומות שאושרו לאימון: **0**. לא הופעל אימון ולא שונו משקולות.
- טופס הבדיקה המקומי: training-rights-review.html. הטופס נארז ב-Artifact סופי ונבדק; ראו תוצאת האימות בהמשך הדוח.

## אסמכתאות כלליות לרישוי

- Creative Commons — [Using CC-Licensed Works for AI Training](https://creativecommons.org/using-cc-licensed-works-for-ai-training-2/).
- Creative Commons — [Frequently Asked Questions](https://creativecommons.org/faq/).
- Wikisource — [Licensing](https://en.wikisource.org/wiki/Wikisource:Licensing) ו-[Reusing Wikisource content](https://en.wikisource.org/wiki/Wikisource:REUSE).

הנחיות CC עצמן מדגישות שהחלת זכויות יוצרים על אימון AI מורכבת ומשתנה לפי תחום שיפוט וסוג שימוש. לכן הסטטוס בתור הוא מסלול לבדיקת תנאים וראיות, ולא מסקנה משפטית או הרשאת אימון.


## Artifact סופי הכולל את טופס ההחלטות — 26 בדצמבר 2026

ה-workflow המעודכן עבר: [Torah training-rights gate validation — run 51987934669](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/51987934669). ה-Artifact החדש [17927946193](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/51987934669/artifacts/17927946193) מכיל שלושה קבצים: תור 16 ההרשאות, סיכום, וטופס `training-rights-review.html`. ה-Artifact הורד, נפרס ונבדק; קובץ ה-HTML וה-JavaScript שבתוכו עברו בדיקת תחביר. אין שינוי במצב ההרשאות: אפס מקורות מאושרים לאימון עד להחלטות נפרדות ומגובה-אסמכתה.


## צינור החלטות זכויות — עדכון 26 בדצמבר 2026

נוסף `validate_training_rights_decisions.py` שמוודא התאמה מדויקת של החלטה לתור המקורות, מחשב מחדש SHA-256 של נוסח התור, ודורש אסמכתה ונתוני זכויות מפורטים. 12 בדיקות יחידה עברו. הטופס המחודש דורש היקף שימוש מצומצם, גרסת רישיון/תחום שיפוט, שימוש מסחרי, תוכנית הפצה, ייחוס, ShareAlike לפי הצורך וזהות בודק.

**הוולידטור אינו מעניק הרשאת אימון.** גם רשומה מלאה מוגדרת רק `ready_for_independent_rights_review`; אמיתות האסמכתה ומספיקותה דורשות ביקורת עצמאית. מספר הרשאות האימון נשאר 0.

[הרצת CI 52010121365](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52010121365) הסתיימה בהצלחה: 6 בדיקות rights, 12 בדיקות validator, 7 בדיקות adapter, preflight מלא מול train/validation. Artifact מרוכז: [17935892858](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52010121365/artifacts/17935892858).

תוצאות preflight: 14 התאמות מלאות, 14 ממתינות להרשאת אימון, 2 אינן נמצאות ב-train/validation, 0 כשירות. מחיצת המבחן ומפתח התשובות לא נקראו. לא נוצר SFT dataset ולא הופעל אימון.

## החרגת שני מקורות לפי בקשת המשתמש — 26 בדצמבר 2026

המשתמש בחר לוותר על הכללת שתי הרשומות במסלול SFT הנוכחי. הן נשמרות בקובצי המקור ובהיסטוריית הביקורת, אך אינן מופיעות עוד בתור העבודה הפעיל או בטופס בדיקת הזכויות:
- חושן משפט 388:3.
- בראשית א׳:א׳.

קובץ ההחלטה: `lab/training_data/sft_source_exclusions.jsonl`. הבונה מאמת מזהה מקור וגיבוב מול רשומת האישור המקורית, מסיר את שתי הרשומות מתור העבודה, ושומר אותן בקובץ ביקורת נפרד. המתאם מאמת שהן אינן בתור הפעיל.

אימות CI: [Rights/SFT run 52012000773](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52012000773) — הצלחה. נבנה תור פעיל של 14 בלבד; 2 נשמרו בביקורת נפרדת. 14/14 התאמות exact ל-train/validation, כולן ממתינות להרשאת אימון נפרדת; אפס אי-התאמות פעילות ואפס דוגמאות כשירות. מעבדת הלמידה: [run 52012000811](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52012000811) — 228 Python ו-17 Node, הצלחה.

אין כאן ויתור על זכויות, ואין המרה של אישור העתקה להרשאת אימון. ההחרגה היא רק הוצאה של שתי הרשומות ממסלול המועמדות ל-SFT. לא נפתחו מבחן העיוור או מפתח התשובות; לא נוצר dataset ולא הופעל אימון.


## עדכון ממוקד — היקף הרשאה לאימון SFT/LoRA ומשקולות — 26 בדצמבר 2026

נמצא שהטופס הקודם ביקש רק הרשאה לאיתור מראה מקום ולשחזור נוסח מדויק, אף שהציג תיבת סימון כללית לאימון AI. היקף זה לא תאם את מטרת הפרויקט ולכן תוקן.

הטופס החדש מבקש לתעד בנפרד:
- שימוש בקטעים המדויקים כדוגמאות Supervised Fine-Tuning.
- כיוונון באמצעות LoRA.
- אישור מפורש לכך שהשימוש כולל עדכון משקולות המודל.
- מטרת שימוש מוגבלת לאיתור מקור, שחזור מילולי והערכת נאמנות; אין בקשה לפרפרזה, פירוש, פסיקה או יצירת תוכן חדש.
- תוכנית הפצה מוגדרת בנפרד מהיקף המסחור. הרשאה פנימית בלבד אינה מסומנת כהיתר מסחרי; הפצת משקולות או הפצה מסחרית מחייבות אישור מפורש.

הוולידטור מחייב כעת את המזהה:
`sft_lora_model_weight_training_for_exact_source_retrieval_verbatim_reconstruction_and_fidelity_evaluation`

הוא דוחה החלטה בהיקף הישן, דורש שדות נפרדים לאימון ולעדכון משקולות, ומאפשר לתעד איסור מסחור כאשר התוכנית היא שימוש פנימי בלבד. הפצת משקולות/מסחור ללא אישור מפורש נכשלת בבדיקה. גם חבילה מלאה מוגדרת רק כמוכנה לביקורת זכויות עצמאית — היא אינה מעניקה הרשאה.

[CI run 52013520261](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52013520261) — הצלחה: 18 בדיקות builder, 12 בדיקות validator, 12 בדיקות adapter; preflight מלא הסתיים בהצלחה.
- תור פעיל: 14; החרגות ביקורת: 2.
- התאמות מקור מדויקות: 14/14.
- ממתינים להרשאת אימון נפרדת: 14.
- דוגמאות כשירות: 0.
- לא נוצר dataset, לא התחיל fine-tuning, ולא שונו משקולות.
- blind test ומפתח התשובות לא נקראו.

מסמך המיפוי ונוסחי הפנייה: [TRAINING_RIGHTS_OUTREACH_PLAN_2026-12-26.md](TRAINING_RIGHTS_OUTREACH_PLAN_2026-12-26.md).

