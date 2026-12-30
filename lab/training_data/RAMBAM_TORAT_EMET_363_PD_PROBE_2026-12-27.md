# בדיקת סתירת רישוי — משנה תורה, תורת אמת 363

תאריך: 27 בדצמבר 2026  
ענף: `torah-lab-stage-c`

## ממצא ראשון — Texts v3

בארבעה מראי מקום, Sefaria Texts v3 החזיר את הגרסה המדויקת `Torat Emet 363`, בשפה העברית, אך עם רישיון `CC-BY-NC`. דפי About של אותם מראי מקום מציגים `Public Domain`.

## הצלבה שנייה

נוסף אימות מול Sefaria Versions API, במקביל לבדיקת Texts v3 עבור ארבעת המראים. התהליך דורש ששני ה-API-ים יסכימו בשם הגרסה, בשפה, במקור וברישיון. הסכמה על `CC-BY-NC` לצד תווית About של Public Domain נרשמת כסתירת מטא-נתונים, וחוסמת את המקור מהאימון המסחרי עד להבהרה.

## ארבעת המראים

- יסודי התורה ה׳:א׳
- תלמוד תורה א׳:ו׳
- בית הבחירה ד׳:א׳
- עבדים א׳:א׳

הבדיקה מפיקה SHA-256 וספירת מקטעים/תווים, אך אינה מייצאת את הטקסט המלא.

## החלטה

המקורות חסומים למסלול אימון מסחרי עד להבהרה רשמית מ-Sefaria. אין dataset, אין אימון, אין הרשאת SFT/LoRA ואין שינוי משקולות.

## אסמכתאות

- יסודי התורה ה׳:א׳ — https://www.sefaria.org/Mishneh_Torah,_Foundations_of_the_Torah.5.1?lang2=en&with=About
- תלמוד תורה א׳:ו׳ — https://www.sefaria.org/Mishneh_Torah,_Torah_Study.1.6?lang=bi&vhe=hebrew%7CTorat_Emet_363&with=About
- בית הבחירה ד׳:א׳ — https://www.sefaria.org/Mishneh_Torah,_The_Chosen_Temple.4.1?lang=bi&vhe=hebrew%7CTorat_Emet_363&with=About
- עבדים א׳:א׳ — https://www.sefaria.org/Mishneh_Torah,_Slaves.1.1?lang=bi&with=About
- Sefaria Texts v3 API — https://developers.sefaria.org/reference/get-v3-texts
- Sefaria Versions API — https://developers.sefaria.org/reference/get-versions
