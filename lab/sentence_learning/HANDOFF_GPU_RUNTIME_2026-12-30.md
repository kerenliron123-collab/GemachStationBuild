# HANDOFF — DictaLM GPU runtime / Kaggle T4x2
תאריך: 2026-12-30  
מאגר: `kerenliron123-collab/GemachStationBuild`  
ענף: `torah-ws3-gpu-runtime-20261230`

## תוצאה

הוכנה סביבת התקנה ייעודית CUDA 13.0 ונוספה בדיקת טעינה לקריאה בלבד של משקולות DictaLM, על שני כרטיסי T4 בזה אחר זה. ההרצה מתוזמרת דרך GitHub Actions ו־Kaggle CLI על אותו Kernel פרטי שכבר עבר GPU preflight. תוצאת הטעינה בפועל נמצאת בהרצה 52825701632; אין לסמן PASS עד לקריאת דוח ה־JSON משני הכרטיסים.

## קבצים שנוספו

- `lab/sentence_learning/dictalm_t4x2_runtime_lock.txt` — נעילת חבילות Python לפי freeze של CI מוצלח, למעט PyTorch שמותקן בנפרד מ־cu130.
- `lab/sentence_learning/dictalm_t4x2_load_smoke.py` — טעינת base checkpoint בלבד; בודק כל T4 בנפרד, התאמת checkpoint keys, ומפיק JSON עם VRAM.
- `lab/sentence_learning/DICTALM_KAGGLE_T4X2_RUNTIME_2026-12-30.md` — ממצאים, פקודות שחזור, שערי הצלחה ו־Go/No-Go.
- `lab/sentence_learning/dictalm_environment_preflight.py` — עדכון דרישת Python ל־3.11 כדי להתאים ל־Transformers 5.27.1 ול־HF stack.
- `lab/sentence_learning/test_dictalm_environment_preflight.py` — בדיקה שמוודאת ש־Python 3.10 נחסם.
- מסמך זה.

## עובדות נעולות

- DictaLM: `dicta-il/DictaLM-3.0-1.7B-Instruct`
- Revision: `5add44d6941d6ffb9eb6cc6b516f9fb4fd472494`
- Architecture: Qwen3 / Qwen3ForCausalLM
- Chat template SHA-256: `00d3026f698ff7f844f9b489b1491b5423ed872b2e5bd7e68b0596c53f7ed784`
- PyTorch: `2.14.1` עם CUDA wheel `cu130`
- Stack: Transformers 5.27.1, Datasets 5.2.0, PEFT 0.22.0, TRL 1.20.0, Accelerate 1.16.0, Safetensors 0.8.0, Hugging Face Hub 2.8.0, SentencePiece 0.2.1, Protobuf 6.33.6, tokenizers 0.23.3.
- Model checkpoint file: 3,441,185,576 bytes. דרישת דיסק לבדיקה: 8GiB פנויים.
- דרישת טעינה: לפחות 8GiB VRAM פנויים בכל GPU בנפרד. שני T4 אינם מאחדים את הזיכרון ל־32GB.
- CUDA 13.x דורש דרייבר NVIDIA בגרסה 580 ומעלה; בדיקת ה־GPU שסופקה כבר עברה ואינה מורצת מחדש.
- המאמן הקיים משתמש בכרטיס פעיל יחיד; אינו מגדיר במפורש חלוקה של checkpoint בין GPUs.

## סטטוס

- GPU preflight: PASS לפי נתוני המשתמש; לא חזרנו עליו.
- תוכנת HF API: PASS בהיסטוריית CI על CPU ובמודל קטן/ריק.
- בדיקת משקולות אמיתיות על T4: PENDING.
- הרצת syntax/unit tests לאחר שינויי הסביבה: NOT RUN בצ'אט זה; אין לייחס להם PASS עד הרצה.
- אימון: NOT STARTED.
- נתוני אימון / blind test: NOT LOADED.
- Base/adapter weights changed: FALSE.

## הצעד הבא

ב־Kaggle, לאחר התקנה לפי המסמך, להריץ:

```bash
python lab/sentence_learning/dictalm_t4x2_load_smoke.py \
  --output-dir /kaggle/working/dictalm-t4x2-load-smoke \
  --min-free-vram-gb 8 \
  --min-free-disk-gb 8
```

להחזיר את `dictalm-t4x2-model-load-smoke.json` ואת `dictalm-t4x2-resolved-freeze.txt`. רק אם שתי טעינות ה־T4 מצליחות, ניתן לסמן את שער הטעינה הטכני PASS. זה עדיין לא פותח אימון: שער ההרשאות, מערך SFT המורשה, blind quality gate והאישור הנפרד להרצת אימון נשארים מחייבים.

## גבולות

לא שונו `main`, קוד ייצור או משקולות. לא הורץ GPU preflight, לא הופעל אימון, ולא נטענו train/validation/test או blind test.
