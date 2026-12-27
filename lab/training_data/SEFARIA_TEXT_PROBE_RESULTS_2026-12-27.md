# תוצאות בדיקות טקסט מדויקות ב-Sefaria — 27 בדצמבר 2026

## מה נבדק
נפתחו חמש הרצות נפרדות, אחת לכל תחום: תנ״ך, בבלי, ירושלמי, שולחן ערוך ורמב״ם. כל הרצה בדקה מול Sefaria Ref API ו-Texts v3 API את המראה, המהדורה המדויקת, מחרוזת הרישיון, מקור הגרסה והחזרת הטקסט.

## תוצאות

| תחום | מראה מקום | גרסה/מהדורה | תוצאת רישוי API | תוצאה |
|---|---|---|---|---|
| תנ״ך | Genesis 18:1 | Tanach with Text Only | Public Domain | קטע מדויק הועתק לתור pending |
| בבלי | Bava Batra 2a | Wikisource Talmud Bavli | CC-BY-SA | חלופת רישיון פתוח, לא PD |
| ירושלמי | Jerusalem Talmud Berakhot 1:1 | Guggenheimer / De Gruyter | CC-BY | חלופת רישיון פתוח, לא PD |
| שולחן ערוך | Orach Chayim 117:4 | Maginei Eretz, Lemberg 1893 | Public Domain | קטע מדויק הועתק לתור pending |
| רמב״ם | Mishneh Torah, Foundations of the Torah 5:1 | Torat Emet 363 | CC-BY-NC | נדחה ממסלול PD בגלל אי-התאמת רישיון |

## פרטי שני מועמדי Public Domain שנשלפו
- Genesis 18:1 — קטע אחד, 52 תווים; SHA-256: `9030f4ffbf13ed54148de1dd802be91627c2842074eae4c93073168ea68b44a9`. מקור הגרסה שהוחזר: `http://www.tanach.us/Tanach.xml`.
- Orach Chayim 117:4 — קטע אחד, 92 תווים; SHA-256: `b3b318d99cab385171f0b36487b6c1164ebc5a162a53c76d400648a84e228112`. מקור הגרסה: רשומת NLI `NNL_ALEPH002084080`, מהדורת Lemberg 1893.

שני הטקסטים נשמרו ב-`public_domain_text_candidates.jsonl` בתור מועמדים לבדיקת מקור/מהדורה. בדיקת SHA-256 ב-CI מאמתת שלמות טקסט בלבד. אין כאן אישור אנושי, אישור משפטי, או הרשאת אימון.

## חלופות רישיון פתוח שאינן Public Domain
- Bava Batra 2a — CC-BY-SA; 6 מקטעים, 701 תווים; SHA-256: `2cbd2aa5edc63c3db0dea835799753fdfe16ad50663602a84444f9da4161ab94`.
- Yerushalmi Berakhot 1:1 — CC-BY; 38 מקטעים, 23,223 תווים; SHA-256: `dc0f4b9f2442aee4f2947d82bdfe1b3619050360ee53edfa6d5e2cb35afb335e`.

הם נשמרים בנפרד ממאגר Public Domain. רישיון CC-BY-SA דורש בדיקת ShareAlike; CC-BY דורש עמידה בתנאי הייחוס. אין להמיר אותם לתווית Public Domain.

## פער שנמצא ברמב״ם
דפי גרסאות מסוימים מציגים את Torat Emet 363 כ-Public Domain, אך הבדיקה המדויקת לקטע המסוים ב-Texts v3 החזירה `CC-BY-NC`. לכן המועמד נדחה. אין להשתמש בו במסלול מסחרי ואין להסיק ממנו שהעותק ההיסטורי של משנה תורה בספרייה הלאומית אינו Public Domain: אלה פריטים/גרסאות נפרדים.
הספרייה הלאומית מציגה ברשומה `NNL_ALEPH990017718130205171` עותק של משנה תורה לרמב״ם כ-Public Domain, לשימוש לכל מטרה. יש לאתר את שכבת הטקסט של אותו עותק, לא להחליף אותה אוטומטית ב-Torat Emet 363.

## שערים
- טקסטים PD במאגר review: 2.
- חלופות CC פתוחות: 2 (מופרדות מ-PD).
- מועמד שנדחה בגלל CC-BY-NC: 1.
- הרשאות אימון מאומתות: 0.
- dataset לא נוצר.
- SFT/LoRA לא הופעל.
- משקולות מודל לא השתנו.
