# דוח הצלבת מקורות — ריצה מלאה 72

תאריך: 24 בדצמבר 2026  
ריצה: [GitHub Actions #72](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/51652592224)  
מודל: `dicta-il/DictaLM-3.0-1.7B-Instruct` · הוראות: `sentence-lab-v3`

## תוצאה

**20 מתוך 20 זוגות הושלמו**, ללא כישלונות. בראשית ל״א:ל״ט דרש ניסיון חוזר אחד בעקבות תשובת JSON פגומה; הניסיון השני הצליח. ירושלמי סוכה, שנכשל ב-timeout בריצה הקודמת, הושלם הפעם.

### 19 מקורות שעברו אימות מלא

מראה מקום, מבנה, מהדורה מדויקת, משפחת רישיון, כתובת ייחוס והתאמת טקסט אומתו עבור 19 מקורות. רשומת ברכות ב׳ ע״א נבדקה בנפרד והוצאה מהמכנה המחמיר בגלל תיעוד מהדורה לא מלא.

| מדד | בסיס | זיכרון מאושר |
|---|---:|---:|
| התאמה תו־לתו למקור המאומת | 6/19 (31.6%) | 13/19 (68.4%) |

הפרש: **+36.8 נקודות אחוז**. חלוקת התוצאות: 6 התאמות בשתי הזרועות, 7 התאמות רק בזיכרון, 0 רק בבסיס, 6 ללא התאמה באף זרוע.

רווח סמך bootstrap מזווג 95% על ההפרש: **+15.8 עד +57.9 נקודות אחוז**.

### כל 20 המחרוזות שאושרו לשימור

| מדד | בסיס | זיכרון מאושר |
|---|---:|---:|
| התאמה למחרוזת המאושרת שסופקה | 7/20 (35.0%) | 14/20 (70.0%) |

הפרש: **+35.0 נקודות אחוז**; רווח סמך bootstrap מזווג 95%: **+15.0 עד +55.0 נקודות אחוז**.

## תוצאות לפי מקור

| מקור | בסיס מדויק | זיכרון מדויק |
|---|---:|---:|
| ברכות ב ע״א, משנה | כן | כן |
| Genesis 31:39 | לא | לא |
| Ezekiel 27:11 | לא | לא |
| Isaiah 11:14 | כן | כן |
| Jeremiah 38:10 | לא | לא |
| Yoma 38a:6 | כן | כן |
| Berakhot 36b:17 | לא | כן |
| Sanhedrin 7a:8 | כן | כן |
| Chullin 94a:7 | כן | כן |
| Jerusalem Talmud Terumot 11:4:3 | לא | כן |
| Jerusalem Talmud Sukkah 2:7:1 | לא | לא |
| Jerusalem Talmud Pesachim 6:1:16 | לא | לא |
| Jerusalem Talmud Bava Kamma 5:2:2 | לא | כן |
| Mishneh Torah, Sales 19:1 | לא | כן |
| Mishneh Torah, Second Tithes and Fourth Year's Fruit 7:2 | כן | כן |
| Mishneh Torah, Appraisals and Devoted Property 4:28 | כן | כן |
| Mishneh Torah, One Who Injures a Person or Property 3:11 | לא | כן |
| Shulchan Arukh, Choshen Mishpat 388:3 | לא | כן |
| Shulchan Arukh, Orach Chayim 117:4 | לא | כן |
| Genesis 1:3 | לא | לא |

המדד בודק שוויון Unicode לאחר NFC בלבד; לא הוסרו ניקוד, טעמים, סימני פיסוק, רווחים פנימיים או הבדלי כתיב. נבחר המועמד הראשון שאינו ריק בכל זרוע.

## בדיקות נוספות

- חמש בדיקות חזרתיות על ברכות ב׳ ע״א: 5/5 מדויקות גם בבסיס וגם בזיכרון; אין יתרון לזיכרון במקור הזה.
- במבחן שתי ריצות נפרד, הזיכרון הוזרק לפרומפט של הסבב השני. המודל לא העתיק את דוגמת ה-fixture במדויק, אלא שמר 3 הצעות חדשות במצב ממתין. זה מאמת את מנגנון ההזרקה והשמירה בלבד.
- כל ההצעות מהניסוי הרב־מקורי נשארו `pending`; אף הצעה לא אושרה אוטומטית.
- משקולות המודל לא השתנו.

## פירוש ומגבלות

התוצאה מראה שיפור מדיד בשימור מדויק של המקור כאשר דוגמת זיכרון מאושרת זמינה. היא אינה מוכיחה שיפור בפרפרזה, בהבנה סמנטית, בנכונות הלכתית או ביכולת כללית לנסח בשפה תורנית. אימות רישיון וייחוס ברמת המהדורה אינו אישור משפטי נפרד לאימון מודל. הרשומות הקיימות מאושרות לשימור טקסט מדויק בלבד; לא בוצע fine-tuning.

## דפי מקור שנבדקו

- [בראשית ל״א](https://www.sefaria.org/Genesis.31?lang=he) · [בראשית א׳:ג׳](https://www.sefaria.org/Genesis.1.3?lang=he)
- [יחזקאל כ״ז](https://www.sefaria.org/Ezekiel.27?lang=he) · [ישעיהו י״א](https://www.sefaria.org/Isaiah.11?lang=he&vhe=hebrew%7CMiqra_according_to_the_Masorah) · [ירמיהו ל״ח](https://www.sefaria.org/Jeremiah.38?lang=he)
- [יומא ל״ח](https://www.sefaria.org/Yoma.38a?lang=he) · [ברכות ל״ו](https://www.sefaria.org/Berakhot.36b?lang=he) · [סנהדרין ז׳](https://www.sefaria.org/Sanhedrin.7a?lang=he) · [חולין צ״ד](https://www.sefaria.org/Chullin.94a?lang=he)
- [ירושלמי תרומות](https://www.sefaria.org/Jerusalem_Talmud_Terumot.11.4?lang=he) · [ירושלמי סוכה](https://www.sefaria.org/Jerusalem_Talmud_Sukkah.2.7?lang=he) · [ירושלמי פסחים](https://www.sefaria.org/Jerusalem_Talmud_Pesachim.6.1?lang=he) · [ירושלמי בבא קמא](https://www.sefaria.org/Jerusalem_Talmud_Bava_Kamma.5.1.1-8.3?lang=he)
- [רמב״ם מכירה](https://www.sefaria.org/Mishneh_Torah%2C_Sales.19.1) · [שו״ע אורח חיים](https://www.sefaria.org/Shulchan_Arukh%2C_Orach_Chayim.117?lang=he) · [ברכות ב׳ ע״א — ויקיטקסט](https://he.wikisource.org/wiki/ברכות_ב_א)
