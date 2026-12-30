# בדיקת הרחבת מקורות להערכה עיוורת — 29 בדצמבר 2026

## מטרת הבדיקה
לאתר שלושה מקורות אפשריים נוספים כדי להרחיב את קבוצת 17 המקורות שכבר אושרו להערכה עיוורת פרטית. הבדיקה הנוכחית היא בדיקת קטלוג, מהדורה ורישוי בלבד. היא אינה יוצרת הרשאות שימוש, אינה מאשרת מקור לשימור, ואינה מתירה יצירת תשובות מודל.

## מצב מאומת
- קיימות 17 הרשאות פעילות ונפרדות ל-`private_blind_evaluation_only`.
- לכל 17 המקורות נשמרו נעילות: אין הרשאת שליפה כללית, שכתוב, SFT, LoRA או עדכון משקולות.
- תור המקורות הקיים אינו מספק שלושה מקורות נוספים נקיים שאפשר להפעיל מיד:
  - חושן משפט 312:14 ו-34:34: אין אישור שימור מקור; קיימים פער התאמה טכניים מול רשומת המקור, והוכחה סותרת לגבי הרישוי של מהדורת למברג 1898.
  - חושן משפט 388:3: קיים אישור שימור נוסח, אך נשארה סתירת רישוי בין תווית Public Domain ב-Sefaria לבין רשומת NLI המקושרת שמציינת זכויות יוצרים וללא רישיון שימוש.
  - בראשית 31:39 ובראשית 1:3 נשארים מוחרגים מה-holdout החדש בגלל שימוש קודם/חפיפה למבחן ציבורי.
- שני הפריטים החסרים באישור מקור אינם ניתנים לקידום אוטומטי. אין לשנות את החלטות המקור או את הרשאות ה-Blind על סמך בדיקת הקטלוג בלבד.

## שלושה מועמדים לבדיקה מדויקת — עדיין לא מאושרים

| מזהה מוצע | מראה מקום | מהדורה/גרסה מדויקת | ראיית רישוי וייחוס ראשונית | סטטוס |
|---|---|---|---|---|
| CAND-EXODUS-20-1 | שמות כ׳:א׳ (Exodus 20:1) | `Miqra according to the Masorah` | Sefaria מציג את גרסת MAM כמקור מוויקיטקסט וברישיון CC-BY-SA; יש לאמת את רשומת הגרסה המדויקת עבור המיקום המבוקש ואת קישור הייחוס לפני אישור. | מועמד; דורש שליפה מדויקת ואימות |
| CAND-BM-27A-1 | בבא מציעא כ״ז ע״א, קטע 1 | `Wikisource Talmud Bavli` | דף Sefaria המכוון לגרסה זו מציג מקור `he.wikisource.org` ורישיון CC-BY-SA. | מועמד; דורש שליפה מדויקת ואימות |
| CAND-YER-MK-1-7-3 | ירושלמי מועד קטן א׳:ז׳:ג׳ | `The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015` | דף Sefaria מציג את המהדורה העברית, מקור NLI ורישיון CC-BY. יש לאמת את רשומת NLI המדויקת ואת פרטי הייחוס של המיקום עצמו. | מועמד; דורש שליפה מדויקת ואימות |

### דפי ראיות שנבדקו
- שמות כ׳:א׳, גרסת MAM: https://www.sefaria.org/Exodus.20.1?lang=bi&vhe=hebrew%7CMiqra_according_to_the_Masorah&with=About
- פרטי גרסת MAM ורישיון CC-BY-SA ב-Sefaria: https://www.sefaria.org/Exodus.13.18?lang=he&vhe=hebrew%7CMiqra_according_to_the_Masorah&with=About
- מסמך Sefaria למבנה גרסאות ורישוי: https://developers.sefaria.org/reference/tutorial-dvar-torah-outliner
- בבא מציעא כ״ז ע״א: https://www.sefaria.org/Bava_Metzia.27a.1?lang=bi&vhe=hebrew%7CWikisource_Talmud_Bavli&with=About
- ירושלמי מועד קטן א׳:ז׳:ג׳: https://www.sefaria.org/Jerusalem_Talmud_Moed_Katan.1.7.3?lang=bi&with=About
- גרסאות ירושלמי מועד קטן ב-Sefaria: https://www.sefaria.org/Jerusalem_Talmud_Moed_Katan?tab=versions
- הנחיות Sefaria: לכל גרסת טקסט רישיון משלה; היעדר רישיון מסומן אינו אימות זכויות: https://help.sefaria.org/hc/en-us/articles/18490043237148-How-to-Find-and-Understand-Licensing-or-Copyright-Information

## בדיקת חפיפה ראשונית
שלושת מראי המקום המוצעים אינם מופיעים בקובצי `initial_test_sources.jsonl` או `expanded_test_sources.jsonl`, ולא נמצאו ברשומות המוכרות של ההערכה מ-23 בדצמבר. זו בדיקה ראשונית בלבד. לפני הכנסתם ל-holdout חובה להריץ בדיקת חפיפה מלאה מול כל מאגרי הבדיקות, הדוחות, זוגות ההשוואה, טקסטי המקור שכבר שימשו ומזהי SHA-256. אין לפתוח מפתח תשובות או תוכן holdout סודי במהלך הבדיקה.

## מה לא בוצע
- לא נשלף טקסט מלא של אף אחד משלושת המקורות לתוך המאגר.
- לא חושב SHA-256 חדש ולא נוצרו רשומות מקור חדשות.
- לא נוצרו בקשות אישור, הרשאות שליפה, הרשאות הערכה עיוורת או הרשאות אימון.
- לא נוצרו זוגות baseline/memory, לא בוצע inference ולא נוצרה חבילת Blind.
- לא שונו הרשאות 17 המקורות הקיימים, קובצי המקור או משקולות המודל.

## הצעד הבא המותר
נדרשת הסכמה נפרדת, מוגבלת לשלושת המיקומים בטבלה, לשליפת הטקסט המדויק והמטא-נתונים לצורך בדיקת מראה מקום, מהדורה, SHA-256, התאמת נוסח, רישיון וייחוס בלבד (`source_metadata_and_exact_text_verification_only`). הסכמה זו לא תאפשר שימוש בהערכה עיוורת; לאחר אימות מוצלח תוגש בקשה נפרדת להרשאת `private_blind_evaluation_only` לכל מקור. יצירת מועמדי מודל/זוגות baseline-memory תדרוש אישור נפרד נוסף.

## שערים קבועים
```
active_blind_evaluation_permissions = 17
new_candidate_source_permissions   = 0
blind_holdout_created              = false
blind_packet_created               = false
blind_quality_gate_passed          = false
model_inference_for_new_candidates = false
training_authorized_sources        = 0
gpu_training_ready                 = false
training_started                   = false
model_weights_changed              = false
```


## עדכון לאחר אישור שליפה ואימות מדויק — 29 בדצמבר 2026

המשתמש אישר במפורש שליפה חד-פעמית של שלושת המועמדים לצורך אימות נוסח, מהדורה, SHA-256, רישיון וייחוס בלבד (source_metadata_and_exact_text_verification_only). השליפה הושלמה מקובצי הייצוא של Sefaria, דרך מאגר Sefaria/database_export ב-Hugging Face, בגרסה נעולה:
bcae86630cee5a81feb9126d7e60142468188465.

### תוצאות אימות

| מזהה מועמד | מראה מקום | מיקום במבנה הייצוא | מהדורה / מקור / רישיון | גודל קובץ | Git blob OID | SHA-256 של הקטע המנורמל |
|---|---|---|---|---:|---|---|
| CAND-EXODUS-20-1 | שמות כ׳:א׳ | text[19][0] | MAM; מקור וייחוס: Wikisource; CC-BY-SA | 328,496 bytes | bef62f44b39a6668605a8f58d92439ac4487f5a8 | f22d04e1662fff71db660d028eb7121ffb234be980da2403009edb7fc3982ae5 |
| CAND-BM-27A-1 | בבא מציעא כ״ז ע״א, קטע 1 | text[52][0] | Wikisource Talmud Bavli; מקור: he.wikisource.org; CC-BY-SA | 821,095 bytes | ee2c197abc0eb0168c20e0b8b07d59db354d3baa | 86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766 |
| CAND-YER-MK-1-7-3 | ירושלמי מועד קטן א׳:ז׳:ג׳ | text[0][6][2] | Guggenheimer, Berlin, De Gruyter 1999–2015; מקור וייחוס: NLI, רשומה NNL_ALEPH001901012; CC-BY | 202,754 bytes | ab3270a47525daa00fdbf269c8c8746c81f07a75 | 3b3d03160305edc73f469d104ed6c7ca239ba9442cb8246e18312e762a75937a |

קובצי המקור המדויקים:
- [MAM — Exodus JSON](https://huggingface.co/Sefaria/database_export/blob/bcae86630cee5a81feb9126d7e60142468188465/json/Tanakh/Torah/Exodus/Hebrew/Miqra%20according%20to%20the%20Masorah.json)
- [Wikisource Talmud Bavli — Bava Metzia JSON](https://huggingface.co/Sefaria/database_export/blob/bcae86630cee5a81feb9126d7e60142468188465/json/Talmud/Bavli/Seder%20Nezikin/Bava%20Metzia/Hebrew/Wikisource%20Talmud%20Bavli.json)
- [Guggenheimer — Jerusalem Talmud Moed Katan JSON](https://huggingface.co/Sefaria/database_export/blob/bcae86630cee5a81feb9126d7e60142468188465/json/Talmud/Yerushalmi/Seder%20Moed/Jerusalem%20Talmud%20Moed%20Katan/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json)

### הטקסטים שנשלפו

**שמות כ׳:א׳ — MAM**

    וַיְדַבֵּ֣ר אֱלֹהִ֔ים אֵ֛ת כׇּל־הַדְּבָרִ֥ים הָאֵ֖לֶּה לֵאמֹֽר׃

**בבא מציעא כ״ז ע״א — Wikisource Talmud Bavli, קטע 1**

    בלוקח מן התגר אבל בלוקח מבעל הבית חייב להחזיר וכן תני תנא קמיה דרב נחמן ל"ש אלא בלוקח מן התגר אבל בלוקח מבעל הבית חייב להחזיר

**ירושלמי מועד קטן א׳:ז׳:ג׳ — Guggenheimer**

    רִבִּי אִילָא רִבִּי לָֽעְזָר בְּשֵׁם רִבִּי חֲנִינָה. עַל שֵׁם שֶׂאֵין מְעָֽרְבִין שִׂמְחָה בְשִׂמְחָה. רִבִּי לָא שָׁמַע לָהּ מִן הָדָא כִּ֣י ׀ חֲנוּכַּת הַמִּזְבֵּ֗חַ עָשׂוּ֙ שִׁבְעַ֣ת יָמִ֔ים וְהֶחָ֖ג שִׁבְעַ֥ת יָמִֽים׃ רִבִּי יַעֲקֹב בַּר אָחָא שָׁמַע לָהּ מִן הָדָא מַלֵּ֖א שְׁבוּעַ זֹ֑את. רִבִּי אַבָּהוּ בְשֵׁם רִבִּי לָֽעְזָר. מִפְּנֵי הַטּוֹרַח. תַּנֵּי אֲבָל מִתְכַּוֵּין הוּא וְנוֹשֵׂא מֵעֶרֶב הָרֶגֶל. לֵית הָדָא פְלִיגָא עַל רִבִּי לָֽעְזָר. לֵית הָדָא פְלִיגָא עַל רִבִּי יוֹחָנָן. וַאֲפִילוּ עַל רִבִּי חֲנִינָה לֵית הִיא פְלִיגָא. אָמַר רִבִּי בָּא. עֲלַת כַּלְּתָא נַפְקַת טִרְחוּתָא.

### שיטת חישוב ואימות

- כל שלושת הקבצים נקראו במלואם מהגרסה הנעולה שצוינה לעיל; המטא-נתונים versionTitle, versionSource ו-license נקראו מתוך קובצי הייצוא עצמם.
- SHA-256 חושב על הטקסט של הקטע בלבד, אחרי פענוח ישויות HTML, הסרת תגיות עיצוב/תצוגה בלבד, נרמול Unicode NFC ואיחוד רווחים. לא בוצע נרמול שמסיר ניקוד או טעמים.
- בשמות כ׳:א׳ הוסר גם סימון פרשה תצוגתי <span class="mam-spi-samekh">{ס}</span> וריפוד &nbsp; שמופיעים אחרי סוף הפסוק; הם אינם חלק מנוסח הפסוק.
- נבדקה תקינות שיטת הנרמול מול רשומת MAM קיימת בפרויקט — בראשית א׳:א׳: החישוב החוזר הפיק את אותו SHA-256 שכבר שמור ברשומה הקיימת (8e5dd6eab35248f889d880d2996f69f6253c016a9e76c394670abe438ec974de).
- דפי Sefaria למיקומים המדויקים מאשרים את מראה המקום ואת גרסת המקור/רישיון: [בבא מציעא כ״ז ע״א:א׳](https://www.sefaria.org/Bava_Metzia.27a.1?lang=bi&vhe=hebrew%7CWikisource_Talmud_Bavli&with=About), [ירושלמי מועד קטן א׳:ז׳:ג׳](https://www.sefaria.org/Jerusalem_Talmud_Moed_Katan.1.7.3?lang=bi&with=About), [שמות כ׳:א׳ בגרסת MAM](https://www.sefaria.org/Exodus.20.1?lang=bi&vhe=hebrew%7CMiqra_according_to_the_Masorah&with=About). נתוני הרישיון והייחוס אומתו בנוסף מתוך שדות הגרסה בקובצי הייצוא.

### החלטת סטטוס והגבלות

- אימות הנוסח, המהדורה, הייחוס והרישיון הושלם לשלושת המועמדים בהיקף של שליפת מטא-נתונים וטקסט מדויק בלבד.
- שלושת המועמדים אינם מקורות מאושרים ל-Blind או לאימון. נדרשת הרשאת private_blind_evaluation_only נפרדת לכל מקור, לאחר בדיקת חפיפה מלאה.
- הושלמה בדיקת חפיפה ממוקדת read-only מול: initial_test_sources.jsonl, expanded_test_sources.jsonl, human_source_review_decisions.jsonl (22 רשומות), runtime_memory_permissions.jsonl (19), blind_evaluation_source_permissions.json (17), blind_evaluation_source_permission_requests.jsonl, pending_source_approval_queue.jsonl (20), additional_pending_source_candidates.jsonl, validated_pending_source_approval_queue.jsonl, approved_runtime_source_memory_data.js, approved_pd_source_memory_data.js, approved_source_retrieval.js, human_approvals.jsonl, single_source_experiment_target.json, וכן דוחות הניסוי והביקורות מ-23–24 בדצמבר.
- הושוו הטקסטים המנורמלים של שלושת המועמדים מול טקסטי 22 החלטות שימור המקור ומול 19 הרשאות השליפה, 17 הרשאות ה-Blind, 3 המקורות בקובץ initial, 5 בקובץ expanded ו-20 רשומות תור המקור: לא נמצאה התאמה מלאה או הכלה טקסטואלית.
- נסרקו גם 8 מאגרי/רשומות מקורות אימון ומועמדי PD: SOURCE_RESOLUTION_REGISTER, public_domain_text_candidates (44 רשומות), public_domain_source_evidence (59), public_domain_exact_source_audit (3), nli_public_domain_candidates (22), sefaria_public_domain_seed_candidates (67), open_license_text_alternatives (2), external_public_domain_scan_sources (7). לא נמצאה התאמה טקסטואלית מלאה לקטעי המועמדים.
- **שמות כ׳:א׳ — לא כשיר כרגע ל-holdout נקי:** מראה המקום מופיע גם ברשומת מועמד אחרת בתור sefaria_public_domain_seed_candidates.jsonl תחת המהדורה Tanach with Text Only (status=pending_api_probe; training_authorized=false; dataset_imported=false). בנוסף, מאגר Tanach.us UXLC שהוכן כולל את פסוקי ספר שמות; לא נבדקה עדיין החלוקה המדויקת של פסוק זה ל-train/validation/test. אין לסווג את הפסוק כ-holdout נקי עד בדיקת split-level מול מאגר Tanach.us והכרעה על חפיפה לפי מראה מקום.
- **בבא מציעא כ״ז ע״א:א׳ — לא נמצאה חפיפה במאגרים שנסרקו:** לא נמצאו מראה המקום, מזהה המועמד או טקסט הקטע ברשומות המקור/הרשאה, בדוחות הניסוי, ברשימות הבדיקה או במאגרי מועמדי האימון שנבדקו. זהו מועמד ההרחבה היחיד שאין בו כרגע דגל חפיפה ידוע בבדיקה הממוקדת; עדיין נדרשת הרשאת Blind נפרדת ואין כאן אישור לשימוש.
- **ירושלמי מועד קטן א׳:ז׳:ג׳ — אין חפיפה שנמצאה, אך רישוי נשאר pending:** המטא-נתונים בייצוא Sefaria מציינים CC-BY ו-versionSource לרשומת NLI ‏NNL_ALEPH001901012. עם זאת, רשומת הקטלוג של NLI שאליה הכתובת מפנה מציגה תנאי שימוש "כפוף לזכויות יוצרים – אין רישיון שימוש" ומבהירה שהעתקה/פרסום/הנגשה/תרגום/עיבוד עשויים לחייב רישיון מבעל הזכויות. נדרשת הבהרת תחולת CC-BY על התמלול הדיגיטלי המדויק מבעל הזכויות/הספק לפני שימוש נוסף. אין לקדם אותו ל-Blind כרגע.
- בדיקת החפיפה היא ממוקדת מול הקבצים/הרשומות המפורטים לעיל; אין לטעון לסריקה מלאה של כל 127 קובצי התיעוד/מאגרי המחקר. מפתחות תשובות ותוכן holdout פרטי לא נפתחו.
- לא נוספו רשומות ל-blind_evaluation_source_permissions.json, ל-approved_runtime_source_memory_data.js או לכל קובץ הרשאות אחר. מספר הרשאות Blind פעילות נשאר 17; הרשאות חדשות למועמדים: 0.
- לא נוצר holdout או Blind packet, לא נוצרו זוגות baseline/memory, לא בוצע inference, לא נוצרו פלטי מודל, לא בוצע אימון, לא הופעל GPU ולא השתנו משקולות.
- הקוד והנתונים התפעוליים לא שונו; עודכן תיעוד המחקר בלבד. main/production לא שונו ולא בוצע merge.


## תיקון זיהוי snapshot והחלטת חפיפה — בדיקה חוזרת, 29 בדצמבר 2026

- זיהוי ה-revision תוקן לאחר בדיקת היסטוריית Hugging Face: מאגר המקור הוא `Sefaria/database_export` ב-namespace של model; ה-commit הנעול הנכון הוא `bcae86630cee5a81feb9126d7e60142468188465` (Update export #8, ‏17.1.2024). המזהה הקודם `956177e19a38350a6f1ae95b5d283b180d8b9147` אינו commit SHA של snapshot זה ולכן הוחלף.
- אומת שוב מול ה-tree ב-commit זה: MAM Exodus file ‏328,496 bytes, blob `bef62f44b39a6668605a8f58d92439ac4487f5a8`; Wikisource Bavli Bava Metzia file ‏821,095 bytes, blob `ee2c197abc0eb0168c20e0b8b07d59db354d3baa`; Guggenheimer Yerushalmi Moed Katan file ‏202,754 bytes, blob `ab3270a47525daa00fdbf269c8c8746c81f07a75`.
- קריאה מלאה של שלושת קובצי ה-JSON וחילוץ הנתיבים `text[19][0]`, `text[52][0]`, `text[0][6][2]` חזרו על אותם SHA-256 שמופיעים לעיל. בשמות הוסרו רק HTML/סימוני פרשה תצוגתיים וריפוד; בשני קטעי הגמרא הוחלו NFC ואיחוד רווחים בלבד. הניקוד והטעמים נשמרו.
- תוצאת השימוש: אין הרשאות Blind חדשות; 17 ההרשאות הקודמות נשארו ללא שינוי. שמות כ׳:א׳ נשאר pending לבדיקת split; בבא מציעא נשאר מועמד pending להרשאת Blind נפרדת; ירושלמי מועד קטן נשאר pending להבהרת זכויות. לא נוצרו packet/holdout או זוגות, לא בוצע inference/אימון ולא הופעל GPU או שינוי משקולות.
- מקורות NLI: [רשומת NLI שאליה מפנה versionSource](https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI) מפנה בפועל לרשומה הקטלוגית של ספרו של Guggenheimer, ושם מוצגת אזהרת זכויות יוצרים ללא רישיון שימוש; יש להתייחס לכך כחסם עד להבהרת תחולת רישיון Sefaria על הטקסט המדויק.

## השלמת בדיקת חפיפה מלאה מול הקורפוס והניסויים — 29 בדצמבר 2026

### מקורות הנתונים שנבדקו
- קובץ Train/Validation מה-artifact של run 52008908088, commit מקור e89ed83c75f5d23682b9a283e6e70e410837a14a:
  - artifact 17934748913, SHA-256: 3a8abe7131adf766678430579fc9cb2ad96094e08d4966ddcf1a61bea1dd4fa6.
  - 101,539 רשומות Train ו-12,480 רשומות Validation.
- שאלות Blind ציבוריות בלבד:
  - artifact 17935556904, SHA-256: 48a34c8e38d9e9291c764a91097725e389393b2841be2f75e4029520b43c4f05.
  - 24,652 רשומות שאלות: 12,326 מסוג reference_lookup_exact_excerpt ו-12,326 מסוג verbatim_retrieval_exact_reference.
  - נבדקו רק השאלות והקטעים הגלויים מסוג reference_lookup_exact_excerpt. קובץ answer-key לא הורד ולא נפתח.
- קובצי רישום וניסוי ב-stage-c שנבדקו לקריאה בלבד: initial_test_sources.jsonl, expanded_test_sources.jsonl, blind_evaluation_source_permissions.json, blind_evaluation_source_exclusions.json, blind_evaluation_source_permission_requests.jsonl, human_source_review_decisions.jsonl, source_reference_validation_report.json, ודוחות הניסוי/בדיקות ההשוואה המרכזיים מ-23–24 בדצמבר.
- ארטיפקט ההשוואה ההיסטורי run 51652592224, artifact 17796591186, SHA-256 ec280d8bef0c0454f7f8b105c2ce0d0e5fc9a9e4a4d8b3a4d1414d8abff211c7: נסרקו 57 קובצי JSON/LOG עבור מראי מקום ונוסחים של שלושת המועמדים. לא נמצאו התאמות. קובצי SQLite לא נפתחו; לא נמצא בארכיון שם קובץ שמכיל answer או key. התוצאה מוגבלת לארטיפקט ההיסטורי הזה ולמסמכים שצוינו, ואינה טענה לסריקה של כל מאגר או מערכת חיצונית.

### תוצאות מול Train/Validation

| מועמד | הופעה ב-Train | הופעה ב-Validation | מהדורת Train | התאמת תוכן |
|---|---:|---:|---|---|
| שמות כ׳:א׳ | 1 | 0 | Miqra according to the Masorah | התאמת טקסט מנורמל לאחר הסרת תגיות HTML ושמירת סימון הפרשה {ס} |
| בבא מציעא כ״ז ע״א:א׳ | 1 | 0 | Wikisource Talmud Bavli | התאמה מלאה של הטקסט המנורמל וגם source_text_sha256 זהה |
| ירושלמי מועד קטן א׳:ז׳:ג׳ | 1 | 0 | Guggenheimer 1999–2015 | התאמה מלאה של הטקסט המנורמל באותה מהדורה |

פרטי רשומות Train:
- שמות כ׳:א׳: record_id 5048fb238af85e124cb6dc76326f0e3f3048f25d8c941ec931904ec00cf40c85; source_text_sha256 2885a5c440ebb3e559aa9594d5c104b4533a8474d36d9da0aff025e4a683984d.
- בבא מציעא כ״ז ע״א:א׳: record_id df9f78bb20270d2afdb92457eca5f85ff596bdd077543a6b6af71a9733f264dc; source_text_sha256 86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766.
- ירושלמי מועד קטן א׳:ז׳:ג׳: record_id 2283dcd22ef4b823a5d4823a1c4eb7eda1f51d8720dfa2f8342306111677ff9e; source_text_sha256 6f4534eb73a7c0201239aa70fa57572207c4549e4a0f922d9730b35ab041fab7.

Hashes של הטקסט המנורמל לפי נרמול בדיקת ה-split:
- שמות כ׳:א׳, כולל סימון הפרשה {ס} כפי שהוא מופיע בקובץ המקור: ed099667a52239f7656e84fac3830e9b44d86d54effd34982d1cd12618733dd9. בקובץ Train מופיע אותו קטע עם סימון {ס}; הוסרו תגיות HTML ויישות &nbsp; לפני ההשוואה. SHA הישן f22d04e1662fff71db660d028eb7121ffb234be980da2403009edb7fc3982ae5 מתייחס לפסוק ללא סימון הפרשה ולכן אינו ה-SHA המתאים להשוואת גרסת הקורפוס.
- בבא מציעא כ״ז ע״א:א׳: aca0943460fb3b137fbbc1a9e99984431fa1785dc26e43c8f2c634b7983237ec; התאמה מנורמלת מלאה, ובנוסף SHA-256 המקור 86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766 זהה בין רשומת המקור ל-Train.
- ירושלמי מועד קטן א׳:ז׳:ג׳: 7817243cee392eedc79a93beb0708f152a94fb261701ef81b041552715b72683; התאמה מנורמלת מלאה. ה-SHA של רשומת Train שונה מה-SHA שנרשם בבדיקת המקור הקודמת משום ששכבות הניקוד/טעמים/עיצוב שונות; ההכרעה כאן מבוססת על השוואת הטקסט המנורמל ולא על טענה לזהות SHA גולמי.

### בדיקה מול שאלות Blind ציבוריות
- לא נמצאה שאלה ציבורית שמכילה את כל קטע בבא מציעא כ״ז ע״א:א׳, ולא נמצאה התאמת excerpt מלאה לשמות כ׳:א׳ או לירושלמי מועד קטן א׳:ז׳:ג׳.
- נמצאה התאמה חלקית בלבד למועמד בבא מציעא: שאלה 0e332a996f709be49c950d26, מסוג reference_lookup_exact_excerpt ובתחום Gemara, מכילה את הביטוי המדויק "לא שנו אלא בלוקח מן התגר" (24 תווים לאחר נרמול) בתוך קטע ארוך אחר. אין זו התאמה של כל הקטע, ואין להסיק ממנה שהשאלה כולה היא אותו מראה מקום.
- תיקון ניסוח: אזכור קודם של "קטע בבא מציעא מופיע בשאלת Blind ציבורית" היה רחב מדי. הממצא המדויק הוא חפיפת ביטוי קצרה בלבד, ולא חפיפה מלאה של קטע המקור.

### היסטוריית ניסויים ומצב הרשאות
- בשלושת קובצי הבדיקות הראשוניים שנבדקו, במרשם 17 הרשאות Blind, בתור הבקשות/ההחרגות ובדוחות הניסוי/ההשוואה המרכזיים לא נמצאו מראי המקום או גיבובי המקור של שלושת המועמדים.
- גם בסריקת 57 קובצי JSON/LOG בארטיפקט ההיסטורי לא נמצאה התאמה למראי מקום או לטקסטים של שלושת המועמדים. לכן אין ראיה לשימוש קודם שלהם בזוגות baseline/memory ההיסטוריים שנבדקו.
- בדוח היסטוריית הזוגות הקיימים זוהו ארבעה זוגות רמב״ם בלבד שלא הציגו חפיפת Train/Validation; 13 מתוך 17 מקורות Blind הקיימים נמצאו חופפים ל-Train או Validation. שלושת המועמדים החדשים מוסיפים שלושה מקורות נוספים עם חפיפה. מתוך 20 המקורות שנבדקו יחד, 16 נמצאו חופפים ל-Train/Validation וארבעת מקטעי הרמב״ם הם היחידים שלא נמצאה עבורם חפיפה בקבצים שנבדקו.
- אין בכך ביטול הרשאות קיימות. המשמעות היא ש-16 המקורות אינם מתאימים לשמש holdout פרטי נקי מול הקורפוס הנוכחי.

### החלטת split-isolation
- כל שלושת המועמדים מסומנים כלא כשירים ל-private blind holdout מול גרסת Train/Validation שנבדקה. אין להגיש עבורם בקשת הרשאת Blind לצורך אותה חלוקת נתונים, ואין להכניסם ל-holdout.
- 17 הרשאות Blind הקיימות לא שונו; לא נוצרו הרשאות חדשות. קובצי ההרשאות והמרשם הפעיל לא שונו.
- נדרשת בחירה של מקורות אחרים שאינם חופפים ל-Train/Validation או לשאלות Blind ציבוריות, ולאחר מכן שליפה ואימות מלאים והרשאת Blind נפרדת. ארבעת מקטעי הרמב״ם שנותרו ללא חפיפה הם מועמדים קיימים בלבד; הם אינם מספיקים לבדם לרף של 20 זוגות.
- לא נוצרו זוגות, packet או holdout; לא בוצע inference חדש, GPU, אימון או שינוי משקולות. לא שונו workflows, main או production.


### שימור מקור מדויק אושר — בבא מציעא כ״ז ע״א:א׳ — 29 בדצמבר 2026

- התקבל מהמשתמש אישור מפורש לשימור העתק מדויק בלבד, ונרשמה רשומת אישור ב-`human_approvals.jsonl`: `human-source-preservation-source-preservation-gemara_bavli-86c745d083600e77`.
- מקור: `Wikisource Talmud Bavli`, קובץ Bava Metzia במהדורת Sefaria export הנעולה ב-revision `bcae86630cee5a81feb9126d7e60142468188465`; file OID `ee2c197abc0eb0168c20e0b8b07d59db354d3baa`; קטע `text[52][0]`; רישיון המוצהר בקובץ: `CC-BY-SA`; ייחוס: Wikisource Talmud Bavli.
- SHA-256 של הטקסט המדויק: `86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766`. השדות `source_text` ו-`approved_text` ברשומת האישור זהים בדיוק למקטע המקור.
- **הגבלת שימוש:** המקור נמצא פעם אחת ב-Train של run `52008908088` (record_id `df9f78bb20270d2afdb92457eca5f85ff596bdd077543a6b6af71a9733f264dc`) ובנוסף נמצאה חפיפה חלקית לביטוי קצר בשאלת Blind ציבורית `0e332a996f709be49c950d26`. הוא אינו holdout נקי לחלוקה הנוכחית. לא נוצרה עבורו בקשת Blind.
- אישור זה הוא `exact_source_preservation_only`. לא ניתנה הרשאת שליפה בזמן ריצה; לכן לא נוספה רשומה ל-`approved_runtime_source_memory_data.js` או ל-`runtime_memory_permissions.jsonl`. מאגר 19 הרשאות השליפה ו-17 הרשאות Blind הפעילות נשארו ללא שינוי.
- לא הופקו זוגות או פלטי מודל, לא בוצע inference, אימון SFT/LoRA, הפעלת GPU או שינוי משקולות. לא שונו main/production ולא בוצע merge.


### גבול נוסף — בקשת שליפה ממתינה בלבד, ללא הפעלה — 29 בדצמבר 2026

- בעקבות רשומת השימור, בנה ה-CI חבילת בקשה נפרדת אחת עבור `read_only_exact_source_retrieval`, הקשורה לאותו source_id ולגיבוב המדויק של בבא מציעא כ״ז ע״א:א׳.
- סטטוס הבקשה: `pending_user_decision`; `permission_status=not_approved`; `runtime_retrieval_allowed=false`; `approval_required_from_user=true`; `private_blind_holdout_eligible=false`. זו חבילת בקשה בלבד, לא הרשאת שליפה פעילה, והיא אינה מתווספת לקובץ ההרשאות הקבוע.
- אין בכך שינוי בהיקף האישור הנוכחי: האישור היחיד שניתן הוא `exact_source_preservation_only`. לא התקבל אישור לשליפה בזמן ריצה או להערכה עיוורת.
- בדיקות CI:
  - Training-rights gate run `52614563785`: success. נמצאו 15 מקורות בתור בדיקת זכויות נפרדת; 15 התאמות מדויקות לקורפוס; 15 ממתינים לזכויות אימון; 0 דוגמאות זכאיות לאימון; לא הופעל אימון ולא השתנו משקולות.
  - הבקשה החדשה נשארת בקובץ ארטיפקט של CI בלבד. אין להעתיק אותה למאגר ההרשאות הפעילות או לראות בה הסכמה.


### אימות CI סופי לאחר עדכון המונים והגייטים — 29 בדצמבר 2026

- `Torah sentence learning lab validation`, run `52614755749`: **success**. עברו 301 בדיקות Python ו-95 בדיקות Node. בדיקת שרשרת הרשאות השליפה אישרה 19 הרשאות קיימות; בקשת השליפה החדשה היחידה נשארה pending בלבד, ללא הרשאה.
- `Torah training-rights gate validation`, run `52614563785`: **success**. 15 רשומות בתור בדיקת זכויות; 15 התאמות מדויקות לקורפוס; 15 ממתינות לזכויות אימון נפרדות; 0 דוגמאות זכאיות לאימון. לא הוכן dataset, לא התחיל אימון ולא השתנו משקולות.
- ספירות שאומתו מחדש אחרי העדכון: 22 רשומות שימור מקור; 19 הרשאות שליפה פעילות; 17 הרשאות Blind פעילות; 17 בקשות Blind קיימות. המקור החדש של בבא מציעא אינו מופיע בהרשאות הפעילות או במאגר Blind.
- ה-CI לא שינה את היקף ההרשאות: בקשת השליפה של בבא מציעא נשארת `pending_user_decision`; אין אישור runtime, אין אישור Blind ואין אישור אימון.


## אישור והפעלת שליפה מדויקת לקריאה בלבד — בבא מציעא כ״ז ע״א:א׳ — 29 בדצמבר 2026

- המשתמש הורה במפורש "תתעדכן ובצע" בתגובה לבקשת השליפה הממתינה. ההוראה נרשמה כהסכמה נפרדת להיקף `read_only_exact_source_retrieval` עבור המקור הזה בלבד.
- הופעלה רשומת הרשאה `runtime-retrieval-gemara-bavli-86c745d083600e77` ב-`runtime_memory_permissions.jsonl`; המרשם מכיל כעת **20** הרשאות פעילות.
- נוסף אותו מקור למרשם `approved_runtime_source_memory_data.js`, עם alias עברי למראה המקום:
  - מקור: Bava Metzia 27a:1 — Wikisource Talmud Bavli, CC-BY-SA.
  - source_id: `gemara_bavli-86c745d083600e77c26b`.
  - SHA-256: `86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766`.
  - Git blob של מרשם ה-JS: `d413e7ddacb3e4e8ae17d3cc0569ac12a8b1c7fc`; כל 20 הרשאות השליפה מקושרות לאותו blob.
- הרשאת השימוש מוגבלת לקריאה בלבד ולהצגת/העתקת הנוסח המאושר ללא שינוי. היא אינה כוללת Blind, holdout, inference או יצירת מועמדי מודל, פרפרזה, שכתוב, SFT, LoRA, אימון או שינוי משקולות.
- בשל חפיפה ל-Train וביטוי חופף קצר בשאלת Blind ציבורית, `public_test_overlap=true`; `private_blind_holdout_eligible=false` ו-`blind_evaluation_allowed=false`. אין להכניס מקור זה ל-holdout הנוכחי.
- מאגרי Blind לא השתנו: **17** הרשאות פעילות ו-17 בקשות; אין הרשאת Blind חדשה לבבא מציעא. אין הרשאת אימון חדשה.
- CI:
  - Torah sentence learning lab run `52617707352`: **success** — 301 בדיקות Python ו-95 בדיקות Node עברו; שרשרת ההרשאות אומתה, ותור בקשות שליפה חדשות נשאר ריק (20 מקורות כבר מורשים).
  - Approved source browser extension run `52617630087`: **success** — Chromium smoke test אישר `bavaMetziaReadOnlySourceWorks=true`, `blindAndTrainingRemainDisabled=true`, ומרשם של 20 מקורות.
  - שער זכויות האימון האחרון run `52614563785`: **success** — 15 מקורות ממתינים לאישור זכויות אימון נפרד, 0 דוגמאות זכאיות לאימון.
- ספירות מאומתות אחרי העדכון: 22 רשומות שימור מקור; 20 הרשאות שליפה; 17 הרשאות Blind; 17 בקשות Blind. אימון לא התחיל; GPU לא הופעל; משקולות לא השתנו.
- ציון הפרויקט נשאר **43%**; שער האיכות עדיין false. אין שינוי ב-main/production ואין merge.


## עדכון תיאום ושילוב ב-stage-c — 30 בדצמבר 2026

- PR #7 מוזג ל-`torah-lab-stage-c` ב-commit `98b904f403527e74001827ebc6b72b8f45e47e61`; `main` לא שונה.
- אימות לאחר המיזוג: private blind security run `52624541569` — success; ולידציית manifest/permissions עברה וכל 31 בדיקות היחידה עברו.
- ספירת האמת נותרה ללא שינוי: **17** הרשאות Blind קיימות; **3** מקורות split-clean ומורשים; **14** מקורות חסומים; **18** חלופות clean ברמת הפיצול בלבד, כולן ללא אימות טקסט עצמאי וללא הרשאת Blind נפרדת. נדרשים לפחות **17** מקורות מאומתים ומורשים נוספים כדי להגיע ל-20.
- `Bava Metzia 27a:1` נשאר מחוץ ל-holdout: הרשאתו היא `read_only_exact_source_retrieval` בלבד, ויש חפיפה ל-Train ולשאלה ציבורית. `Jerusalem Talmud Kiddushin Chapter 1 — Leiden Or. 4720` נשאר מחוץ ל-holdout בגלל 4 חפיפות לשאלות ציבוריות ותמלול שלא אומת.
- שלוש ריצות תיקון קודמות נכשלו מסיבות validation/test fixture; תוקנו. הריצה העדכנית `52624352639` על ענף העבודה עברה; ולאחר המיזוג run `52624541569` גם עבר.
- מעבר CI מאשר את תקינות מנגנון ההפרדה, אך **אינו מעביר את שער ההערכה העיוורת**: `evaluation_gate_passed=false`; לא נוצר packet, לא נוצרו זוגות חדשים ולא נפתח מפתח התשובות.
- אין inference, אימון, GPU, SFT/LoRA או שינוי משקולות. הרשאות ההערכה נשארות מופרדות משליפה ואימון.


## עדכון תיאום — אימות 18 מועמדי הרמב״ם וחפיפות בין חלוקות — 30 בדצמבר 2026

- בענף torah-blind-evaluation אומתה התאמת אורך וגיבוב SHA-256 של 18/18 המועמדים ל-Sefaria Export הנעול ב-revision bcae86630cee5a81feb9126d7e60142468188465.
- תיקון גיבוב אחד בוצע עבור משנה תורה, עבדים א׳:ו׳ (הגיבוב הנכון מתחיל b2054f29...); הטקסט לא שונה.
- כל 18 המועמדים משויכים לדפי Wikisource יציבים (oldid) ולשכבת דפוס, עם רישיון CC BY-SA 4.0 כפי שמוצג בדפים. ארבעת דפי המקור מסומנים unreviewed; לכן 18/18 הם exact digital export matches, אך 0/18 עברו ביקורת מקור עצמאית. כל 18 הבקשות נשארות pending; אין הרשאות Blind פעילות חדשות.
- נוספה ב-Stage בדיקת cross-split נפרדת: 18 זוגות חפיפה מנורמלת (10 Train/Validation; 7 Train/Blind; 1 Validation/Blind), ללא raw SHA collision. שמונה שאלות excerpt מסומנות ב-sidecar כ-pending_metric_exclusion_review.
- 17 ההרשאות הקיימות נשארות 3 clean/authorized ו-14 blocked. השער אינו עובר: 3/20 בלבד.
- אין להשתמש במועמדים או בשאלות המושפעות כראיות Blind עצמאיות עד ביקורת דפי המקור, הרשאות נפרדות, והכרעת metric exclusions.
