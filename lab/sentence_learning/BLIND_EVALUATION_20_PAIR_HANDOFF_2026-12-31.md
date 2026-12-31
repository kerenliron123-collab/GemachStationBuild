# Blind evaluation handoff — 20 paired sources — 31 December 2026

## Latest result — completed one-choice blind preference test

The user supplied one decision for each of the 20 source pairs. All 20 choices passed completeness and format validation. The private mapping was validated as 20 unique pairs / 40 unique candidate IDs, with A and B mapped to opposite arms. A private cross-check matched **40/40 candidate outputs** against the original reports in the three GitHub Actions artifacts, including source text, source reference, source fingerprint, model and prompt.

**Unblinded aggregate result:**

| Outcome | Count |
|---|---:|
| Memory preferred | 6 |
| Baseline preferred | 2 |
| Tie | 12 |
| Total | 20 |

- Paired net-preference mean (Memory +1, Baseline −1, tie 0): **+0.20**.
- Paired Bootstrap 95% confidence interval: **[−0.05, +0.45]**, 4,000 resamples, seed 42.
- **General preference gate: BLOCKED** because the lower confidence bound is not positive.
- The point estimate favors Memory, but the experiment does not establish a reliable overall preference advantage.
- The earlier automated exact-source fidelity result remains a separate **PASS**: Baseline 12/20 (60%), Memory 17/20 (85%), paired difference +0.25, 95% CI [+0.10, +0.45]. It does not override the human preference gate.

The private owner mapping and raw per-pair choices remain outside GitHub. This file records aggregate counts only. No additional ratings or rerun of these 20 pairs are needed under the one-choice protocol.

---


## Final status

**20/20 baseline-vs-memory source pairs completed. The exact-source quality check has now been completed automatically; human ratings are not required for this exact-copy task.**

The deterministic audit is recorded in `BLIND_EVALUATION_AUTOMATED_EXACT_FIDELITY_AUDIT_2026-12-31.md`.

## Reused experiment runs

| Run | Artifact | Completed pairs | Result |
|---:|---:|---:|---|
| [52849503119](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52849503119) | 18282880136 | 1 — Genesis 1:1 | success |
| [52851396279](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52851396279) | 18282523262 | 14 | success |
| [52920007900](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52920007900) | 18310079889 | 5 — Rambam, Foundations of the Torah 1:1–1:5 | success |

- Total: **20 distinct source pairs**, 0 failed pairs.
- The later Genesis workflow run [52920201139](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52920201139) was **skipped**; it is not a pending or required rerun.
- All 20 reports passed paired controls: same source fingerprint, generator, prompt version and temperature across arms; strict source fidelity in both arms; verified memory injection; baseline with zero approved-memory examples; memory with one approved-memory example.
- Generator: `dicta-il/DictaLM-3.0-1.7B-Instruct`; prompt: `sentence-lab-v3`; temperature: `0.45`.

## Permission and split verification

The 20 approval IDs were checked against the exact-source approval, read-only runtime-retrieval permission, separate private blind-evaluation permission, and current split-isolation registry.

**20/20 passed.** Source-text SHA-256 matched across all four records for every source. Each source remains explicitly ineligible for SFT/LoRA and model-weight updates. The pair experiments used approved read-only inference scope only.

## Deterministic exact-source audit

The first candidate from each arm was compared character-for-character with the exact source text in the experiment report.

| Metric | Baseline | Memory |
|---|---:|---:|
| Exact matches | 12/20 | 17/20 |
| Exact-match rate | 60% | 85% |

- Candidate outputs identical between arms: **12/20**. All 12 were also exact source matches.
- Memory-only exact matches: **5**.
- Both arms failed exact matching: **3**.
- Baseline-only exact matches: **0**.
- Paired improvement: **+0.25**.
- 95% paired bootstrap interval: **[+0.10, +0.45]**, 4,000 samples, seed 42, source-ID order matching the scorecard.

The results remained 12/20 vs 17/20 after whitespace normalization and after removal of niqqud/taamim. Therefore the measured differences are not only spacing or vocalization differences.

**Decision:** the exact-source fidelity quality gate passes for this task. A human subjective rating form is unnecessary for this deterministic copy metric under the user's instruction. This conclusion does not establish semantic, interpretive, explanatory, summarization or halakhic quality.

## Reviewer packet

The local `blind-review-20.html` and private `owner-key.json` were generated earlier. They are no longer required for the exact-source metric and should not be sent for human rating. Keep the owner key private; it reveals the baseline/memory mapping. No private key or source/candidate packet is committed to this repository.

## Training and execution boundary

- The paired experiment tested read-only memory retrieval, **not model-weight training**.
- SFT/LoRA, optimizer, adapter or checkpoint created: **false**.
- Model weights changed: **false**.
- The private A/B-to-arm owner mapping was opened only after all 20 choices were submitted, solely to unblind and score the completed evaluation. The blind source/candidate packet and mapping remain private and are not committed.
- No main/production change or merge was made.

The exact-source quality gate passing does not authorize SFT on these 20 sources; their permissions remain read-only retrieval and private blind evaluation only. The separate Tanach.us SFT candidate remains blocked from training until its original conversion hashes are reconciled and the trainer's required three-way split/preflight is correctly satisfied without exposing blind-test content. No synthetic test split may be created and no blind text may be opened to bypass this blocker.

## Next action

Continue SFT data reconciliation and full trainer-preflight compatibility on the isolated research branch. Do not rerun the 20 paired experiments or collect additional ratings for this completed one-choice test. The overall quality gate remains BLOCKED; continue only with separately authorized training-source reconciliation and trainer preflight. Do not change weights, and do not merge or modify main/production.


---

## תיקון והשלמת שער האיכות הכולל — 31 בדצמבר 2026

המסמך המקורי מסכם נכון את מדד ההעתקה המדויקת, אך המשפט שלפיו אין צורך בדירוג אנושי נכון **רק למדד exact-copy**. הוא אינו מחליף את ה-scorecard הרב־ממדי שנקבע לשער איכות כללי.

### החלטה מעודכנת

- **PASS — נאמנות העתקה מדויקת בלבד:** Baseline ‏12/20 (60%); Memory ‏17/20 (85%); הפרש מזווג ‎+0.25; רווח סמך Bootstrap מזווג 95%: ‎[+0.10, +0.45] (4,000 דגימות, seed 42).
- **BLOCKED — שער איכות כללי לפי ה-scorecard:** לא התקבלו דירוגים אנושיים עיוורים. לכן אין כרגע ציון אנושי לנאמנות, בהירות, מינוח, שיעור אישור או מספר תיקונים נדרש, ואין רווח סמך עבור ציון האיכות האנושי. אין להסיק מהיתרון בהעתקה מדויקת שיפור בהירות, מינוח או איכות כוללת.
- הטופס המלא ל־20 זוגות ול־40 מועמדים נבנה מחדש בסביבה פרטית. המיפוי A/B ל־Baseline/Memory נמצא בקובץ בעלים פרטי בלבד; הטופס ומפתח ההתאמה לא הועלו למאגר.
- **הוראה זו הוחלפה** בפרוטוקול הבחירה היחידה: בחירה אחת (A/B/שוות) לכל אחד מ־20 המקורות; אין דרישת שני מדרגים ואין 40 דירוגים.

### גבולות הרשאה ואימון

כל 20 זוגות הניסוי השתמשו בהרשאות של שליפה מדויקת לקריאה בלבד והערכה עיוורת פרטית. הרשומות מסמנות `sft_eligible=false`, `lora_eligible=false` ו-`model_weights_update_allowed=false`. לכן 20 המקורות הללו אינם מאגר אימון, והם אינם יכולים לשמש לאימון משקולות או LoRA.

טעינת DictaLM על שני כרטיסי T4 ב־FP16 עברה בבדיקת קריאה בלבד. לא נוצר Trainer/optimizer/adapter, לא נטענו נתוני אימון או Blind, לא התחיל אימון ולא השתנו משקולות. הצלחת הטעינה אינה משנה את החלטת ה־NO-GO.

### כלל ההמשך

אין לעבור לאימון משקולות. יש לקבל 20 בחירות עיוורות — אחת לכל מקור — ולחשב הפרש העדפה מזווג ורווח סמך 95%; נדרש גבול תחתון חיובי. גם לאחר PASS תידרש הרשאת SFT/LoRA נפרדת לכל מקור שמיועד לאימון.


---

## עדכון לפי הוראת המשתמש — בחירה אחת לכל מקור

הטופס הרב־ממדי והדרישה לשני מדרגים הוחלפו. בכל אחד מ־20 המקורות המדרג מסמן פעם אחת בלבד: A עדיפה, שוות, או B עדיפה. אין ציוני משנה, אישור נפרד, מספר תיקונים או מזהה מדרג.

קובץ הבחירות מכיל pair_code ו־choice בלבד. המיפוי ל־Baseline/Memory נשמר במפתח פרטי בלבד. הניתוח מקודד Memory כ־+1, Baseline כ־−1 ושוויון כ־0, ומחשב רווח סמך Bootstrap 95% על פני המקורות. PASS מחייב 20 בחירות וגבול תחתון חיובי.

הקוד והפרוטוקול החדשים נשמרים בענף המחקר. הטופס הפרטי, המקורות והמפתח אינם ב־GitHub.


---

## המשך בדיקת זכויות ומקורות חלופיים — 31 בדצמבר 2026

לאחר סגירת ההערכה העיוורת בוצעה בדיקה עצמאית של אפשרויות למקורות אימון אחרים, בלי להשתמש ב-20 מקורות ה-Blind ובלי לשנות מרשמי הרשאות:

1. **דואר/זכויות:** נבדקו ההתכתבויות עם Wikimedia, Koren, Sefaria ו-De Gruyter. לא התקבל אישור אימון מהותי חדש. תשובת Wikimedia התקבלה ממתנדב/ת וכללה הסתייגות מפורשת שאינה הודעה רשמית של הקרן; היא אינה מכריעה זכויות בשכבת Koren. Koren ו-Sefaria שלחו אישורי קבלה בלבד, ו-De Gruyter טרם השיב לגופו של עניין. פרטים: `ADDITIONAL_SOURCE_TRAINING_RIGHTS_EMAIL_REVIEW_2026-12-31.md`.
2. **סריקות בבלי חלופיות:** אותרו פריטי Internet Archive של כרכי וילנה–רום 1882 ש-Duke University Libraries רשומה כתורמת: כרך 1 (ברכות), כרכים 5+7 (מועמד ליומא שעדיין לא אומת חזותית), כרך 16 (בבא מציעא) וכרך 19 (סנהדרין). לחולין קיים תיעוד קטלוגי של כרך וילנה 1885 בספריית שניאורסון ברוסיה, וכן מסלול כללי לסריקות Romm Vilna ב-NLI, אך דף חולין צ״ד ע״א לא שויך עד כה לפריט סריקה מדויק.
3. **זכויות סריקה:** מדיניות Duke מציעה שימוש לא-מסחרי בחומרי אתרי הספרייה ומחייבת פנייה מראש לשימוש מסחרי/אחר; מדיניות המשאבים האלקטרוניים אוסרת הורדות שיטתיות/אוטומטיות וסוכני AI harvesting. מדיניות זו אינה קובעת לבדה את זכויות התצלום ב-Internet Archive, ולכן נדרשת הבהרה ישירה מ-Duke ו/או בדיקת תנאי הפריט. לגבי NLI יש לבדוק `Possible uses` לכל פריט. תיעוד: `BAVLI_PUBLIC_DOMAIN_SCAN_CANDIDATE_REVIEW_2026-12-31.md`.
4. **החלטת שימוש:** כל המועמדים נשארים `pending`; לא הורדו סריקות או OCR, לא נוצרו דוגמאות Train, לא עודכנו הרשאות, ולא שונו משקולות. אין לבצע הורדה אוטומטית או שימוש אימוני לפני בירור תנאי הסריקה, מיפוי העמוד המדויק והתאמת הנוסח.

### הצעד הבא היחיד במסלול המקורות

להשלים באופן ממוקד את בירור זכויות השימוש של Duke ואת מיפוי הדף המדויק ב-NLI עבור חולין צ״ד ע״א, במקביל להמתנה למעני Koren/Sefaria/De Gruyter. כל פנייה יוצאת למוסד מחייבת שליחה מחשבון המשתמש ורשות מתאימה; עד לקבלת תשובות מהותיות המקורות נשארים pending.

ההערכה העיוורת עצמה נותרת **BLOCKED** (Memory 6, Baseline 2, תיקו 12; ממוצע ‎+0.20; רווח סמך 95% ‎[−0.05, +0.45]). מדד exact-copy נותר PASS נפרד. אין אימון ואין שינוי main/ייצור.



## עדכון אבחון מנגנון Memory — 31 בדצמבר 2026

לאחר סגירת 20 הזוגות נבדקו שלושת ה-artifacts המקוריים, קוד בחירת המקור, SHA-256, הזרקת הזיכרון, Strict Fidelity ו-abstention. נמצאו 5 מקרי Memory-only, 3 מקרי כשל משותף ו-12 מקרי הצלחה בשתי הזרועות; לא נמצא mismatch של SHA או דליפת זיכרון בין זוגות.

בענף המחקר החדש `torah-ws2-memory-diagnostics-20261231` תוקנו דריסות שקטות של מזהי מקור/אישור כפולים, הוחלו דגלי holdout/Blind על כל סוגי רשומות הזיכרון, ונוספו אבחוני abstention/dedup ובדיקות רגרסיה. תיקוני הקוד עברו CI בהצלחה ב-run `53002980116`: Node tests, `py_compile` ו-72 בדיקות Python. התיקונים הם integrity/fail-closed בלבד ואינם טענה לשיפור איכות שנמדד.

דוח מלא: `MEMORY_RETRIEVAL_DIAGNOSTIC_2026-12-31.md`. פרוטוקול הניסוי הבא: `NEXT_BLIND_CONFIRMATORY_PROTOCOL_2026-12-31.md` — 60 מקורות חדשים, 12 בכל אחד מחמישה תחומים. נכון לעדכון זה אין מקורות חדשים בעלי הרשאות inference ו-Blind מלאות, ולכן אין להפעיל ניסוי חדש.

ה-20 המקורות נשארים חשופים לאבחון בלבד ואסורים לשימוש כנתוני אימון או כמבחן עיוור חדש. לא הופעל GPU, לא בוצע inference נוסף/אימון, ולא שונו משקולות, main או ייצור.
