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

## עדכון מצטבר: 7 קטעי Public Domain מדויקים — 27 בדצמבר 2026

### הרחבת הבדיקות
נוספו 7 זרעי בדיקה מדויקים ל-12 מועמדים הכוללים תנ״ך, בבלי, ירושלמי, שולחן ערוך ורמב״ם. חמש הרצות תחומיות ובלתי תלויות עברו:
- [תנ״ך — 52112837568](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52112837568)
- [בבלי — 52112837561](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52112837561)
- [ירושלמי — 52112837604](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52112837604)
- [שולחן ערוך — 52112837613](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52112837613)
- [רמב״ם — 52112837542](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52112837542)

### שבעת הקטעים שנכנסו לתור pending
| תחום | מראה מקום | מהדורה | רישיון API |
|---|---|---|---|
| תנ״ך | בראשית י״ח:א׳ (Genesis 18:1) | Tanach with Text Only | Public Domain |
| תנ״ך | שמות כ׳:א׳ (Exodus 20:1) | Tanach with Text Only | Public Domain |
| תנ״ך | תהילים א׳:א׳ (Psalms 1:1) | Tanach with Text Only | Public Domain |
| תנ״ך | ישעיהו א׳:א׳ (Isaiah 1:1) | Tanach with Nikkud | Public Domain |
| שולחן ערוך | אורח חיים ל״ט:א׳ | Maginei Eretz, Lemberg 1893 | Public Domain |
| שולחן ערוך | אורח חיים קי״ז:ד׳ | Maginei Eretz, Lemberg 1893 | Public Domain |
| שולחן ערוך | אורח חיים תקפ״ה:א׳ | Maginei Eretz, Lemberg 1893 | Public Domain |

הקטעים הוחזרו מהגרסה המדויקת ב-Texts API, עם מקור הגרסה ושפה עברית. SHA-256 לכל קטע נשמר בקובץ המועמדים. בדיקה מול צילום המקור, בדיקת נוסח והחלטת רישוי סופית עדיין נדרשות.

### מסלולים שלא קודמו ל-PD
- בבלי בבא בתרא ב׳ ע״א — CC-BY-SA: נשאר חלופת רישיון פתוח ולא PD.
- ירושלמי ברכות א׳:א׳, מהדורת גוגנהיימר — CC-BY: נשאר חלופת רישיון פתוח ולא PD.
- רמב״ם: מראה מקום אחד ב-Torat Emet 363 הציג סתירה בין תווית המהדורה (PD) לבין רישיון ה-API (CC-BY-NC). שני מראי מקום נוספים החזירו רישיון שאינו PD. שלושתם מחוץ לתור ה-PD.
- הוספו בדיקות מפורשות לשפה העברית ולסתירת רישיון בין דף מהדורה לבין API.

### יצירת קובץ המועמדים המאוחד
נוסף `collect_public_domain_text_candidates.py`, המאחד דוחות רק אם כל התנאים עברו: מראה מקום תקין, מהדורה מדויקת, רישיון Public Domain ב-API, שפה עברית, מקור גרסה ו-SHA-256 תואם. כל רישיון CC, רישיון non-commercial, סתירה או תוצאה בלתי פתורה מופרדים מהקובץ.
- [הרצת איסוף וולידציה מאוחדת 52113329475](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52113329475) הסתיימה ב-success.
- בדיקות collector: 8/8; בדיקות validator: 6/6.
- התוצאה: 7 מועמדים ייחודיים, 2 חלופות CC, 1 סתירת רישוי ו-2 מקרים לא פתורים ברמב״ם.
- קובץ המועמדים המאוחד הועתק לענף: `public_domain_text_candidates.jsonl`.
- [בדיקת integrity עצמאית 52113683873](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52113683873) עברה לאחר עדכון הקובץ: כל 7 הרשומות נבדקו, כל ה-hashes תואמים וכל הרשומות נשארו pending.

### מעמד
שבעת הקטעים אינם dataset אימון ואינם מאושרים לשימוש באימון: הם תור review עם רישיון API מזוהה, אך עדיין ממתינים לאימות המקור/המהדורה מול צילום ולבדיקת זכויות/היקף. הרשאות אימון מאומתות: 0; לא נוצר dataset; לא הופעל SFT/LoRA ולא שונו משקולות.

## הרחבת דגימה שנייה: 19 קטעים — 27 בדצמבר 2026
### תוצאות חמש ההרצות
הוספנו 12 מראי מקום נוספים: שישה לתנ״ך ושישה לאורח חיים. כל חמש ההרצות הסתיימו ב-success:
- [Tanakh 52113857077](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52113857077)
- [Bavli 52113857044](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52113857044)
- [Yerushalmi 52113857138](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52113857138)
- [Shulchan Aruch 52113857082](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52113857082)
- [Rambam 52113857041](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52113857041)

### קובץ האיסוף המאוחד
[הרצת האיסוף 52113857109](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52113857109) הסתיימה ב-success:
- 19 קטעים מדויקים ב-Public Domain: 10 תנ״ך ו-9 שולחן ערוך.
- 2 חלופות רישיון פתוח נפרדות: בבלי CC-BY-SA, ירושלמי CC-BY.
- רמב״ם: סתירת רישיון אחת (דף מהדורה PD מול Texts API CC-BY-NC), ועוד 2 תוצאות לא תואמות. אף אחת מהן לא הוכנסה לתור PD.
- כל 19 ה-SHA-256 אומתו; כל הקטעים עברית; כולם pending בלבד.
- קובץ התור בענף `public_domain_text_candidates.jsonl` עודכן ל-19 רשומות מלאות, לרבות מקור גרסה ו-`api_language_matches=true`.

הערה: זהו תור טקסטים מועמדים, לא מאגר אימון. טרם בוצעה השוואת כל קטע מול צילום/סריקה, לא ניתנה הרשאת אימון, לא נוצר dataset ולא הופעל SFT/LoRA.
