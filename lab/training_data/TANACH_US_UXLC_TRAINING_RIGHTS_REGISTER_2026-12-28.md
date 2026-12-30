# רישום הרשאות אימון לפי ספר — Tanach.us UXLC

נכון ל־28 בדצמבר 2026

## תוצאה

נבנה רישום נפרד של הרשאת בעל הזכויות עבור כל אחד מ־39 קובצי הספרים הלא־מסומנים במקור הרשמי Tanach.us UXLC 2.6, build 27.7.

הרישום נבנה מתוך ארטיפקט המקור והאינדקס המאומתים, ולא מתוך גרסאות Sefaria היסטוריות.

| נתון | תוצאה |
|---|---:|
| קובצי ספר XML ברישום | 39 |
| פרקים | 929 |
| פסוקים | 23,213 |
| קובצי DH שהוחרגו | 5 |
| בדיקות יחידה | 5 עברו |

## בסיס ההרשאה

המפרסם אישר בכתב שימוש בטקסט המקראי לנתוני SFT/LoRA, עדכון משקולות, שימוש מסחרי והפצת מודל ומשקולות — עם אותו ייחוס מקור.

האישור חל רק על קובץ המקור הישיר:

- גרסה: UXLC 2.6, build 27.7.
- ארכיון: `Tanach.xml.zip`.
- SHA-256: `423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3`.
- SHA-256 לאינדקס הפסוקים: `572ebac6d0249fbabaf808bf32377cab1b7b43fbb7ab0e6a5b2856c019a2278e`.

ההודעה אינה מאשרת התאמה של גרסאות Sefaria ישנות ל־UXLC זה. גופני צד שלישי, עיצוב האתר וקובצי אתר אחרים מוחרגים. חמשת קובצי DH אינם נכללים.

## מבנה הרישום

- `tanach_us_uxlc_training_rights_register.jsonl.gz` — רשומה נפרדת לכל קובץ ספר XML, עם מראה מקור, מהדורה, גיבוב קובץ הספר, מספר פרקים ופסוקים, והפניה למזהה מענק ההרשאה.
- `tanach_us_uxlc_training_rights_register_summary.json` — פרטי ההרשאה המשותפים, נוסח הייחוס וההחרגות.
- `tanach_us_uxlc_authorization_2026-12-28.json` — ראיית ההרשאה המקורית ופרטי המקור המדויק.

הרשומות מפנות לאותו מזהה מענק כדי למנוע שכפול של הודעת ההרשאה 39 פעמים, תוך שמירת גיבוב עצמאי לכל ספר.

## גבול חשוב

הרישום מאמת את הרשאת בעל הזכויות. הוא אינו אישור של הפרויקט להתחיל אימון.

המצבים הבאים נשארים חסומים:

- `project_training_run_authorized=false`
- `blind_quality_gate_passed=false`
- `eligible_for_dataset_creation=false`
- `dataset_created=false`
- `training_started=false`
- `model_weights_changed=false`

לא נוצר dataset, לא הופעל SFT/LoRA ולא שונו משקולות.

## אימות

הרישום נבנה מתוך ארטיפקט המקור שנשמר ב־GitHub Actions run `52290830727`, artifact `18049105269`. בדיקה מקומית מול הקובץ המלא והאינדקס המלא עברה: חמש בדיקות יחידה, התאמת 39 קבצי ספר, אימות גיבובי המקור, התאמת 929 פרקים ו־23,213 פסוקים.

Workflow ייעודי יריץ שוב את אותן בדיקות ב־CI ויוודא שהרישום שנוצר תואם לקובץ הגרסאי בענף.

## המשך ממוקד

1. לחבר את הרישום למתאם ההרשאות של חומרי האימון, בלי לעקוף את אישור הפרויקט או את שער האיכות.
2. להשלים את שער האיכות העיוור הקיים.
3. להמשיך לבחון בנפרד הרשאות למקורות הבבלי, הירושלמי, הרמב״ם והשולחן ערוך.

אין להסיק מהיתר Tanach.us הרשאה לכל מקור אחר.


Clarification: the count of 39 refers to unmarked XML source files in the publisher archive, not to the 24 canonical books of Tanakh.


## אימות CI סופי — 28.12.2026
- Workflow [run 52362191778](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52362191778) הסתיים SUCCESS.
- שחזור ארטיפקט המקור, אימות הרשאת המפרסם, שחזור builder, חמש בדיקות יחידה, בניית רישום 39 היחידות, בדיקות הסיכום והשוואת gzip לתוצר שנבנה מחדש — כולם עברו.
- אושר ב־CI: `PUBLISHER_AUTHORIZED_BOOK_XML_FILES: 39`.
- Artifact: [18079345019](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52362191778/artifacts/18079345019).
- שערי הפרויקט נשארו סגורים: `project_training_run_authorized=false`, `blind_quality_gate_passed=false`, `eligible_for_dataset_creation=false`, `dataset_created=false`, `training_started=false`, `model_weights_changed=false`.
- ההרצה הקודמת 52361900899 נכשלה רק בשלב ההשוואה עקב קובץ gzip שהועתק פגום לענף; הקובץ הוחלף, ו־run 52362191778 עבר כולל השוואת gzip.
