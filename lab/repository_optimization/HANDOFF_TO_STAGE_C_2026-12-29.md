

## תיקון snapshot הרשאות — revalidation אחרי CI מוצלח — 29.12.2026

העדכון הזה **מחליף** את סעיף התיקון הקודם שהסתיים בטענה על שלושה שדות חסרים ו-18 אי-התאמות ראיית אישור. אותה אזהרה אינה תקלה פעילה ב-snapshot העדכני.

- ענף stage-c נבדק בראש `2e73748ad7f25fe70da45b4dad7d2bc32f59dc34`.
- נמצאו 19 הרשאות שליפה פעילות, 19 רשומות JS תואמות ו-19 approval/source IDs ייחודיים. ה-Git blob SHA בכל ההרשאות תואם ל-JS registry הנוכחי.
- כל 19 ההרשאות מוגבלות ל-read_only_exact_source_retrieval; SFT/LoRA/שכתוב/עדכון משקולות/Blind/private holdout נשארים false.
- CI #52590287579 עבר על commit `d77a2b5749a6e7faf223c53436861f1ea0faa277`: permission validator success, Python 293/293, Node 95/95. מאז ועד ראש הענף הנוכחי השתנו רק HANDOFF, PROJECT_PROGRESS ו-RUNTIME_RETRIEVAL_PERMISSION_REVIEW_GUIDE; קובצי ההרשאות, ה-JS, הוולידטור והבדיקות לא השתנו.
- חושן משפט שפ״ח:ג׳ אינו בקשת הרשאה שאבדה ללא הסבר: קיים אישור שימור נוסח, אך שליפה חסומה ב-fail-closed exclusion בשל סתירת זכויות Sefaria PD מול NLI copyright_restricted_no_license והיעדר אימות scan/layer. אין להפעיל עד יישוב הסתירה. ברכות ב׳ ע״א/משנה נשאר לא שלם.
- פילוח 19 הפעילים: תנ״ך 6, בבלי 4, ירושלמי 4, רמב״ם 4, שו״ע 1. רישיונות: CC-BY 4, CC-BY-SA 14, PD 1.
- קובץ training_rights_decisions.jsonl מכיל 14 החלטות pending ו-0 הרשאות אימון.
- נקודת ייעול קריטית: הרשאת שליפה 20 לא תפתח את שער ה-Blind; כל 19 הרשאות השליפה אוסרות שימוש ב-holdout ובהערכה עיוורת. צריך מסלול הרשאה נפרד להערכה עיוורת ו-holdout פרטי, ומסלול נפרד לזכויות אימון.
- שערים נשארים: 19 runtime retrieval;‏ 0 blind/private holdout;‏ 0 training; project_training_run_authorized=false; blind_quality_gate_passed=false; gpu_training_ready=false; training_started=false; model_weights_changed=false. ההתקדמות בפרויקט 43%.
- דוח revalidation מלא: `STAGE_C_RUNTIME_PERMISSION_AUDIT_2026-12-29.md`. ניתוח פערי ההרשאה והמלצת ההמשך: `NEXT_PERMISSION_GATE_ANALYSIS_2026-12-29.md`.

העדכון הזה נשמר בענף המחקר בלבד. אין שינוי ב-stage-c, main או production, ואין PR/merge.