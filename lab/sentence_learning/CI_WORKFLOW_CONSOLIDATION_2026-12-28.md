# איחוד תהליכי GitHub Actions — 28 בדצמבר 2026

## היקף ושיטת העבודה
- ענף: torah-lab-stage-c.
- commit בסיס לפני האיחוד: 353ccc3cacc4e12d60a7cba67c41923ffdfaab19.
- בוצעה בדיקת קריאה של עשרת ה-workflows המקוריים, מנגנוני הבנייה, הבדיקות והתוצרים.
- שני סוגי המקורות נשארו במסלולים נפרדים: ביקורת מטא-נתונים של NLI וחקירת מהדורות/טקסט מול Sefaria.
- בוצעה בדיקת תחביר YAML מקומית לשני קובצי ה-workflow החדשים/המעודכנים. בדיקת Actions עצמה ממתינה להרצה האוטומטית לאחר commit.

## שינויים
### 1. חמש בדיקות Public Domain של NLI אוחדו למטריצה אחת
- הוחלפו חמשת הקבצים public-domain-{tanakh,bavli,yerushalmi,rambam,shulchan-aruch}.yml בקובץ public-domain-source-groups.yml.
- בדיקת היחידה המשותפת test_run_public_domain_group.py רצה פעם אחת בלבד.
- לאחריה חמשת התחומים רצים במטריצה מקבילה, עם fail-fast: false ו-max-parallel: 5.
- נשמרו שמות הארטיפקטים הקודמים לכל תחום: public-domain-<domain>-audit.
- נשמרו בדיקות החסימה: audit מטא-נתונים אינו מאשר אימון ואינו יוצר dataset.

### 2. חמש בדיקות Sefaria הנפרדות הוסרו ונשענים על מטריצת הבנייה הקיימת
- חמשת קובצי sefaria-pd-seed-*.yml הוסרו, משום שמטריצת build-public-domain-text-candidate-corpus.yml כבר הריצה את אותו סקריפט על אותם חמישה תחומים.
- בדיקת יחידת probe משותפת רצה פעם אחת במקום חמש.
- חמש בדיקות המקור נשארו עצמאיות ומקבילות; max-parallel: 5 ו-fail-fast: false.
- נוספו בדיקות מפורשות לתוצאה, לתחום, למספר הרשומות ולכך שכל רשומה נשארת ללא אישור אימון או ייבוא למאגר.
- נשמרו שמות הארטיפקטים של התהליכים הקודמים: sefaria-<domain>-candidate-probe. נשמר גם קובץ הקלט של כל תחום בשם נפרד כדי שלא תהיה דריסת קבצים בהורדה ממוזגת.
- נשמר שלב האיסוף המאוחד והארטיפקט הסופי public-domain-text-candidate-corpus. האיסוף עדיין מסנן טקסטים שאינם נחלת הכלל, מגבלות לא מסחריות, סתירות רישיון ותוצאות לא פתורות.

## תוצאה מבנית
- הוסרו 10 workflows כפולים, נוסף workflow מטריציוני אחד, ועודכן workflow מטריציוני קיים.
- אם נקודת הבסיס כוללת 70 workflows, המספר לאחר השינוי הוא 61.
- בדיקות המקור נשארו חמש לכל משפחה; מה שאוחד הוא מעטפת ההפעלה ובדיקות היחידה החוזרות, לא תחומי המקור ולא דוחות התחום.
- לא שונו נתוני המקור, החלטות זכויות, רישיונות, מאגר האימון, שערי האיכות או הרשאות אימון.

## ממצאי פורומים ותיעוד מקצועי
1. GitHub Docs — Matrix strategy and workflow syntax: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax — מטריצה היא דרך נתמכת להריץ וריאציות של אותו job; max-parallel מגביל את מספר העבודות המקבילות.
2. GitHub Docs — Concurrency: https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency — קבוצת concurrency משותפת יכולה לבטל הרצה פעילה או להחליף הרצה ממתינה; לכן השתמשנו בשם קבוצה ייחודי לכל pipeline.
3. GitHub Community — Job concurrency group ignored for build matrix, discussion #26774: https://github.com/orgs/community/discussions/26774 — הדיון מדגיש שהגבלת מספר חברי מטריצה נעשית באמצעות max-parallel, ולא באמצעות הנחה ש-concurrency של job יהפוך את המטריצה לסדרתית.
4. Stack Overflow — Is it possible to loop a GitHub Actions step?: https://stackoverflow.com/questions/75378392/is-it-possible-to-loop-a-github-actions-step — ההמלצה היא להשתמש ב-job matrix במקום לנסות ליצור לולאה על step, ולהשתמש ב-artifacts להעברת תוצרים בין jobs.
5. GitHub Community — Path filtering and merge_group, discussion #45899: https://github.com/orgs/community/discussions/45899 — אם יתווסף בעתיד merge queue, יש לבדוק בנפרד את התנהגות path filters מול merge_group ולא להסתמך על workflow מדולג כבדיקת חובה.

## גבולות ואימות שעדיין ממתין
- בדיקת YAML המקומית עברה; היא אינה מחליפה הרצת GitHub Actions בפועל.
- יש לבדוק לאחר ה-commit שהמטריצה החדשה רצה, שחמשת דוחות התחום הועלו, ושארטיפקט Sefaria המאוחד נבנה.
- לא בוצע אימון, לא נפתח מבחן עיוור, ולא שונו משקולות.
- main לא שונה; PR #1 נשאר פתוח ולא מוזג.


## אופטימיזציה נוספת — תור כתיבות משותף, 28 בדצמבר 2026
- שלושת ה-workflows שכותבים לענף המחקר (build-source-approval-queue, record-source-review-approvals, sync-pending-pd-text-corpus) משתמשים כעת באותה קבוצת concurrency: `research-branch-writes-${{ github.ref }}`.
- הוגדר `queue: max`, כלומר עד 100 הרצות ממתינות נשמרות ומעובדות בזו אחר זו; אין ביטול של כתיבה שכבר התחילה ואין החלפה שקטה של ריצה ממתינה. לפי תיעוד GitHub, FIFO נקבע לפי זמן הכניסה בפועל לתור, ולא בהכרח לפי זמן ה-dispatch.
- ביטול הריצה הפעילה הוסר מ-build-source-approval-queue; record-source-review-approvals עבר מקבוצת concurrency פרטית לתור הכתיבות המשותף.
- sync-pending-pd-text-corpus הפך להפעלה ידנית בלבד, עם source_run_id חובה, במקום הפעלה בעת שינוי קובץ ה-workflow ושימוש ב-run ID קבוע ישן. כך שינוי הגדרה לא יגרום אוטומטית להעתקת מאגר לענף.
- לא שונו קוד בניית המקורות, נתוני האישור, או כללי האישור. הכתיבות נותרו מוגבלות לענף torah-lab-stage-c.
- בדיקות ההרצה של שלושת התהליכים נוצרות בעקבות שינוי קובצי ה-workflow; יש לוודא שהן מסתיימות, ושאין התנגשויות commit. לא לשנות main ולא למזג PR #1.


## איחוד נוסף — Public Domain candidate preflight ותור זכויות, 28 בדצמבר 2026
- ה-workflow `public-domain-training-candidates.yml` אוחד לתוך `public-domain-rights-review-queue.yml` כ-job עצמאי בשם `candidate-preflight`.
- בדיקת היחידה `test_validate_public_domain_training_candidates.py` רצה פעם אחת בלבד; job הזכויות ממשיך להריץ את בדיקותיו הייחודיות, כולל בניית תור הזכויות ובדיקת טופס ה-JavaScript.
- נשמרו שני הארטיפקטים: `public-domain-text-candidate-preflight` ו-`public-domain-training-rights-review`.
- שתי העבודות רצות במקביל בתוך workflow אחד, ללא תלות ביניהן; ה-workflow נכשל אם אחת מהן נכשלת.
- הוסרה מעטפת workflow כפולה אחת; מספר workflows יורד מ-61 ל-60. לא שונו נתוני המועמדים, ספירות, החלטות זכויות או שערי אימון.
- בדיקת GitHub Actions של ה-workflow המאוחד נדרשת לפני סימון הצלחה.
