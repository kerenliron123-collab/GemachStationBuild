# רישום חפיפות טקסט מנורמל — 29.12.2026

## היקף ושיטה
הרישום נבנה ישירות משלושת Artifacts של ריצת הכנת הקורפוסים 52008908088 (26.12.2026), לאחר הורדה ואימות SHA-256 מול GitHub. ספירות המקור: train ‏101,539; validation ‏12,480; blind ‏12,326. לא שונו Artifacts או קבצים פעילים.

זיהוי המקור: source run 52008908088; builder commit e89ed83c75f5d23682b9a283e6e70e410837a14; source Artifact 17673027660, SHA-256 57921420f293958e75f067db32309a98a110836bf7a92b1839f07c89dbb00c3c. שלושת קובצי ההורדה שנבדקו:
- train/validation Artifact 17934748913 — SHA-256 3a8abe7131adf766678430579fc9cb2ad96094e08d4966ddcf1a61bea1dd4fa6.
- blind questions Artifact 17935556904 — SHA-256 48a34c8e38d9e9291c764a91097725e389393b2841be2f75e4029520b43c4f05.
- blind answer key Artifact 17935272475 — SHA-256 35c6a2edb88281fbb9b96b9e1a30c3b0bceaaf977c1d43374dd56c1ece080feb.

נרמול audit: Unicode NFKC, פענוח HTML entities, lowercase, הסרת Unicode Mark (כולל ניקוד וטעמים), המרת פיסוק/סמלים לרווח ואיחוד רווחים. זוהי בדיקת שקילות תוכן משלימה, לא טענה שזהו הנרמול של ה-builder.

המניפסט מגדיר יחידות פיצול של פרק בתנ״ך, דף בבבלי/ירושלמי וסימן בשולחן ערוך; הוא מתעד שמירה על ניקוד/טעמים והסרת כפילויות טקסט מדויקות בתוך הקטגוריה הראשית בלבד, תוך שמירת provenance חלופי. לכן ייתכנו חזרות טקסט לאחר נרמול בין יחידות מקור שונות.

## סיכום
| מעבר בין חלוקות | מספר זוגות |
|---|---:|
| train ↔ validation | 10 |
| train ↔ blind test | 7 |
| validation ↔ blind test | 1 |
| **סה״כ** | **18** |

חפיפת source_text_sha256 מדויקת בין החלוקות: 0 בכל שלושת המעברים. נמצאו 8 שאלות blind מסוג reference_lookup_exact_excerpt שהקטע המצוטט בהן חוזר בחלוקה אחרת. לכל רשומת מבחן יש גם שאלת reference-only, אך היא אינה מכילה את הקטע החוזר ולכן אינה נספרת כשאלת חפיפת טקסט. אלו חזרות תוכן בין מראי־מקומות שונים, לא הוכחה לאותו record או לזליגת מקור מדויקת. בתוך חלוקות: 35 מפתחות מנורמלים חוזרים ב־train, 0 ב־validation ו־0 ב־blind.

## רישום הזוגות
מזהי הרשומות מוצגים בקידומת 12 התווים הראשונים לצורך קריאות; מראי המקום ומזהי השאלות מדויקים.

| ID | חלוקות | מראה מקום א׳ | מראה מקום ב׳ | record_id א׳ (12) | record_id ב׳ (12) | normalized-key SHA-256 |
|---|---|---|---|---|---|---|
| TV-001 | train/validation | Arakhin 3b.9 | Menachot 43a.18 | 17148c704814 | e66597f44f71 | 0ed0789948f60cb8f976cba7e72fa984532d387347c42b8499bac4828c0273db |
| TV-002 | train/validation | Beitzah 24b.4 | Bava Kamma 94a.20 | c0d3c6a05665 | 74030d91fa1d | d0c7cfc7a2124b0de0a093e2d69e9dd54435e758bef635d2e915b264e4d04049 |
| TV-003 | train/validation | Chullin 122b.8 | Zevachim 27a.1 | 15196e0adf23 | d148334d253d | 25704527817bf3a7254a11cba21d6026a5dd24538550fad0a0aa4c10f8d449de |
| TV-004 | train/validation | Makkot 19b.2 | Zevachim 60b.12 | 03ffb8f22a0f | 0be452b98707 | 53c80a4ecd86fa9f3531dd42baf85c28c89bb26c000a435202bad619458b2ce1 |
| TV-005 | train/validation | Yevamot 61a.11 | Sanhedrin 19a.2 | a93e64482132 | 82298554150b | fb2d48080a7dc051660e6a70c83421b5c1ca57b1f1945988a99123e3a33a2890 |
| TV-006 | train/validation | II Samuel 22.10 | Psalms 18.10 | 3f45768c1e6f | 6f347e6d25e6 | c0ed8c7c4d0183a63566f3be83c2a40aec856fa290346e78a96db683dd0b1bfc |
| TV-007 | train/validation | II Samuel 22.17 | Psalms 18.17 | b505a6f5e195 | 70c772a48ff3 | 7069c1cd2d94fd5bc9919d090a88e67e76d051f2be4a6db70d3101db1df19e88 |
| TV-008 | train/validation | II Samuel 22.22 | Psalms 18.22 | cd740c3e3903 | 07498cd80f58 | e9acb0856d8560bdc049fa1c6b0be6899d52cb9f8adab9ed82621f44a6bfa042 |
| TV-009 | train/validation | II Samuel 22.31 | Psalms 18.31 | c29a7b7029e5 | e78c1fee85ba | 708ad2e94dd65fd4b37a8ee5fe12e9c3f4f62e1466f4fe2bcfa6e6f0c5c75bc4 |
| TV-010 | train/validation | II Samuel 22.9 | Psalms 18.9 | 3da5f6cf9c24 | 603eeba478ba | 8667092541457562050c065748194c26bf05a2af4a4d808b62bb18fe0f6b04de |
| TB-001 | train/blind | Bava Metzia 88a.2 | Gittin 81a.15 | 600abf45ef78 | 2c4c3c8a38e3 | 4b0e30ed072d827b2d24d607e02a9651b5637ed056f05c5d22e00ef26e42cc90 |
| TB-002 | train/blind | Chagigah 25a.11 | Gittin 71b.3 | a2f96b13cc59 | 02e8df564d72 | da369139c647918bd73f252eb327a3f84c0f7d3bb0f8b6e217beb301fb62c788 |
| TB-003 | train/blind | Kiddushin 69a.11 | Gittin 67b.8 | b78afbcf921a | 77e272d38490 | d78143a5961d6561e9d83ea1a4105680ed22631ff21eb18786afb0a29124a852 |
| TB-004 | train/blind | Menachot 16b.1 | Zevachim 42b.1 | 117af2a7cbbb | 068483e7952a | d6db0b40ac5b88af5cfd025b59125cd1052c40f623bc92b27edfe738886d19f8 |
| TB-005 | train/blind | Nazir 24a.5 | Meilah 11a.7 | 0cd13157b7a7 | e0ea0fd672c7 | 1c42bc93304c85b3df3be50a028809ceccf936b3266ad7a704143561f6a8bdff |
| TB-006 | train/blind | Yevamot 122b.11 | Berakhot 64a.13 | 7b3ff9eabdb8 | 49b15a596c89 | 1488ea07abe7a8c83dbf5869097a43f0332cd004965ad3a07c9cbf02c3d32090 |
| TB-007 | train/blind | Yevamot 39a.11 | Sanhedrin 62a.27 | d7479527b64a | 36829de510e0 | abbec9528816d29e0009a8e9e2c5f951b9ce3561786ebb40785dc3ecd2fc50b7 |
| VB-001 | validation/blind | Menachot 17a.17 | Zevachim 35a.12 | 8300cf505b06 | b708627750bc | bfb44cf6cbbed64b8927213635a82be6effd12e79223325a173574cefb31f17b |

## מזהי שאלות blind עם קטע excerpt חופף

הכלי החוזר משתמש בקובץ השאלות בלבד ומזהה את שאלות ה־excerpt החופפות. שמונת המזהים הבאים הם השאלות שבהן הקטע המנורמל מופיע בפועל; שאלות ה־reference-only הנלוות אינן נספרות כחפיפת טקסט.

| Collision | reference_lookup_exact_excerpt question_id |
|---|---|
| TB-001 | d6b67eae267871db58d690df |
| TB-002 | 22b8ea66286f069c9942b9cd |
| TB-003 | 835d732945683603e92fea0f |
| TB-004 | 696a771f81374c1a6be16577 |
| TB-005 | 6e99d33b04ed8b7635a9df39 |
| TB-006 | b01d753f5be4095dfb753c04 |
| TB-007 | 749aa444cebf6e548251fbd3 |
| VB-001 | 73528099b7cd04176dc50065 |

## המלצה למסלול האורכי
1. להשאיר את ה־Artifacts ההיסטוריים ללא שינוי.
2. לסמן את 8 שאלות ה־excerpt החופפות ב־blind כ־pending או להוציאן ממדד איתור מראי־המקום, עד ליצירת מבחן חדש ונקי מחזרות מנורמלות.
3. לדווח בנפרד על 10 חזרות train-validation כגורם אפשרי להערכת validation אופטימית.
4. ב־build חדש, להוסיף grouping גלובלי לפי מפתח טקסט מנורמל מעבר ליחידות המקור או collision gate שחוסם/מבודד חזרות לפני הרכבת blind test.
5. אין להשתמש בדוח זה כהוכחת זכויות או אישור אימון. training_started=false; הרשאות אימון נפרדות מאיכות החלוקה.

## גבולות זכויות וביצוע
Shulchan Arukh, Choshen Mishpat 388:3 מ־Wikisource, רישיון CC BY-SA 4.0, מסומן unchecked, ונמצא ב־blind בלבד. הוא נשאר pending לשימוש הערכה ואינו מאושר לאימון. יש לשמר provenance נפרד.

לא שונו datasets, prompts, answer keys, workflows, secrets, checkpoints, משקולות או branch פעיל כלשהו. זהו audit בענף torah-lab-repo-optimization בלבד.

## כלי audit חוזר

נוסף כלי Python לקריאה בלבד: `audit_split_content_collisions.py`, עם שמונה בדיקות יחידה. הוא מקבל train/validation JSONL או ZIP, ו־blind questions ZIP או JSONL. הוא קורא רק `questions.jsonl` ומנתח רק את שאלות מסוג reference_lookup_exact_excerpt בלבד; שאלות reference-only מנותבות החוצה. הכלי אינו קורא מפתח תשובות, אינו משנה Artifacts ואינו מחובר ל־workflow פעיל.

הכלי שוחזר מול Artifacts מ־26.12.2026: 10 train-validation, 7 train-blind, 1 validation-blind; אפס התאמות SHA של טקסט גולמי. הוא מאשר 8 שאלות excerpt blind מושפעות, ולא 16. פרטי הפעלה ומגבלות בקובץ `SPLIT_COLLISION_AUDIT_TOOL_2026-12-29.md`; פלט השחזור ב־`SPLIT_COLLISION_AUDIT_REPRODUCTION_2026-12-29.md`.

