# הרשאות אחזור נפרדות — אישור קריאה בלבד — 31 בדצמבר 2026

מטרת הבקשה: להשלים 20 זוגות השוואת baseline/memory על המקורות שעברו את שער ההפרדה וההרשאה, בלי לשנות את גבולות השימוש הקיימים.

## מצב מאומת

- 20 מקורות נקיים ומורשים קיימים להערכה עיוורת.
- ל־15 מהם יש בנוסף הרשאת אחזור נפרדת לקריאה בלבד.
- ריצת Genesis 1:1 כבר הסתיימה בהצלחה, ולכן נותרו 14 מתוך אותם 15 זוגות להרצה.
- לחמשת המקורות הבאים קיימת הרשאת הערכה עיוורת, אך **אין** הרשאת אחזור בזמן ריצה. הם לא ייכללו בשום הרצה עד לאישור נפרד.
- שני מקורות רמב״ם נוספים מוחרגים ממדד עצמאי בגלל חפיפה ציבורית; הם אינם חלק מהבקשה.

## חמש בקשות ממתינות

| מקור | מזהה אישור מקור | מזהה הרשאת Blind |
|---|---|---|
| משנה תורה, יסודי התורה א׳:א׳ | `human-source-preservation-source-preservation-rambam-a0d544e383d1e2b6` | `blind-eval-permission-rambam-a0d544e383d1e2b6` |
| משנה תורה, יסודי התורה א׳:ב׳ | `human-source-preservation-source-preservation-rambam-43e36d5e6f303e1f` | `blind-eval-permission-rambam-43e36d5e6f303e1f` |
| משנה תורה, יסודי התורה א׳:ג׳ | `human-source-preservation-source-preservation-rambam-083293f8be904467` | `blind-eval-permission-rambam-083293f8be904467` |
| משנה תורה, יסודי התורה א׳:ד׳ | `human-source-preservation-source-preservation-rambam-6fb399c862a6ae40` | `blind-eval-permission-rambam-6fb399c862a6ae40` |
| משנה תורה, יסודי התורה א׳:ה׳ | `human-source-preservation-source-preservation-rambam-fa9192b3ab190f5f` | `blind-eval-permission-rambam-fa9192b3ab190f5f` |

## היקף ההרשאה המבוקשת

לצורך ביצוע זוג baseline/memory בלבד, מוצעת הרשאה לכל אחד מחמשת המקורות:

- `runtime_retrieval_allowed=true`
- `usage_scope=read_only_exact_source_retrieval`
- התאמה קשיחה של `source_text_sha256` לנוסח המאושר.
- אחזור מדויק בלבד; ללא פרפרזה או שינוי נוסח.
- `sft_eligible=false`
- `lora_eligible=false`
- `model_rewrite_allowed=false`
- `model_weights_update_allowed=false`

האישור המבוקש אינו משנה את הרשאת Blind הקיימת, ואינו מתיר אימון, LoRA, שינוי משקולות, או שימוש במקורות מחוץ לחמישה המפורטים.

**סטטוס:** `approved_by_user_explicit_chat_approval` — אושר במפורש ב־31 בדצמבר 2026. חמש הרשאות הקריאה בלבד נרשמו ב־`runtime_memory_permissions.jsonl` וב־`approved_runtime_source_memory_data.js`, עם SHA-256 זהה לרשומות המקור וההרשאה הנפרדת. האישור מוגבל לחמשת הסעיפים א׳:א׳–א׳:ה׳ לצורך ניסויי baseline/memory והערכה עיוורת פרטית בלבד. אימון SFT/LoRA, שכתוב, פרפרזה, GPU training ועדכון משקולות נשארים חסומים.

**הפעלה:** workflow נפרד לחמשת המקורות נוצר בענף המחקר. ההרצה תופעל לאחר אישור הרשאות הקריאה בלבד ותבדוק שוב את כל חמשת ה־SHA לפני כל אחזור.
