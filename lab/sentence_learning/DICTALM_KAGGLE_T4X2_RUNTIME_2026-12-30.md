# DictaLM על Kaggle T4x2 — הכנת סביבת ריצה וטעינה בלבד
תאריך: 30 בדצמבר 2026  
ענף: `torah-ws3-gpu-runtime-20261230`

## החלטה תמציתית

- **GO מותנה** לבדיקת טעינה לקריאה בלבד של משקולות DictaLM על כל אחד משני כרטיסי T4, בזה אחר זה.
- **NO-GO** לניסוי אימון LoRA הראשון בשלב זה. בדיקת טעינת המודל בפועל על Kaggle טרם בוצעה, ושערי הנתונים/אישורי האימון וההערכה העיוורת נשארים נפרדים וסגורים.
- לא בוצע GPU preflight חוזר. העובדה ששני כרטיסי T4x2, CUDA 13.0 וזיכרון/חישוב עברו preflight נלקחה כנתון שסיפק המשתמש.

## מה אומת במאגר ובמקורות

1. הענף קיים. מסמך התיאום המבוקש `PARALLEL_WORKSTREAMS_2026-12-30.md` **אינו נמצא בענף**. המסמך הזמין הוא `PARALLEL_WORK_PLAN_2026-12-29.md`; הוא מחייב הפרדת ענפים, נתונים ושערי הרשאה, ואוסר הפעלת אימון לפני אישור ושער איכות.
2. תוכנית DictaLM הקיימת משתמשת במודל `dicta-il/DictaLM-3.0-1.7B-Instruct`, ב־revision הקבוע `5add44d6941d6ffb9eb6cc6b516f9fb4fd472494`, ב־Qwen3 ובטוקנייזר עם chat template. ה־chat-template SHA-256 המאומת הוא `00d3026f698ff7f844f9b489b1491b5423ed872b2e5bd7e68b0596c53f7ed784`.
3. מאגר Hugging Face מציג `model.safetensors` בגודל 3,441,185,576 bytes (כ־3.44GB עשרוני); כל מאגר המודל באותו revision תופס כ־3.45GB. יש לדרוש לפחות 8GiB פנויים במטמון לפני הורדת המודל כדי להשאיר מרווח לקבצי עזר ולפעולות זמניות.
4. ה־T4 מספק 16GB זיכרון והוא Compute Capability 7.5. הזיכרון של שני הכרטיסים אינו מאגר מאוחד: טעינה לכרטיס יחיד עדיין מוגבלת לזיכרון של אותו כרטיס.
5. המאמן הנוכחי טוען את הבסיס ואז קורא `model.to(cuda:<device_index>)`; הוא אינו מפעיל במפורש `device_map="auto"` או חלוקת משקולות. לכן שני הכרטיסים אינם מנוצלים אוטומטית כמאגר זיכרון יחיד.
6. ה־preflight הקודם מ־28 בדצמבר בדק Python 3.11, PyTorch CPU 2.16.0, ממשקי Transformers/PEFT/TRL ויצר SFTTrainer על GPT-2 זעיר. הוא בדק את ארכיטקטורת DictaLM על `meta device` בלבד. הוא **לא** הוריד או טען טנסורים של DictaLM.
7. קובץ הדרישות הישן הפנה להתקנת CUDA 13.2. לסביבת CUDA 13.0 נבחרה נעילה נפרדת: PyTorch 2.14.1 עם wheel רשמי cu130, וחבילת שאר הספריות לפי ה־freeze המדויק שנוצר בהרצת software preflight 52380499716. גרסאות HF stack שננעלו: Transformers 5.27.1, Datasets 5.2.0, PEFT 0.22.0, TRL 1.20.0, Accelerate 1.16.0, Safetensors 0.8.0, Hub 2.8.0, SentencePiece 0.2.1, Protobuf 6.33.6 ו־tokenizers 0.23.3.

## התאמת T4 ודיוק

- PyTorch 2.14.1 מספק wheel רשמי ל־CUDA 13.0.
- CUDA 13.x דורש דרייבר NVIDIA בגרסה 580 ומעלה. בדיקת Kaggle שסופקה עברה; סקריפט הטעינה יוודא ש־PyTorch רואה CUDA 13.0, אך לא יריץ מחדש את בדיקת ה־GPU הקודמת.
- CUDA 13 תומך בארכיטקטורת Turing (T4, CC 7.5). לפי קוד המאמן, אם BF16 אינו נתמך בכרטיס — כמו שצפוי ב־T4 — ישמש FP16.
- גודל המשקולות BF16 במאגר הוא כ־3.44GB, אך בדיקת הטעינה משתמשת באותו כלל precision של המאמן: BF16 רק אם PyTorch מדווח תמיכה; אחרת FP16. אין להסיק מגודל הקובץ לבדו את שיא צריכת ה־VRAM.
- סף 8GiB פנויים הוא סף שמרני לבדיקת טעינה, לא הוכחה שמספיק לאימון LoRA ב־batch/sequence המוגדרים. אימון עדיין דורש מדידת peak memory אמיתית וריצה מורשית נפרדת.

## שחזור ההתקנה ב־Kaggle

ב־Notebook חדש או session נקי, לאחר בחירת GPU שכבר הוקצה, מהרצת שורש המאגר:

```bash
python --version
python -m pip install --no-cache-dir torch==2.14.1 --index-url https://download.pytorch.org/whl/cu130
python -m pip install --no-cache-dir -r lab/sentence_learning/dictalm_t4x2_runtime_lock.txt
python -m pip check
```

הנעילה מכילה את כל גרסאות חבילת התוכנה וה־transitive packages שנרשמו ב־CI הקודם, למעט PyTorch שהותקן בנפרד כמנוע cu130. חבילות CUDA הנלוות ל־wheel נפתרות לפי metadata של PyTorch; לכן לאחר ההתקנה יש לשמור את ה־freeze המלא של Kaggle:

```bash
python -m pip freeze --all > /kaggle/working/dictalm-t4x2-resolved-freeze.txt
```

## בדיקת טעינה בלבד — ללא נתונים וללא אימון

```bash
python lab/sentence_learning/dictalm_t4x2_load_smoke.py \
  --output-dir /kaggle/working/dictalm-t4x2-load-smoke \
  --min-free-vram-gb 8 \
  --min-free-disk-gb 8
```

הסקריפט:
- מאמת Python, גרסאות ספריות ו־CUDA 13.0.
- מוודא ששני הכרטיסים הם T4 ב־CC 7.5.
- טוען config וטוקנייזר מ־revision נעול, ובודק hash של chat template.
- בודק שיש לפחות 8GiB פנויים בכל כרטיס ו־8GiB פנויים בדיסק המטמון.
- טוען את משקולות DictaLM על GPU אחד בכל פעם, בהתאם לנתיב הטעינה של המאמן; בודק שאין missing/unexpected/mismatched keys, שכל הפרמטרים נמצאים על הכרטיס ושהם קפואים, מודד peak VRAM ומשחרר את המודל לפני בדיקת הכרטיס הבא.
- אינו מקבל נתיב dataset, אינו טוען train/validation/test, אינו טוען blind test, אינו יוצר Trainer/optimizer/adapter ואינו מבצע forward או train.

תוצר:
`/kaggle/working/dictalm-t4x2-load-smoke/dictalm-t4x2-model-load-smoke.json`

## מה נחשב הצלחה

כל אלה נדרשים:
- `status=passed`
- שתי בדיקות GPU הושלמו בהצלחה (שני כרטיסי T4)
- revision ו־chat template תואמים
- כל משקולות הבסיס הועלו לכרטיס הבדיקה וקפואות
- נשמרים שדות VRAM לפני/אחרי ושיא הקצאה לכל כרטיס
- `datasets_loaded=false`, `blind_test_loaded=false`, `training_started=false`, `model_weights_changed=false`
- `pip check` ללא שגיאות

## Go/No-Go לניסוי הראשון

| רכיב | מצב |
|---|---|
| GPU preflight פיזי | PASS לפי פלט Kaggle שסופק; לא הורץ שוב |
| תוכנת HF stack / API | PASS בבדיקת CPU קודמת |
| Python minimum | תוקן מ־3.10 ל־3.11 |
| התאמת CUDA wheel ל־CUDA 13.0/T4 | GO לפי wheel רשמי וארכיטקטורת Turing |
| משקולות DictaLM בפועל על T4 | PENDING — מחייב את סקריפט הטעינה לעיל |
| זיכרון שיא לכל כרטיס | PENDING — יימדד בסקריפט הטעינה |
| אימון LoRA | NO-GO עד מעבר load smoke, אישורי אימון נפרדים, dataset מורשה ושער blind איכותי |
| blind test / נתוני אימון | לא נטענו ולא ייטענו בבדיקה זו |
| שינוי משקולות | לא בוצע |

## מגבלות ביצוע בצ'אט זה

אין כאן חיבור ישיר ל־Kaggle Kernel/Notebook שמאפשר להפעיל את הסקריפט בכרטיסי ה־T4 המאומתים. לכן נכתבה בדיקת טעינה ניתנת לשחזור והותאמה נעילת ההתקנה; לא נטען שהמודל עצמו כבר נטען על ה־T4. יש להריץ את פקודת ה־smoke בתוך ה־Kaggle session כדי לסגור את נקודת ה־PENDING.
