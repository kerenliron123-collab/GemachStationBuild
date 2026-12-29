> **הערת עדכון — 29 בדצמבר 2026:** מסמך זה הוא snapshot היסטורי של 14 הרשומות שהיה נכון לפני הוספת בבא מציעא כ״ז ע״א:א׳ לענף `torah-lab-stage-c`. המסמך המחייב והמעודכן הוא [TRAINING_RIGHTS_REVIEW_2026-12-29.md](TRAINING_RIGHTS_REVIEW_2026-12-29.md), הסוקר 15 מקורות פעילים, עם 0 הרשאות אימון ו-15 מקורות pending. אין להשתמש בספירת 14 שבגוף המסמך הישן כתמונת מצב עדכנית.

---

# רישום פרטני — הרשאות אימון לפי מקור
## 29 בדצמבר 2026 | ענף `torah-lab-stage-c`

## מטרת הרישום והגבול החשוב

המסמך מפריד בין שלושה דברים שאסור לאחד:
1. **אימות מקור ונוסח** — זיהוי מראה מקום, מהדורה, נוסח, רישיון וייחוס.
2. **אישור לשימור העתק מדויק** — אישור המשתמש לשמור את אותו נוסח, ללא שינוי.
3. **הרשאה לאימון SFT/LoRA ולעדכון משקולות** — החלטה נפרדת, הקשורה למקור, למהדורה, לגיבוב המדויק ולהיקף השימוש.

כל 14 הרשומות שלהלן עומדות בתנאי ההכללה הבסיסיים של תור בדיקת הזכויות, אך האישור הרשום לגביהן הוא **שימור נוסח מדויק בלבד**. אין באף אחת מהן כרגע החלטת אימון מאומתת. לכן `training_authorized=false` ו-`training_decision=pending` לכל הרשומות.

## תמונת מצב

| מדד | מצב |
|---|---:|
| רשומות אישור מקור שנבדקו | 21 |
| החרגות מפורשות של המשתמש ממחזור SFT | 2 |
| רשומות פעילות בתור הזכויות בארבעת התחומים | 14 |
| תנ״ך | 5 |
| בבלי | 4 |
| ירושלמי | 4 |
| שולחן ערוך | 1 |
| רשומות פעילות עם הרשאת אימון מאומתת | **0** |
| רשומות פעילות שממתינות להכרעת זכויות נפרדת | **14** |
| אימון שהתחיל / משקולות שהשתנו | **לא / לא** |

הספירה חושבה מול `human_approvals.jsonl`, קובץ ההחרגות `sft_source_exclusions.jsonl` ותנאי הסינון שב-`build_training_rights_review.py`. כל 14 הרשומות תואמות למאגר train/validation לפי דו״ח התאימות; אין בכך פתיחת הרשאת אימון.

## 14 הרשומות הפעילות — מקור, מהדורה וגיבוב

הערך בעמודת “הרשאה קיימת” מתייחס לרישום הסכמה לשימור הנוסח בלבד. הוא אינו מציין היתר לאימון.

| # | מזהה מקור | מראה מקום | מהדורה / גרסה | רישיון הרשום במקור | SHA-256 של הנוסח | מצב הרשאת אימון |
|---:|---|---|---|---|---|---|
| 1 | `tanakh-d898ea63697883bb01a8` | בראשית ל״א:ל״ט | Miqra according to the Masorah | CC-BY-SA | `158c63c167d742e8d63b2cc7b94439c8e9c3a49e3d83e8853d7cbbc5eba5ec13` | ממתין; שימור מדויק בלבד |
| 2 | `tanakh-75c8b23f534463c7b0c9` | יחזקאל כ״ז:י״א | Miqra according to the Masorah | CC-BY-SA | `f4aef05aa831b516e1a651b4b26d05e32fec9dd881435fd0545167ee456d3dc7` | ממתין; שימור מדויק בלבד |
| 3 | `tanakh-f0dc58c811cecc5be9c1` | ישעיהו י״א:י״ד | Miqra according to the Masorah | CC-BY-SA | `b45519fee705f43140925df329a145a33180332a8090991f124c8fb2c7d7ca5c` | ממתין; שימור מדויק בלבד |
| 4 | `tanakh-93f55d26fbecc1ba3654` | ירמיהו ל״ח:י׳ | Miqra according to the Masorah | CC-BY-SA | `0ed576fa8a922cf82f694dfe493862a5b020628a2b1cf1ac62523b3c4e114030` | ממתין; שימור מדויק בלבד |
| 5 | `tanakh-genesis-1-3-additional-20261224` | בראשית א׳:ג׳ | Miqra according to the Masorah | CC-BY-SA | `15da9f05ea03b1fbc8f4414eca91856d9951bd98efb5de14cc731fd2bab4a044` | ממתין; שימור מדויק בלבד |
| 6 | `gemara_bavli-867f1ff2dafcfcdc9b58` | יומא ל״ח ע״א:ו׳ | Wikisource Talmud Bavli | CC-BY-SA | `621118b6e7645447fd5288d86e276b45cad0dc4a99bb8bedd7909fc0622786f7` | ממתין; שימור מדויק בלבד |
| 7 | `gemara_bavli-8c6b91ce92d51402d086` | ברכות ל״ו ע״ב:י״ז | Wikisource Talmud Bavli | CC-BY-SA | `7adfb43ef9cc1ca63f4b9447643a1fc76b04c26c6ce8b3179400a653da9ab9ba` | ממתין; שימור מדויק בלבד |
| 8 | `gemara_bavli-65c3bb2dddb2b69356ff` | סנהדרין ז׳ ע״א:ח׳ | Wikisource Talmud Bavli | CC-BY-SA | `175fed8cf05b0e8488008f930fb4f23bf27afe42301d1ef4c830ba7633c52cab` | ממתין; שימור מדויק בלבד |
| 9 | `gemara_bavli-c9ed9b3aae6acfa0a814` | חולין צ״ד ע״א:ז׳ | Wikisource Talmud Bavli | CC-BY-SA | `0786b2ab8d808ab1a224a62f33921804d160a7814ab96aecc5d54d732353999f` | ממתין; שימור מדויק בלבד |
| 10 | `gemara_yerushalmi-2722de7dd33de4e4859a` | ירושלמי תרומות י״א:ד׳:ג׳ | Heinrich W. Guggenheimer, De Gruyter, Berlin, 1999–2015 | CC-BY | `98a9f5e65565272974af7c0e207229eb2d510550f96f5729df7816d9316b8dcc` | ממתין; שימור מדויק בלבד |
| 11 | `gemara_yerushalmi-6999f28370d328260dc0` | ירושלמי סוכה ב׳:ז׳:א׳ | Heinrich W. Guggenheimer, De Gruyter, Berlin, 1999–2015 | CC-BY | `2656a731302523c313a7c4c79f27fb990d10b6fd6f2c02954a0b85d3a23e0cb7` | ממתין; שימור מדויק בלבד |
| 12 | `gemara_yerushalmi-96b8fa495c67294126ae` | ירושלמי פסחים ו׳:א׳:ט״ז | Heinrich W. Guggenheimer, De Gruyter, Berlin, 1999–2015 | CC-BY | `220c1000e64eb8642365cd07cd3fc60d4b473a5c6f0a60f8ff2297130a90413f` | ממתין; שימור מדויק בלבד |
| 13 | `gemara_yerushalmi-0cea43ba30caedb73342` | ירושלמי בבא קמא ה׳:ב׳:ב׳ | Heinrich W. Guggenheimer, De Gruyter, Berlin, 1999–2015 | CC-BY | `990933a17740326f99c0681f022f70d12fa068da5264153a1577e25a0dbfd0ae` | ממתין; שימור מדויק בלבד |
| 14 | `shulchan_aruch-8b59fda9120fb9e9f49d` | שולחן ערוך, אורח חיים קי״ז:ד׳ | Maginei Eretz, Lemberg, 1893 | Public Domain לפי גרסת Sefaria המדויקת | `30cb1126119e55ace3d01988c91cff3efa55bfbef7e833c170273330639a2513` | ממתין; שימור מדויק בלבד |

### דרישות פתוחות לפי משפחת רישיון

- **9 רשומות CC-BY-SA** — נדרשת בדיקה ורישום של גרסת הרישיון המדויקת, תנאי הייחוס ותוכנית ShareAlike ביחס לאופן ההפצה המתוכנן של המודל והמתאם. אין להניח שכל גרסת CC-BY-SA שקולה או שכל תוכנית הפצה עומדת בתנאים.
- **4 רשומות CC-BY** — נדרשת בדיקה של גרסת הרישיון המדויקת, שרשרת המקור, הייחוס ותיעוד היקף השימוש באימון ובעדכון משקולות.
- **רשומת Public Domain אחת** — נדרשת הוכחת בסיס נחלת הכלל בתחום השיפוט הרלוונטי, התאמה בין הרשומה המדויקת לסריקה, אימות המהדורה והפרדת גוף השולחן ערוך/הגהות הרמ״א משכבות המפרשים. תגית Public Domain בגרסת הטקסט אינה מחליפה את בדיקות המהדורה והשכבות.

המסמך הוא רישום מצב לפרויקט, לא קביעה משפטית ולא החלטת זכויות. רק החלטה נפרדת, מתועדת ומקושרת ל-`approval_id`, ל-`source_id`, ל-`source_text_sha256`, למהדורה ולרישיון המדויקים תוכל להתקדם לביקורת עצמאית. גם `ready_for_independent_rights_review` אינו `training_authorized`.

## רשומות שאינן חלק מ-14 הפעילות

### שתי החרגות לפי בקשת המשתמש
- שולחן ערוך חושן משפט 388:3 — הוחרג ממחזור SFT הנוכחי. בנוסף, מהדורת למברג 1898 נמצאת בסתירת זכויות בין סימון Public Domain ב-Sefaria לבין סימון copyright-restricted/no-use-license ברשומת NLI המדויקת; היא חסומה ואסור להחזירה לאימון על בסיס התגית בלבד.
- בראשית א׳:א׳ — הוחרג ממחזור SFT הנוכחי לפי בקשת המשתמש.

ההחרגות נשמרו ב-`sft_source_exclusions.jsonl` עם hash, היקף החרגה ומקור ההחלטה; הן אינן מוחקות את רשומות המקור או את היסטוריית הביקורת.

### רשומת ברכות ב׳ ע״א, משנה
רשומה `user-approval-berakhot-2a-preserve-source-2026-12-23` אינה נכנסת לתור 14 המקורות: חסרים לה scope מפורש, סימון מפורש שהרשאת שינוי נוסח אינה ניתנת, hash, consent scope/hash, בדיקות מקור מלאות, URL מקור וייחוס, מהדורה ורישיון. יש להשאיר אותה מחוץ למסלול עד השלמת פרטי המקור והחלטה נפרדת; אין להשלים פרטים בהשערה.

### ארבע רשומות רמב״ם
ארבע החלטות שימור נוסח של הרמב״ם קיימות בקובץ האישורים, אך רמב״ם אינו בתחום ארבעת התחומים של מחזור SFT הנוכחי (`tanakh`, `gemara_bavli`, `gemara_yerushalmi`, `shulchan_aruch`). הן לא נמחקו; הן מחוץ לתור הנוכחי.

## הפרדה ממסלול Tanach.us

ל-Tanach.us יש הרשאת מפרסם מפורשת ונפרדת עבור תמונת המקור המדויקת UXLC 2.6 build 27.7, וכן אישור המשתמש להכנת המאגר. ההרשאה הזאת חלה על היקף הספרים והקבצים שהוגדרו באישור Tanach.us בלבד; אין להחיל אותה על מקורות Miqra according to the Masorah, Wikisource Talmud או Guggenheimer הרשומים ב-14 השורות לעיל. גם במאגר Tanach.us הדגל הפרויקטלי להרצת אימון נשאר `false` עד אישור נפרד.

## הפרדה מתור Public Domain הרחב

קיים תור נפרד של 44 מועמדי Public Domain. הוא כולל בדיקת מקור/מהדורה/סריקה ואינו זהה לתור 14 הרשומות לעיל. בדוח שנבדק:
- 44 מועמדים ייחודיים לאחר הסרת כפילויות;
- מועמד אחד חסום עקב סתירת זכויות;
- שני מועמדי שולחן ערוך ממתינים לאימות מהדורה מדויקת ושכבות;
- 41 מועמדים טרם עברו ביקורת רשומת קטלוג מדויקת;
- 0 הרשאות אימון, 0 מאגר אימון חדש ו-0 שינויי משקולות.

אין לחבר אוטומטית בין הרשומות בתור ה-PD לבין אישורי השימור או 14 הרשומות הפעילות.

## שערים נוכחיים

```
source_preservation_approvals = 21
active_source_rights_candidates = 14
training_authorized_sources = 0
project_training_run_authorized = false
blind_quality_gate_passed = false
gpu_training_ready = false
training_started = false
model_weights_changed = false
```

השלב הבא הוא לאסוף/לאמת החלטת זכויות נפרדת לכל אחת מ-14 הרשומות, תוך שמירת ההפרדה בין רישיון המקור, בסיס הזכות, הייחוס, השימוש המסחרי והפצת המודל. לאחר מכן נדרשת ביקורת זכויות עצמאית. שום שלב במסמך זה אינו מעניק הרשאה או פותח את שער האימון.

## קובצי מקור לביקורת

- `lab/sentence_learning/human_approvals.jsonl`
- `lab/training_data/sft_source_exclusions.jsonl`
- `lab/training_data/build_training_rights_review.py`
- `lab/training_data/validate_training_rights_decisions.py`
- `lab/sentence_learning/SFT_ADAPTER_PREFLIGHT_2026-12-26.md`
- `lab/training_data/TRAINING_RIGHTS_GATE_2026-12-26.md`
- `lab/training_data/TANACH_US_UXLC_TRAINING_RIGHTS_REGISTER_2026-12-28.md`
- `lab/training_data/SHULCHAN_ARUCH_PD_EXACT_EDITION_AUDIT_2026-12-27.md`
