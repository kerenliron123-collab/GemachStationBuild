# טופס בדיקה והחלטה אנושית — 20 מקורות

קובץ זה מיועד לעיון ולתיעוד החלטה נפרדת לכל מקור בתור. הוא אינו קובע שהמקור נכון, אינו מאשר פרפרזה ואינו מעביר מקור לזיכרון בעצמו.

**הוראה מחייבת:** רק החלטה מפורשת מסוג `approved`, יחד עם חמש בדיקות מקור מתועדות וראיות לכל בדיקה, תוכל להפיק רשומת שימור מדויק. הבדיקות יכולות להיות ביקורת עצמאית מתועדת או בדיקה אנושית מזוהה. ביקורת של העוזר חייבת להישמר בנפרד בשדה `verification_provenance` ואסור לסמן אותה כאילו אדם ביצע אותה.

**הבחנה חשובה:** הסכמה מפורשת של המשתמש לשימור עותק מדויק נרשמת בשדה `user_consent`. היא אינה מחליפה את בדיקת המקור, ואינה מאשרת פרפרזה. כל עוד `decision` הוא `null`, המקור נשאר בהמתנה ואינו מתווסף לזיכרון המאושר. גם לאחר אישור, `approved_text` נלקח מה־`source_text` הקנוני בלבד.

קובץ ההחלטות למילוי הוא `human_source_review_decisions.jsonl`. אין לערוך בו את `source_text` או את טביעת המקור. ממלאים את `decision`, את חמשת שדות `checks`, את ההפניה והמהדורה שאומתו בפועל, ואת פרטי המאשר. הוראות הפעלה נמצאות בסוף המסמך.

## תמונת מצב

- 20 מקורות: ארבעה בכל אחד מחמשת התחומים.
- 17 עברו אימות טכני של הפניה, מהדורה, רישיון, נוסח וייחוס; 3 עדיין דורשים בירור.
- מקור אחד אושר לשימור מדויק בעקבות הסכמה מפורשת וביקורת מקור עצמאית מתועדת.
- 19 המקורות האחרים נשארים `pending_human_review`.
- לא אושר אף נוסח שנוצר בידי מודל.

## 1. Genesis — Genesis 31.39

- **מזהה בדיקה:** `source-preservation-tanakh-d898ea63697883bb`
- **תחום:** `tanakh`
- **הפניה המוצעת:** Genesis 31.39
- **הפניה מנורמלת לפי API:** Genesis 31:39
- **סטטוס API וביקורת עצמאית:** מראה מקום, מבנה, מהדורה, רישיון, נוסח וייחוס אומתו; פרטי הראיות בקובץ `GENESIS_31_39_SOURCE_EVIDENCE.md`.
- **הסכמת משתמש:** התקבלה ב־23.12.2026 לשימור מילולי בלבד.
- **סוג המאמת:** ביקורת עצמאית של העוזר, לא בדיקה אנושית של המשתמש.
- **סטטוס החלטה:** `approved` לשימור העתק מדויק בלבד; פורסם לזיכרון המאושר לאחר מעבר workflow [51402502458](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/51402502458).
- **ייחוס קנוני:** https://he.wikisource.org/wiki/מקרא_על_פי_המסורה
- **מהדורה:** Miqra according to the Masorah
- **רישיון:** CC-BY-SA
- **ייחוס:** https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%AA%D7%9E%D7%A9:Dovi/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Tanakh/Torah/Genesis/Hebrew/Miqra%20according%20to%20the%20Masorah.json
- **נוסח המקור המדויק (לעיון בלבד):**

> טְרֵפָה֙ לֹא־הֵבֵ֣אתִי אֵלֶ֔יךָ אָנֹכִ֣י אֲחַטֶּ֔נָּה מִיָּדִ֖י תְּבַקְשֶׁ֑נָּה גְּנֻֽבְתִ֣י י֔וֹם וּגְנֻֽבְתִ֖י לָֽיְלָה׃

בדיקות ביקורת המקור שהושלמו בידי העוזר (עם ראיות מקושרות):
- [x] מראה מקום: Genesis 31:39 אומת מול Sefaria Ref API.
- [x] מהדורה: Miqra according to the Masorah אומתה מול Texts v3.
- [x] נוסח המקור: התאמה מלאה, לרבות סימני ניקוד וטעמים, אומתה מול תוצאת API ותצוגת ספריא.
- [x] רישיון: CC BY-SA 4.0 אומת מול דף המהדורה ומבוא הרישיון.
- [x] ייחוס: כתובת הייחוס הישנה נפתרה לדף הקנוני ותאמה ל־versionSource.

**תוצאה:** הרשומה נשמרה בזיכרון המאושר כמקור שני, לאחר שה־workflow בדק את טביעת המקור והראיות. לא סומנו שדות `human_checks`; הביקורת מתועדת כ־`assistant_independent_source_audit`.

הסימון לעיל מתעד ביקורת עצמאית בלבד ואינו טוען שהמשתמש בדק סעיפים אלה בעצמו. הסכמת המשתמש לשימור מדויק ניתנה בנפרד.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 2. Ezekiel — Ezekiel 27.11

- **מזהה בדיקה:** `source-preservation-tanakh-75c8b23f534463c7`
- **תחום:** `tanakh`
- **הפניה המוצעת:** Ezekiel 27.11
- **הפניה מנורמלת לפי API:** Ezekiel 27:11
- **סטטוס API:** עבר בדיקת API טכנית — עדיין נדרשת בדיקה אנושית
- **מהדורה:** Miqra according to the Masorah
- **רישיון:** CC-BY-SA
- **ייחוס:** https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%AA%D7%9E%D7%A9:Dovi/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Tanakh/Prophets/Ezekiel/Hebrew/Miqra%20according%20to%20the%20Masorah.json
- **נוסח המקור המדויק (לעיון בלבד):**

> בְּנֵ֧י אַרְוַ֣ד וְחֵילֵ֗ךְ עַל־חוֹמוֹתַ֙יִךְ֙ סָבִ֔יב וְגַ֨מָּדִ֔ים בְּמִגְדְּלוֹתַ֖יִךְ הָי֑וּ שִׁלְטֵיהֶ֞ם תִּלּ֤וּ עַל־חוֹמוֹתַ֙יִךְ֙ סָבִ֔יב הֵ֖מָּה כָּלְל֥וּ יׇפְיֵֽךְ׃

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 3. Isaiah — Isaiah 11.14

- **מזהה בדיקה:** `source-preservation-tanakh-f0dc58c811cecc5b`
- **תחום:** `tanakh`
- **הפניה המוצעת:** Isaiah 11.14
- **הפניה מנורמלת לפי API:** Isaiah 11:14
- **סטטוס API:** עבר בדיקת API טכנית — עדיין נדרשת בדיקה אנושית
- **מהדורה:** Miqra according to the Masorah
- **רישיון:** CC-BY-SA
- **ייחוס:** https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%AA%D7%9E%D7%A9:Dovi/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Tanakh/Prophets/Isaiah/Hebrew/Miqra%20according%20to%20the%20Masorah.json
- **נוסח המקור המדויק (לעיון בלבד):**

> וְעָפ֨וּ בְכָתֵ֤ף פְּלִשְׁתִּים֙ יָ֔מָּה יַחְדָּ֖ו יָבֹ֣זּוּ אֶת־בְּנֵי־קֶ֑דֶם אֱד֤וֹם וּמוֹאָב֙ מִשְׁל֣וֹחַ יָדָ֔ם וּבְנֵ֥י עַמּ֖וֹן מִשְׁמַעְתָּֽם׃

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 4. Jeremiah — Jeremiah 38.10

- **מזהה בדיקה:** `source-preservation-tanakh-93f55d26fbecc1ba`
- **תחום:** `tanakh`
- **הפניה המוצעת:** Jeremiah 38.10
- **הפניה מנורמלת לפי API:** Jeremiah 38:10
- **סטטוס API:** עבר בדיקת API טכנית — עדיין נדרשת בדיקה אנושית
- **מהדורה:** Miqra according to the Masorah
- **רישיון:** CC-BY-SA
- **ייחוס:** https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%AA%D7%9E%D7%A9:Dovi/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Tanakh/Prophets/Jeremiah/Hebrew/Miqra%20according%20to%20the%20Masorah.json
- **נוסח המקור המדויק (לעיון בלבד):**

> וַיְצַוֶּ֣ה הַמֶּ֔לֶךְ אֵ֛ת עֶבֶד־מֶ֥לֶךְ הַכּוּשִׁ֖י לֵאמֹ֑ר קַ֣ח בְּיָדְךָ֤ מִזֶּה֙ שְׁלֹשִׁ֣ים אֲנָשִׁ֔ים וְֽהַעֲלִ֜יתָ אֶֽת־יִרְמְיָ֧הוּ הַנָּבִ֛יא מִן־הַבּ֖וֹר בְּטֶ֥רֶם יָמֽוּת׃

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 5. Yoma — Yoma 38a.6

- **מזהה בדיקה:** `source-preservation-gemara_bavli-867f1ff2dafcfcdc`
- **תחום:** `gemara_bavli`
- **הפניה המוצעת:** Yoma 38a.6
- **הפניה מנורמלת לפי API:** Yoma 38a:6
- **סטטוס API:** עבר בדיקת API טכנית — עדיין נדרשת בדיקה אנושית
- **מהדורה:** Wikisource Talmud Bavli
- **רישיון:** CC-BY-SA
- **ייחוס:** http://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Moed/Yoma/Hebrew/Wikisource%20Talmud%20Bavli.json
- **נוסח המקור המדויק (לעיון בלבד):**

> הוגרס בן לוי היה יודע פרק בשיר ולא רצה ללמד בן קמצר לא רצה ללמד על מעשה הכתב על הראשונים נאמר (משלי י, ז) זכר צדיק לברכה ועל אלו נאמר (משלי י, ז) ושם רשעים ירקב

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 6. Berakhot — Berakhot 36b.17

- **מזהה בדיקה:** `source-preservation-gemara_bavli-8c6b91ce92d51402`
- **תחום:** `gemara_bavli`
- **הפניה המוצעת:** Berakhot 36b.17
- **הפניה מנורמלת לפי API:** Berakhot 36b:17
- **סטטוס API:** עבר בדיקת API טכנית — עדיין נדרשת בדיקה אנושית
- **מהדורה:** Wikisource Talmud Bavli
- **רישיון:** CC-BY-SA
- **ייחוס:** http://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Zeraim/Berakhot/Hebrew/Wikisource%20Talmud%20Bavli.json
- **נוסח המקור המדויק (לעיון בלבד):**

> אמרי ליה רבנן למרימר כס זנגבילא ביומא דכפורי פטור והא אמר רבא האי המלתא דאתיא מבי הנדואי שריא ומברכין עליה בפה"א לא קשיא הא ברטיבתא הא ביבשתא

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 7. Sanhedrin — Sanhedrin 7a.8

- **מזהה בדיקה:** `source-preservation-gemara_bavli-65c3bb2dddb2b693`
- **תחום:** `gemara_bavli`
- **הפניה המוצעת:** Sanhedrin 7a.8
- **הפניה מנורמלת לפי API:** Sanhedrin 7a:8
- **סטטוס API:** עבר בדיקת API טכנית — עדיין נדרשת בדיקה אנושית
- **מהדורה:** Wikisource Talmud Bavli
- **רישיון:** CC-BY-SA
- **ייחוס:** http://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Nezikin/Sanhedrin/Hebrew/Wikisource%20Talmud%20Bavli.json
- **נוסח המקור המדויק (לעיון בלבד):**

> ההוא דהוה קאמר ואזיל טוביה דשמע ואדיש חלפוה בישתיה מאה א"ל שמואל לרב יהודה קרא כתיב פוטר מים ראשית מדון ריש מאה דיני

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 8. Chullin — Chullin 94a.7

- **מזהה בדיקה:** `source-preservation-gemara_bavli-c9ed9b3aae6acfa0`
- **תחום:** `gemara_bavli`
- **הפניה המוצעת:** Chullin 94a.7
- **הפניה מנורמלת לפי API:** Chullin 94a:7
- **סטטוס API:** עבר בדיקת API טכנית — עדיין נדרשת בדיקה אנושית
- **מהדורה:** Wikisource Talmud Bavli
- **רישיון:** CC-BY-SA
- **ייחוס:** http://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Kodashim/Chullin/Hebrew/Wikisource%20Talmud%20Bavli.json
- **נוסח המקור המדויק (לעיון בלבד):**

> מ"ט איקפד אמר אביי תרנגולת טרפה הואי ויהבה ניהליה במר דשחוטה רבא אמר אנפקא אמר ליה לאשקויי ואשקייה חמרא מזיגא

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 9. Jerusalem Talmud Terumot — Jerusalem Talmud Terumot 11.4.3

- **מזהה בדיקה:** `source-preservation-gemara_yerushalmi-2722de7dd33de4e4`
- **תחום:** `gemara_yerushalmi`
- **הפניה המוצעת:** Jerusalem Talmud Terumot 11.4.3
- **הפניה מנורמלת לפי API:** Jerusalem Talmud Terumot 11:4:3
- **סטטוס API:** עבר בדיקת API טכנית — עדיין נדרשת בדיקה אנושית
- **מהדורה:** The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015
- **רישיון:** CC-BY
- **ייחוס:** https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Zeraim/Jerusalem%20Talmud%20Terumot/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json
- **נוסח המקור המדויק (לעיון בלבד):**

> וְאֵלּוּ הֵן הַחֲדָשׁוֹת כָּל זְמָן שֶׁהַבִּרְיוֹת רְגִילִים לַחֲבוֹט. רִבִּי אָחָא אָמַר עַד שְׁלֹשִׁים יוֹם.

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 10. Jerusalem Talmud Sukkah — Jerusalem Talmud Sukkah 2.7.1

- **מזהה בדיקה:** `source-preservation-gemara_yerushalmi-6999f28370d32826`
- **תחום:** `gemara_yerushalmi`
- **הפניה המוצעת:** Jerusalem Talmud Sukkah 2.7.1
- **הפניה מנורמלת לפי API:** Jerusalem Talmud Sukkah 2:7:1
- **סטטוס API:** עבר בדיקת API טכנית — עדיין נדרשת בדיקה אנושית
- **מהדורה:** The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015
- **רישיון:** CC-BY
- **ייחוס:** https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Moed/Jerusalem%20Talmud%20Sukkah/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json
- **נוסח המקור המדויק (לעיון בלבד):**

> משנה:  רַבִּי אֱלִיעֶזֶר אוֹמֵר אַרְבַּע עֶשְׂרֵה סְעוּדוֹת חַיָיב אָדָם לוֹכַל בַּסּוּכָּה אַחַת בַּיּוֹם וְאַחַת בַּלַּיְלָה. וַחֲכָמִים אוֹמְרִים אֵין לַדָּבָר קִיצְבָה חוּץ מִלֵּילֵי יוֹם טוֹב הָרִאשׁוֹן בִּלְבָד. וְעוֹד אָמַר רַבִּי אֱלִיעֶזֶר מִי שֶׁלֹּא אָכַל לֵילֵי יוֹם טוֹב הָרִאשׁוֹן מַשְׁלִים בְּלֵילֵי יוֹם טוֹב הָאַחֲרוֹן. וַחֲכָמִים אוֹמְרִים אֵין לַדָּבָר תַּשְׁלוּמִין וְעַל זֶה נֶאֱמַר מְעוּוָת לֹא יוּכַל לִתְקוֹן וְחֶסְרוֹן לֹא יוּכַל לְהִימָּנוֹת:

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 11. Jerusalem Talmud Pesachim — Jerusalem Talmud Pesachim 6.1.16

- **מזהה בדיקה:** `source-preservation-gemara_yerushalmi-96b8fa495c672941`
- **תחום:** `gemara_yerushalmi`
- **הפניה המוצעת:** Jerusalem Talmud Pesachim 6.1.16
- **הפניה מנורמלת לפי API:** Jerusalem Talmud Pesachim 6:1:16
- **סטטוס API:** עבר בדיקת API טכנית — עדיין נדרשת בדיקה אנושית
- **מהדורה:** The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015
- **רישיון:** CC-BY
- **ייחוס:** https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Moed/Jerusalem%20Talmud%20Pesachim/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json
- **נוסח המקור המדויק (לעיון בלבד):**

> הַרְכָּבוֹ וַהֲבָאָתוֹ מִחוּץ לַתְּחוּם. לֹא אָמַר אֶלָּא חוּץ לִרוּשָׁלֵם. הָא חוּץ לָעֲזְרְה מוּתָּר מִשּׁוּם שְׁבוּת שֶׁהִתִּירוּ בַמִּקְדָּשׁ.

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 12. Jerusalem Talmud Bava Kamma — Jerusalem Talmud Bava Kamma 5.2.2

- **מזהה בדיקה:** `source-preservation-gemara_yerushalmi-0cea43ba30caedb7`
- **תחום:** `gemara_yerushalmi`
- **הפניה המוצעת:** Jerusalem Talmud Bava Kamma 5.2.2
- **הפניה מנורמלת לפי API:** Jerusalem Talmud Bava Kamma 5:2:2
- **סטטוס API:** עבר בדיקת API טכנית — עדיין נדרשת בדיקה אנושית
- **מהדורה:** The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015
- **רישיון:** CC-BY
- **ייחוס:** https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Nezikin/Jerusalem%20Talmud%20Bava%20Kamma/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json
- **נוסח המקור המדויק (לעיון בלבד):**

> הלכה:  הַקַּדָּר שֶׁהִנִּיחַ קְּדֵירוֹתָיו כול׳. הִכְנִיס קְּדֵירוֹתָיו לַחֲצַר בַּעַל הַבַּיִת שֶׁלֹּא בִּרְשׁוּת וּבָא שׁוֹר מִמָּקוֹם אַחֵר וְשִׁבְּרָן פָּטוּר. הוּזַּק בָּהֶן פָּטוּר. הָדָא אָמְרָה. הַקֶּרֶן פְּטוּרָה בֶחָצֵר שֶׁאֵינָהּ שֶׁלִּשְׁנֵיהֶן.

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 13. Mishneh Torah, Sales — Mishneh Torah, Sales 19.1

- **מזהה בדיקה:** `source-preservation-rambam-cbd2cd997cb2aad9`
- **תחום:** `rambam`
- **הפניה המוצעת:** Mishneh Torah, Sales 19.1
- **הפניה מנורמלת לפי API:** Mishneh Torah, Sales 19:1
- **סטטוס API:** עבר בדיקת API טכנית — עדיין נדרשת בדיקה אנושית
- **מהדורה:** Wikisource Mishneh Torah
- **רישיון:** CC-BY-SA
- **ייחוס:** http://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Kinyan/Mishneh%20Torah%2C%20Sales/Hebrew/Wikisource%20Mishneh%20Torah.json
- **נוסח המקור המדויק (לעיון בלבד):**

> אסור למוכר למכור לחבירו קרקע או מטלטלין שיש בה עסיקין ויש בה דין עד שיודיעו שאע"פ שהאחריות עליו אין אדם רוצה שיתן מעותיו ויורד לדין ויהיה נתבע מאחרים.

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 14. Mishneh Torah, Second Tithes and Fourth Year's Fruit — Mishneh Torah, Second Tithes and Fourth Year's Fruit 7.2

- **מזהה בדיקה:** `source-preservation-rambam-3b2155fcce1a08a3`
- **תחום:** `rambam`
- **הפניה המוצעת:** Mishneh Torah, Second Tithes and Fourth Year's Fruit 7.2
- **הפניה מנורמלת לפי API:** Mishneh Torah, Second Tithes and Fourth Year's Fruit 7:2
- **סטטוס API:** עבר בדיקת API טכנית — עדיין נדרשת בדיקה אנושית
- **מהדורה:** Wikisource Mishneh Torah
- **רישיון:** CC-BY-SA
- **ייחוס:** http://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Zeraim/Mishneh%20Torah%2C%20Second%20Tithes%20and%20Fourth%20Year%27s%20Fruit/Hebrew/Wikisource%20Mishneh%20Torah.json
- **נוסח המקור המדויק (לעיון בלבד):**

> זה חומר בלקוח בכסף מעשר מפירות מעשר עצמן ואם נטמא בולד הטומאה מדבריהם יפדו ויאכלו בירושלים.

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 15. Mishneh Torah, Appraisals and Devoted Property — Mishneh Torah, Appraisals and Devoted Property 4.28

- **מזהה בדיקה:** `source-preservation-rambam-01d3a81648ce5276`
- **תחום:** `rambam`
- **הפניה המוצעת:** Mishneh Torah, Appraisals and Devoted Property 4.28
- **הפניה מנורמלת לפי API:** Mishneh Torah, Appraisals and Devoted Property 4:28
- **סטטוס API:** עבר בדיקת API טכנית — עדיין נדרשת בדיקה אנושית
- **מהדורה:** Wikisource Mishneh Torah
- **רישיון:** CC-BY-SA
- **ייחוס:** http://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Haflaah/Mishneh%20Torah%2C%20Appraisals%20and%20Devoted%20Property/Hebrew/Wikisource%20Mishneh%20Torah.json
- **נוסח המקור המדויק (לעיון בלבד):**

> הלוקח שדה מאביו או משאר המורישין אותו והקדישה בין שהקדישה אחר מות אביו או מורישו ובין שהקדישה בחיי אביו או שאר מורישיו ואח"כ מת אביו הרי זה כשדה אחוזה שנאמר ואם את שדה מקנתו אשר לא משדה אחוזתו שדה שאינה ראויה להיות שדה אחוזה יצאת זו שראויה לו ליורשה.

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 16. Mishneh Torah, One Who Injures a Person or Property — Mishneh Torah, One Who Injures a Person or Property 3.11

- **מזהה בדיקה:** `source-preservation-rambam-e26d206d4963e10b`
- **תחום:** `rambam`
- **הפניה המוצעת:** Mishneh Torah, One Who Injures a Person or Property 3.11
- **הפניה מנורמלת לפי API:** Mishneh Torah, One Who Injures a Person or Property 3:11
- **סטטוס API:** עבר בדיקת API טכנית — עדיין נדרשת בדיקה אנושית
- **מהדורה:** Wikisource Mishneh Torah
- **רישיון:** CC-BY-SA
- **ייחוס:** http://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Nezikim/Mishneh%20Torah%2C%20One%20Who%20Injures%20a%20Person%20or%20Property/Hebrew/Wikisource%20Mishneh%20Torah.json
- **נוסח המקור המדויק (לעיון בלבד):**

> במה דברים אמורים במכובד אבל אדם שהוא מבוזה ואינו מקפיד בכל אלו הדברים וכיוצא בהן אינו נוטל אלא לפי מה שראוי לו וכמו שיראו הדיינים שהוא ראוי [י] ליטול. לפי שיש בני אדם כעורין שאין מקפידין על בושתם וכל היום מבזים עצמן בכל מיני ביזוי דרך שחוק וקלות ראש או כדי ליטול פרוטה אחת מן הלצים המשחקים עמהם.

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 17. Shulchan Arukh, Orach Chayim — Shulchan Arukh, Orach Chayim 117.4

- **מזהה בדיקה:** `source-preservation-shulchan_aruch-8b59fda9120fb9e9`
- **תחום:** `shulchan_aruch`
- **הפניה המוצעת:** Shulchan Arukh, Orach Chayim 117.4
- **הפניה מנורמלת לפי API:** Shulchan Arukh, Orach Chayim 117:4
- **סטטוס API:** דורש בירור נוסף — אין לראות בהפניה/מהדורה מאומתות
- **מהדורה:** Maginei Eretz Shulchan Aruch Orach Chaim, Lemberg, 1893
- **רישיון:** Public Domain
- **ייחוס:** https://www.nli.org.il/he/books/NNL_ALEPH002084080
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Halakhah/Shulchan%20Arukh/Shulchan%20Arukh%2C%20Orach%20Chayim/Hebrew/Maginei%20Eretz%20Shulchan%20Aruch%20Orach%20Chaim%2C%20Lemberg%2C%201893.json
- **נוסח המקור המדויק (לעיון בלבד):**

> אם לא שאל מטר בימות  הגשמים מחזירין אותו  אע"פ ששאל  טל אבל אם שאל מטר ולא טל אין מחזירין אותו:

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 18. Shulchan Arukh, Choshen Mishpat — Shulchan Arukh, Choshen Mishpat 312.14

- **מזהה בדיקה:** `source-preservation-shulchan_aruch-2de9124684bcdccd`
- **תחום:** `shulchan_aruch`
- **הפניה המוצעת:** Shulchan Arukh, Choshen Mishpat 312.14
- **הפניה מנורמלת לפי API:** Shulchan Arukh, Choshen Mishpat 312:14
- **סטטוס API:** דורש בירור נוסף — אין לראות בהפניה/מהדורה מאומתות
- **מהדורה:** Shulhan Arukh, Hoshen ha-Mishpat, Lemberg, 1898
- **רישיון:** Public Domain
- **ייחוס:** https://www.nli.org.il/he/books/NNL_ALEPH002097773
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Halakhah/Shulchan%20Arukh/Shulchan%20Arukh%2C%20Choshen%20Mishpat/Hebrew/Shulhan%20Arukh%2C%20Hoshen%20ha-Mishpat%2C%20Lemberg%2C%201898.json
- **נוסח המקור המדויק (לעיון בלבד):**

> מקום שנוהגין שיש להם ראש שנה קבוע לשכירות הבתים וראובן שכר בית משמעון לשנה אחת ואחר שכלתה השנה  נשאר בבית  חדש אחד ולא דברו זה עם זה כלום בשכירות שנה הבאה ורצה ראובן לצאת מהבית ושמעון מעכב על ידו שלא לצאת עד תשלום שנה שניה  הדין עם  שמעון:  הגה  שנים שהיו דרים בבית והיו חולקים על הבית ואח"כ נתחייב אחד בדין צריך לצאת אפי' באמצע החורף  אע"פ שלא הודיעו חבירו  מקודם (עיין ב"י) :

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 19. Shulchan Arukh, Choshen Mishpat — Shulchan Arukh, Choshen Mishpat 388.3

- **מזהה בדיקה:** `source-preservation-shulchan_aruch-a932a57ff15306a0`
- **תחום:** `shulchan_aruch`
- **הפניה המוצעת:** Shulchan Arukh, Choshen Mishpat 388.3
- **הפניה מנורמלת לפי API:** Shulchan Arukh, Choshen Mishpat 388:3
- **סטטוס API:** עבר בדיקת API טכנית — עדיין נדרשת בדיקה אנושית
- **מהדורה:** Shulhan Arukh, Hoshen ha-Mishpat, Lemberg, 1898
- **רישיון:** Public Domain
- **ייחוס:** https://www.nli.org.il/he/books/NNL_ALEPH002097773
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Halakhah/Shulchan%20Arukh/Shulchan%20Arukh%2C%20Choshen%20Mishpat/Hebrew/Shulhan%20Arukh%2C%20Hoshen%20ha-Mishpat%2C%20Lemberg%2C%201898.json
- **נוסח המקור המדויק (לעיון בלבד):**

> אנסו המלך למוסר זה עד שיראה לו ממון  חבירו שהוא בורח מלפניו  והראה לו מפני האונס ה"ז  פטור  שאם לא יראה לו יכהו או ימיתהו:

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## 20. Shulchan Arukh, Choshen Mishpat — Shulchan Arukh, Choshen Mishpat 34.34

- **מזהה בדיקה:** `source-preservation-shulchan_aruch-096efd674909f7da`
- **תחום:** `shulchan_aruch`
- **הפניה המוצעת:** Shulchan Arukh, Choshen Mishpat 34.34
- **הפניה מנורמלת לפי API:** Shulchan Arukh, Choshen Mishpat 34:34
- **סטטוס API:** דורש בירור נוסף — אין לראות בהפניה/מהדורה מאומתות
- **מהדורה:** Shulhan Arukh, Hoshen ha-Mishpat, Lemberg, 1898
- **רישיון:** Public Domain
- **ייחוס:** https://www.nli.org.il/he/books/NNL_ALEPH002097773
- **קובץ/מקור נתונים:** https://storage.googleapis.com/sefaria-export/json/Halakhah/Shulchan%20Arukh/Shulchan%20Arukh%2C%20Choshen%20Mishpat/Hebrew/Shulhan%20Arukh%2C%20Hoshen%20ha-Mishpat%2C%20Lemberg%2C%201898.json
- **נוסח המקור המדויק (לעיון בלבד):**

> חזרת טבח שהיה בודק לעצמו ומוכר ויצא טריפה מתחת ידו  שילבש  שחורים ויתכסה שחורים  וילך למקום שאין מכירים אותו ויחזיר אבידה בדבר חשוב או יוציא טריפה מתחת ידו בדבר חשוב  (וע' בי"ד סי' קי"ט) :

בדיקה אנושית נדרשת:
- [ ] בדקתי את מראה המקום מול המקור עצמו.
- [ ] בדקתי שזו המהדורה שאותה מבקשים לשמר.
- [ ] השוויתי את נוסח המקור המלא, כולל אותיות וסימנים, למקור.
- [ ] בדקתי את פרטי הרישיון.
- [ ] בדקתי את פרטי הייחוס.

החלטה (יש לבחור אחת בקובץ JSONL):
- `approved` — אישור לשימור העתק מדויק בלבד.
- `rejected` — דחייה; לא ייכנס לזיכרון המאושר.
- `needs_clarification` — נדרש בירור; לא ייכנס לזיכרון המאושר.
- `null` — טרם התקבלה החלטה.

הערה: מעבר בדיקת API אינו אישור אנושי. גם החלטת `approved` אינה אישור לניסוח מחדש, לפרשנות או לתוכן שנוצר בידי מודל.

---

## הפעלת בדיקת ההחלטות

לאחר מילוי קובץ ה-JSONL, מתוך תיקיית המאגר:

```bash
python lab/sentence_learning/record_source_review_decisions.py \
  --queue lab/sentence_learning/validated_pending_source_approval_queue.jsonl \
  --decisions lab/sentence_learning/human_source_review_decisions.jsonl \
  --existing-approvals lab/sentence_learning/human_approvals.jsonl \
  --output smoke/human_approvals_candidate.jsonl \
  --summary smoke/source_review_decision_summary.json
```

הפקודה בודקת שכל 20 המזהים מופיעים פעם אחת, שטביעות המקור תואמות לתור המקורי, ושכל אישור כולל חמש בדיקות חיוביות, הפניה ומהדורה שאומתו, שם מאשר, תאריך והערה. היא תפיק קובץ מועמד נפרד; **היא לא תכתוב מעל** `human_approvals.jsonl` ולא תפעיל ניסוי למידה.

רשומות `rejected`, `needs_clarification` ו-`null` לא יתווספו לזיכרון. גם קובץ המועמד אינו משנה את העורך או את משקלי המודל. יש לבדוק אותו לפני שמחליפים ידנית את קובץ האישורים.

