# בדיקת רישיון מדויק — משנה תורה, תורת אמת 363

תאריך: 27 בדצמבר 2026  
ענף: `torah-lab-stage-c`

## ממצא

בדפי About של ספריא נמצאו מראי מקום במשנה תורה שבהם הגרסה העברית הנוכחית `Torat Emet 363`, המקור `toratemetfreeware.com`, והדיגיטציה בידי Sefaria מסומנים ברישיון `Public Domain`:

- יסודי התורה ה׳:א׳
- תלמוד תורה א׳:ו׳
- בית הבחירה ד׳:א׳
- עבדים א׳:א׳

הסיווג נעשה לפי מראה המקום והגרסה שמוצגים בדף, ולא כהיתר גורף לכל משנה תורה או לכל גרסת `Torat Emet 363`.

## בקרת נגד — מה לא נכנס

בדפי גרסאות אחרים אותה תווית גרסה `Torat Emet 363` מסומנת `CC-BY-NC`, לרבות בדף הגרסאות של הלכות תשובה ובגרסת טורעת אמת של חושן משפט. לפיכך אין להשתמש בשם הגרסה לבדו כראיית רישיון. נדרשת בדיקה פר-מראה-מקום.

## מה נבדק אוטומטית

נוסף probe מול Sefaria Texts v3 API. הוא מבקש במקביל את ארבעת מראי המקום בגרסה המדויקת `hebrew|Torat Emet 363`, ובודק:
- החזרת המראה המדויק ולא הפניה למראה מקום אחר;
- שם גרסה מדויק ושפה עברית;
- רישיון `Public Domain` ומקור `toratemetfreeware.com`;
- קיום טקסט והפקת SHA-256, מספר מקטעים ומספר תווים.

הדוח שומר רק נתוני אימות וגיבוב; הטקסט המלא אינו מיוצא ואינו נכנס למאגר אימון.

## גבולות

- מעבר הבדיקה אינו אישור משפטי או בדיקת תחום שיפוט.
- עדיין נדרשת בדיקת התאמת נוסח, מבנה, מהדורה וייחוס מול מקור עצמאי לפי הצורך.
- אין dataset, אין אישור אימון, אין SFT/LoRA ואין שינוי משקולות.
- המקור נשאר מועמד לבדיקת זכויות עצמאית ולא מאושר לאימון.

## אסמכתאות

- יסודי התורה ה׳:א׳ — https://www.sefaria.org/Mishneh_Torah,_Foundations_of_the_Torah.5.1?lang2=en&with=About
- תלמוד תורה א׳:ו׳ — https://www.sefaria.org/Mishneh_Torah,_Torah_Study.1.6?lang=bi&vhe=hebrew%7CTorat_Emet_363&with=About
- בית הבחירה ד׳:א׳ — https://www.sefaria.org/Mishneh_Torah,_The_Chosen_Temple.4.1?lang=bi&vhe=hebrew%7CTorat_Emet_363&with=About
- עבדים א׳:א׳ — https://www.sefaria.org/Mishneh_Torah,_Slaves.1.1?lang=bi&with=About
- בקרת נגד, תשובה — https://www.sefaria.org/Mishneh_Torah,_Repentance?tab=versions
- בקרת נגד, חושן משפט — https://www.sefaria.org/Shulchan_Arukh,_Choshen_Mishpat?tab=versions
- תיעוד Texts v3 API — https://developers.sefaria.org/reference/get-v3-texts
