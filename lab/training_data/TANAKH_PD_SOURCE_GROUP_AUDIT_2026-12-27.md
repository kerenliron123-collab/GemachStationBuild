# בדיקת מקור וזכויות — Tanach.us

תאריך בדיקה: 27 בדצמבר 2026
ענף: `torah-lab-stage-c`

## מסקנת מקור וזכויות

אתר Tanach.us מצהיר בדף הרישיון הרשמי: "All biblical Hebrew text, in any format, may be viewed or copied without restriction." האתר מבקש לציין את Tanach.us כמקור. ההרשאה נוגעת לטקסט העברי המקראי; היא אינה כוללת אוטומטית קובצי גופנים שבבעלות אחרים, קבצים אחרים באתר או את עיצוב האתר.

ייחוס מומלץ לפי דף הרישיון הנוכחי:

`Unicode/XML Leningrad Codex (UXLC 2.6, build 27.7), Tanach.us Inc., West Redding, CT, USA, Oct 2026.`

## זהות המקור והגרסה

- האתר מתאר את UXLC כתעתיק של כתב־יד לנינגרד בפורמט Unicode/XML, המבוסס היסטורית על WLC 4.20 שעודכן בהמשך מול כתב־יד לנינגרד. האתר מזהיר במפורש שאין להציג את נוסחו כ-WLC.
- דף המידע הטכני מציג גרסה UXLC 2.6, build 27.7, תאריך בנייה 18.10.2026 06:43, וגיבוב SHA-256 לארכיון XML המלא: `423469bdcc4bfe36d7666f8e76fbd02c1674d77469093c06cee9779c0fba83e3`.
- דף השינויים מציין ש-UXLC 2.6 החליף את UXLC 2.5 עם 145 שינויי טקסט. האתר מעדכן את הטקסט פעמיים בשנה ומנהל גרסאות.
- לפיכך אין להניח שהעתק Sefaria שנשמר בפרויקט זהה בהכרח לארכיון Tanach.us העדכני. רשומות הפרויקט כוללות את שם הגרסה וה-URL אך אינן מצמידות את כל 39 הקבצים ל-build מספרי או לגיבוב הארכיון.

## התאמה למאגר

- 39 רשומות `Tanach with Text Only` הן רשומות API נפרדות לפי החלוקה הטכנית של ספרי המקרא. הן ממופות ל-24 ספרי התנ״ך: שמואל א׳+ב׳, מלכים א׳+ב׳, דברי הימים א׳+ב׳, עזרא+נחמיה ותרי עשר אוחדו לצורת הספירה המקובלת.
- שתי רשומות נוספות, `Tanach with Nikkud`, הן דוגמאות נקודתיות בלבד: ישעיהו א׳:א׳ ותהלים קי״ט:א׳. הן אינן ספרים מלאים ואינן מרחיבות את מספר הספרים.
- בכל אחת מ-41 הרשומות נבדקים מחדש SHA-256 של הטקסט השמור, מזהה מקור, רישיון PD, שפת עברית, דגלי ה-API למראה מקום ולגרסה המדויקת, והעדר הרשאת אימון/ייבוא.

## מה הוכח ומה נשאר פתוח

**הוכח ברמת מקור/תנאי העתקה:** דף הרישיון של בעל האתר מתיר העתקת טקסט מקראי עברי ללא הגבלה ומבקש ייחוס. Sefaria מציגה את הגרסאות `Tanach with Text Only` ו-`Tanach with Nikkud` עם מקור Tanach.us ורישיון Public Domain.

**נשאר pending:** התאמת bytes/תוכן של העותק השמור ל-build UXLC 2.6 הנוכחי; בירור האם תנאי ההעתקה הכלליים מכסים באופן מספק SFT/LoRA ועדכון משקולות; בדיקה עצמאית של תחום השיפוט והיקף השימוש. אין לראות בהצהרת העתקה בלבד הרשאת אימון שנבדקה ואושרה.

## תוצאת CI

- Workflow: `52158503926` — הצלחה.
- שש בדיקות ייעודיות עברו.
- 41 מועמדים נבדקו: 39 ספרי Text Only ו-2 קטעי Nikkud; 24 ספרי תנ״ך קנוניים במיפוי.
- `current_site_snapshot_match=pending`; `training_authorized_count=0`; לא נוצר dataset, לא הופעל אימון ולא שונו משקולות.
- Artifact: `17994214703` — [Tanakh PD source-group audit](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52158503926/artifacts/17994214703).

## מקורות

- License: https://www.tanach.us/License.html
- About: https://www.tanach.us/Pages/About.html
- Technical: https://www.tanach.us/Pages/Technical.html
- Change history: https://www.tanach.us/Pages/Changes.html
- Text formats and layouts: https://www.tanach.us/Pages/Instructions.html
- Text files: https://www.tanach.us/Pages/TextFiles.html
- Sefaria version metadata example: https://www.sefaria.org/Genesis.18.1?lang=bi&vhe=hebrew%7CTanach_with_Text_Only&with=About

