# סקירת הרשאות שליפה בזמן ריצה — מצב סופי ל־29 בדצמבר 2026

## תוצאה

המשתמש אישר במפורש את 19 בקשות השליפה שנבנו מתוך אישורי שימור נוסח קיימים, בהיקף `read_only_exact_source_retrieval` בלבד.

לאחר בדיקת זכויות פרטנית:
- **18 מתוך 19 בקשות חדשות הופעלו**.
- בקשת חושן משפט שפ״ח:ג׳, למברג 1898, נשארה חסומה בגלל סתירת זכויות מול רשומת הספרייה הלאומית.
- יחד עם ההרשאה הקודמת לשולחן ערוך אורח חיים קי״ז:ד׳, יש כעת **19 מקורות פעילים לשליפה מדויקת לקריאה בלבד**.
- אין בקשות זכאיות נוספות שממתינות להחלטה; מקור אחד חסום בזכויות ומקור אחד (ברכות ב׳ ע״א/משנה) עדיין לא שלם לאימות.

## היקף ההרשאה

ההרשאה מאפשרת להציג או לספק כקלט את הטקסט המדויק של המקור המאושר בלבד, ללא שינוי. היא אינה מתירה:
- פרפרזה, שכתוב, ניסוח מודל או שינוי בטקסט המקור.
- אימון SFT, LoRA או עדכון משקולות.
- אישור תוכן חדש שנוצר על ידי המודל.
- שימוש במקור כ-holdout פרטי או כראיה להערכה עיוורת.

הדגלים לכל 19 הרשומות הפעילות נשארים false עבור SFT, LoRA, שכתוב, עדכון משקולות, private holdout ו-blind evaluation.

## חלוקה של המקורות הפעילים

| תחום | מקורות פעילים |
|---|---:|
| תנ״ך | 6 |
| תלמוד בבלי | 4 |
| תלמוד ירושלמי | 4 |
| רמב״ם | 4 |
| שולחן ערוך | 1 |
| **סה״כ** | **19** |

| רישיון לפי הרשומה המדויקת | מספר |
|---|---:|
| CC-BY | 4 |
| CC-BY-SA | 14 |
| Public Domain | 1 |

רוב המקורות בעלי רישיון CC. מנוע השליפה בודק את תווית הרישיון ואת קישור הייחוס; אין להתייחס אליהם כ-Public Domain.

## מקור חסום: חושן משפט שפ״ח:ג׳

- מהדורה: *Shulhan Arukh, Hoshen ha-Mishpat, Lemberg, 1898*.
- Sefaria exact-version metadata מציג Public Domain.
- רשומת הספרייה הלאומית המדויקת `NNL_ALEPH990020977730205171` מציגה `copyright_restricted_no_license` — כפוף לזכויות יוצרים וללא רישיון שימוש.
- הכרך מתואר ככולל חומר נוסף/ביאורים. סריקה מדויקת, שכבת גוף הטקסט והפרדת שכבות הביאור טרם אומתו.
- בשל הסתירה, המקור אינו כלול ב-`approved_runtime_source_memory_data.js` ואינו נמצא ב-`runtime_memory_permissions.jsonl`.
- חסימת המקור רשומה ב-`runtime_retrieval_permission_exclusions.jsonl`, עם SHA-256 וקישורי ראיות:
  - https://www.sefaria.org/Shulchan_Arukh%2C_Choshen_Mishpat.2.1?lang=bi&vhe=hebrew%7CShulhan_Arukh%2C_Hoshen_ha-Mishpat%2C_Lemberg%2C_1898&with=About
  - https://www.nli.org.il/he/books/NNL_ALEPH990020977730205171/NLI

המקור יוכל להיבחן מחדש רק לאחר פתרון סתירת הזכויות וזיהוי מדויק של המהדורה והטקסט. החרגת המשתמש ממחזור SFT נשמרת בנפרד; אין להסיק ממנה את חסם הזכויות, או להפך.

## החרגות והגבלות הערכה

- **בראשית א׳:א׳** — נשאר מוחרג ממחזור SFT בלבד לפי בקשת המשתמש, אך מותר לשליפה לקריאה בלבד בהיקף שאושר.
- **בראשית א׳:ג׳** — מותר לשליפה לקריאה בלבד, אך חופף למבחן ציבורי קיים. הוא מסומן `public_test_overlap=true`; אסור לספור אותו כ-holdout פרטי או להשתמש בו להערכה עיוורת.
- **ברכות ב׳ ע״א/משנה** — לא הופעל, משום שרשומת האישור חסרה נתוני גיבוב/הסכמה/אסמכתאות מלאים.
- כל 19 הרשומות הפעילות מסומנות `private_blind_holdout_eligible=false` ו-`blind_evaluation_allowed=false`. נדרש אישור/מאגר נפרד ו-holdout פרטי חדש לפני הערכה עיוורת. אישור שליפה אינו אישור הערכה.

## קבצים קובעים

- מאגר המקורות הפעיל: `lab/sentence_learning/approved_runtime_source_memory_data.js`
- הרשאות שליפה: `lab/sentence_learning/runtime_memory_permissions.jsonl`
- חסמי זכויות: `lab/sentence_learning/runtime_retrieval_permission_exclusions.jsonl`
- בודק התאמות והרשאות: `lab/sentence_learning/validate_runtime_memory_permissions.py`
- מנוע שליפה: `lab/sentence_learning/approved_source_retrieval.js`

## תוצאות בדיקה

- CI מהיר [#52590287579](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52590287579): success; 19 הרשאות תואמות ל-19 רשומות; רישיונות CC-BY 4, CC-BY-SA 14, Public Domain 1; **293 בדיקות Python ו-95 בדיקות Node עברו**. בניית תור הבקשות דיווחה 0 בקשות חדשות, 1 חסם זכויות, 1 רשומה לא שלמה, וחפיפה פעילה אחת למבחן ציבורי.
- בדיקת חבילת הדפדפן ו-Chromium [#52589503045](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52589503045): success. אומתו שליפה מדויקת של Public Domain ושל CC-BY-SA, הצגת ייחוס, lookup עברי ואנגלי, העתקה מדויקת ושמירה על מסמך העריכה ללא שינוי.
- ארטיפקט חבילת הדפדפן: [18174455507](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52589503045/artifacts/18174455507).

## שערים

```
runtime_retrieval_authorized_sources = 19
runtime_retrieval_blocked_rights_sources = 1
runtime_retrieval_requests_pending = 0
incomplete_source_approvals = 1
training_authorized_sources          = 0
project_training_run_authorized      = false
blind_quality_gate_passed            = false
private_blind_holdout_created        = false
gpu_training_ready                   = false
training_started                     = false
model_weights_changed                = false
```

ה-smoke הכבד של DictaLM נשאר כבוי. לא הופעל inference או אימון, לא נקראו test/answer key, ולא השתנו משקולות. ההתקדמות הכוללת של הפרויקט נשארת 43%.
