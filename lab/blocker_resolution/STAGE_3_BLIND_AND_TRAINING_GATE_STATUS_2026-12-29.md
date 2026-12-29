# שלב 3 — מצב הערכה עיוורת ושער אימון מבוקר
תאריך עדכון: 29 בדצמבר 2026  
ענף מחקר: `torah-lab-blocker-resolution`  
אין שינוי ב-`main`, בסביבת הייצור, במאגר האימון או במשקולות.

## החלטה תמציתית

**שער ההערכה העיוורת עדיין סגור; שער האימון המבוקר עדיין סגור.**  
הושלמו בדיקות הרשאות, פרטיות ומבנה. לא נוצרו זוגות חדשים, לא נוצר holdout, לא נאספו דירוגים אנושיים ולא בוצע inference בהרצה החדשה.

## מה עבר

- מרשם ההרשאות כולל 20 רשומות שאושרו להערכה עיוורת פרטית בלבד.
- צומת ההרשאות ליצירת זוגות מאומת: 17 מקורות עם הרשאת שליפה מדויקת לקריאה בלבד ועוד 3 מקורות רמב"ם עם הרשאה צרה למאגר ניסוי מבודד בלבד.
- אין הרחבה של הרשאות העורך או של הרשאות SFT/LoRA עקב ההרשאות האלה.
- CI להרשאות ולפרטיות עבר: [run #52613935517](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52613935517). הבדיקות כללו אימות צומת 20 המקורות, בדיקות מריץ הזוגות, הפרדת מפתח המיפוי והצפנת דף המעריך; 31 בדיקות יחידה/אבטחה עברו בלוג הריצה.
- תכנון ההרצה קובע ששתי הזרועות יהיו זהות בכל פרמטר מלבד הזיכרון, לרבות `strict_source_fidelity`; אין לשנות זאת.

## מה לא הושלם — הערכה עיוורת

### ניסיון יצירת הזוגות

ה-workflow [run #52614026692](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52614026692), ניסיון 2, נעצר בשלב preflight לפני הורדת המודל ולפני inference. שני GitHub Repository Secrets הנדרשים היו ריקים/חסרים:

- `TORAH_BLIND_REVIEWER_PASSPHRASE`
- `TORAH_BLIND_MAPPING_PASSPHRASE`

לכל אחד נדרשים לפחות 20 תווים, והערכים חייבים להיות שונים. אין להדביק אותם בצ'אט או לשמור אותם בקובץ במאגר. משום שהבדיקה נעצרה לפני inference, לא נוצרו זוגות, packet, מיפוי פרטי או artifacts — מוצפנים או גלויים.

### הפרדת holdout מנתוני אימון

ביקורת split [BLIND_PAIR_COMPLETENESS_TRAIN_SPLIT_AUDIT_2026-12-29.md](./BLIND_PAIR_COMPLETENESS_TRAIN_SPLIT_AUDIT_2026-12-29.md) מצאה חפיפה מוכחת של ארבעה מקורות תנ"ך ל-train/validation של מאגר Tanach.us:

- בראשית א׳:א׳
- יחזקאל כ״ז:י״א
- ירמיהו ל״ח:י׳
- ישעיהו י״א:י״ד

בארטיפקט train+validation נמצאו 8 דוגמאות בשני ניסוחי prompt לכל אחד מארבעת המקורות. נמצאה גם אי-התאמה: בראשית א׳:א׳ מופיע בפועל ב-train למרות שקיימת החרגת SFT מפורשת. אין להכניס את ארבעת המקורות האלה ל-holdout עיוור חדש כל עוד הם נמצאים במחיצות האימון/validation; יש לתקן את בונה המאגר או לבחור מקורות holdout חלופיים ולוודא את ההפרדה.

הביקורת המפורטת מתעדת גם 13 מקורות נוספים שלא הוכח לגביהם שאין חפיפה בכל מאגרי האימון. בדיקת ה-preflight הנפרדת של SFT ב-run [#52614563785](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52614563785) דיווחה `corpus_exact_matches=15` ו-`matched_but_pending_training_rights=15`; יש להשלים הצלבת source-level מול קבוצת ה-holdout לפני שמצהירים על הפרדה מלאה. לכן 20 הרשאות אינן 20 מקורות holdout נקיים, ו-20 הרשאות אינן 20 זוגות.

### סיכום ההערכה

- זוגות מקור חדשים ומאומתים: **0**.
- holdout פרטי חדש: **לא נוצר**.
- דירוגים אנושיים חדשים: **0**.
- שער איכות עיוור: **לא עבר**.

נדרשים לפחות 20 מקורות ייחודיים עם זוג baseline/memory מלא לכל מקור, דירוג אנושי עיוור, הפרש ממוצע חיובי ב-`quality_score`, וגבול תחתון חיובי של רווח סמך bootstrap 95%. תוצאות קודמות משני מקורות בלבד היו שליליות במדד המשולב ואינן יכולות להחליף את ההערכה החדשה.

## מצב שער האימון

### זכויות אימון לפי מקור

בדיקת שער הזכויות האחרונה הצליחה טכנית ב-[run #52614563785](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52614563785), אך תוצאתה הייתה:

- מצב: `blocked_no_training_authorizations`.
- רשומות פעילות בתור הזכויות: 15.
- התאמות למאגר train/validation: 15.
- מקורות שעדיין ממתינים לזכויות אימון: 15.
- דוגמאות כשירות לאימון: 0.
- יצירת dataset: לא בוצעה.
- אימון ושינוי משקולות: לא בוצעו.

אישור לשימור העתק מדויק ואישור להערכה עיוורת אינם הרשאת SFT/LoRA. כל אחד מ-15 המקורות חייב החלטת זכויות נפרדת המתייחסת למקור, למהדורה, ל-SHA-256, לרישיון ולייחוס.

### חריגת מקור עם הרשאת מפרסם

קיימת הרשאת מפרסם כתובה ל-Tanach.us עבור snapshot מדויק בלבד: UXLC 2.6 build 27.7, ל-39 קובצי ספרים לא מסומנים. ההרשאה כוללת SFT, LoRA ועדכון משקולות, שימוש מסחרי והפצת מודל, בכפוף לייחוס המקור. היא אינה חלה על גרסאות Sefaria היסטוריות שלא הותאמו לאותו snapshot. גם במסמך זה שער הפרויקט נשאר סגור: לא נוצר dataset, לא התקבל שער איכות עיוור, ו-`project_training_run_authorized=false`.

הסכמה כללית של המשתמש לאימון משקולות בסביבת המחקר כבר ניתנה בנפרד; היא אינה מחליפה אישורי זכויות פרטניים או את שער האיכות העיוור.

### GPU

בדיקת Kaggle GPU [run #52472679645](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52472679645) הצליחה באימות החשבון, במכסת GPU ובשליחת ה-kernel, אך ה-kernel עצמו נכשל: `nvidia_smi_output=FileNotFoundError`, `cuda_available=false`, `gpu_device_count=0`. בדיקת מצב קריאה בלבד [run #52472866255](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52472866255) הסתיימה בהצלחה ולא מצאה kernel פעיל. לכן אין הוכחה שה-GPU עובד בפועל, ו-`gpu_training_ready=false`.

## שערים לפני אימון מבוקר

1. להשלים ביקורת חפיפה מלאה ולבחור 20 מקורות holdout נקיים, או לבנות מחדש train/validation ללא מקורות ה-holdout; לתקן את אי-ההתאמה של בראשית א׳:א׳.
2. להגדיר ב-GitHub Settings → Secrets and variables → Actions את שני סודות ההצפנה הנפרדים לעיל. רק לאחר תיקון רשימת ה-holdout יש להפעיל את workflow הזוגות.
3. להפיק 20 זוגות מלאים, לאמת שלמות, ליצור packet ומיפוי מוצפנים בנפרד, ולאסוף דירוגים אנושיים עיוורים.
4. לחשב scorecard ולפתוח את שער האיכות רק אם כל התנאים שנקבעו מראש עברו.
5. לקבל החלטות זכויות אימון נפרדות למקורות שייכנסו בפועל ל-dataset; להשתמש רק במקורות שהרישיון/האישור המדויק שלהם מאפשר אימון.
6. להשלים בדיקת GPU שמוכיחה נוכחות CUDA והפעלת חישוב קצרה בפועל. רק אחר כך ניתן להפעיל אימון מבוקר בענף המחקר.

## מצב מכונה

```
blind_permission_records                  = 20
pair_generation_permission_ready_sources = 20
complete_new_pair_sources                 = 0
private_blind_holdout_created             = false
new_human_blind_ratings                   = 0
blind_quality_gate_passed                 = false
training_rights_queue_records             = 15
training_authorized_sources               = 0
eligible_training_examples                = 0
project_training_run_authorized            = false
gpu_training_ready                         = false
training_started                           = false
model_weights_changed                      = false
production_or_main_changed                 = false
```

## הצעד הבא הממוקד

לא לבצע retry להרצת הזוגות עם רשימת המקורות הנוכחית. תחילה להשלים split-isolation ולבחור 20 מקורות holdout נקיים; במקביל יש להגדיר את שני סודות ההצפנה ב-GitHub בלי לחשוף אותם בצ'אט. לאחר מכן ניתן להריץ את ה-workflow המוצפן, לאסוף דירוגים ולחשב את שער האיכות.
