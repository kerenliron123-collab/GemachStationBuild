'use strict';
(function attach(root) {
  const records = Object.freeze([
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "shulchan_aruch-8b59fda9120fb9e9f49d",
    "approval_id": "human-source-preservation-source-preservation-shulchan_aruch-8b59fda9120fb9e9",
    "domain": "shulchan_aruch",
    "work": "Shulchan Arukh, Orach Chayim",
    "reference": "Shulchan Arukh, Orach Chayim 117:4",
    "reference_aliases": [
      "אורח חיים קי״ז:ד׳",
      "שולחן ערוך אורח חיים קי״ז:ד׳"
    ],
    "version_title": "Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893",
    "license": "Public Domain",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Halakhah/Shulchan%20Arukh/Shulchan%20Arukh%2C%20Orach%20Chayim/Hebrew/Maginei%20Eretz%20Shulchan%20Aruch%20Orach%20Chaim%2C%20Lemberg%2C%201893.json",
    "attribution_url": "https://www.nli.org.il/he/books/NNL_ALEPH002084080",
    "source_text_sha256": "30cb1126119e55ace3d01988c91cff3efa55bfbef7e833c170273330639a2513",
    "source_text": "אם לא שאל מטר בימות  הגשמים מחזירין אותו  אע\"פ ששאל  טל אבל אם שאל מטר ולא טל אין מחזירין אותו:",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "runtime_retrieval_allowed": true,
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-24",
    "runtime_retrieval_approval_evidence": "Existing separately approved read-only exact-source retrieval permission; scope remains unchanged.",
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "tanakh-genesis-1-1-additional-20261225",
    "approval_id": "human-source-preservation-source-preservation-additional-tanakh-genesis-1-1-20261225",
    "domain": "tanakh",
    "work": "בראשית",
    "reference": "Genesis 1:1",
    "reference_aliases": [],
    "version_title": "Miqra according to the Masorah",
    "license": "CC-BY-SA",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Tanakh/Torah/Genesis/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
    "attribution_url": "https://he.wikisource.org/wiki/מקרא_על_פי_המסורה",
    "source_text_sha256": "8e5dd6eab35248f889d880d2996f69f6253c016a9e76c394670abe438ec974de",
    "source_text": "בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים אֵ֥ת הַשָּׁמַ֖יִם וְאֵ֥ת הָאָֽרֶץ׃",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-25",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-25",
      "source_text_sha256": "8e5dd6eab35248f889d880d2996f69f6253c016a9e76c394670abe438ec974de",
      "canonical_attribution_url": "https://he.wikisource.org/wiki/מקרא_על_פי_המסורה",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Genesis%201.1",
          "https://he.wikisource.org/wiki/בראשית_א,_א"
        ],
        "edition_checked": [
          "https://www.sefaria.org/api/v3/texts/Genesis%201.1?version=hebrew%7CMiqra%20according%20to%20the%20Masorah&return_format=text_only&fill_in_missing_segments=0",
          "https://huggingface.co/Sefaria/database_export/raw/956177e19a38350a6f1ae95b5d283b180d8b9147/json/Tanakh/Torah/Genesis/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
          "https://www.sefaria.org/Genesis.1.1?lang=he&vhe=hebrew%7CMiqra_according_to_the_Masorah&with=About"
        ],
        "source_text_checked": [
          "https://www.sefaria.org/api/v3/texts/Genesis%201.1?version=hebrew%7CMiqra%20according%20to%20the%20Masorah&return_format=text_only&fill_in_missing_segments=0",
          "https://huggingface.co/Sefaria/database_export/raw/956177e19a38350a6f1ae95b5d283b180d8b9147/json/Tanakh/Torah/Genesis/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
          "https://he.wikisource.org/wiki/בראשית_א,_א"
        ],
        "license_checked": [
          "https://huggingface.co/Sefaria/database_export/raw/956177e19a38350a6f1ae95b5d283b180d8b9147/json/Tanakh/Torah/Genesis/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
          "https://he.wikisource.org/wiki/ויקיטקסט:מבוא_למקרא_על_פי_המסורה/פרק_א"
        ],
        "attribution_checked": [
          "https://huggingface.co/Sefaria/database_export/raw/956177e19a38350a6f1ae95b5d283b180d8b9147/json/Tanakh/Torah/Genesis/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
          "https://he.wikisource.org/wiki/מקרא_על_פי_המסורה",
          "https://he.wikisource.org/wiki/משתמש:Dovi/מקרא_על_פי_המסורה"
        ]
      },
      "limitations": "הטקסט נשמר כמחרוזת Unicode לאחר הסרת תגית התצוגה בלבד ונרמול NFC; בדיקת Sefaria Ref ו-Texts v3 אישרה התאמה מדויקת לאחר NFC ורווחים בלבד, תוך שמירת ניקוד וטעמי המקרא. מהדורת MAM מזוהה במפורש בקובץ הייצוא של ספריא, שבו מופיעים גם הרישיון CC-BY-SA וכתובת versionSource. האישור מתייחס להעתק המקור בלבד ואינו מאשר פלט AI, פרפרזה, פירוש או פסיקה."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": true,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "tanakh-genesis-1-3-additional-20261224",
    "approval_id": "human-source-preservation-source-preservation-additional-tanakh-genesis-1-3-20261224",
    "domain": "tanakh",
    "work": "בראשית",
    "reference": "Genesis 1:3",
    "reference_aliases": [],
    "version_title": "Miqra according to the Masorah",
    "license": "CC-BY-SA",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Tanakh/Torah/Genesis/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
    "attribution_url": "https://he.wikisource.org/wiki/מקרא_על_פי_המסורה",
    "source_text_sha256": "15da9f05ea03b1fbc8f4414eca91856d9951bd98efb5de14cc731fd2bab4a044",
    "source_text": "וַיֹּ֥אמֶר אֱלֹהִ֖ים יְהִ֣י א֑וֹר וַֽיְהִי־אֽוֹר׃",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-24",
      "source_text_sha256": "15da9f05ea03b1fbc8f4414eca91856d9951bd98efb5de14cc731fd2bab4a044",
      "canonical_attribution_url": "https://he.wikisource.org/wiki/מקרא_על_פי_המסורה",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Genesis%201.3"
        ],
        "edition_checked": [
          "https://www.sefaria.org/api/v3/texts/Genesis%201.3?version=hebrew%7CMiqra%20according%20to%20the%20Masorah&return_format=text_only&fill_in_missing_segments=0"
        ],
        "source_text_checked": [
          "https://www.sefaria.org/api/v3/texts/Genesis%201.3?version=hebrew%7CMiqra%20according%20to%20the%20Masorah&return_format=text_only&fill_in_missing_segments=0",
          "https://huggingface.co/Sefaria/database_export/blob/956177e19a38350a6f1ae95b5d283b180d8b9147/json/Tanakh/Torah/Genesis/Hebrew/Miqra%20according%20to%20the%20Masorah.json"
        ],
        "license_checked": [
          "https://www.sefaria.org/api/v3/texts/Genesis%201.3?version=hebrew%7CMiqra%20according%20to%20the%20Masorah&return_format=text_only&fill_in_missing_segments=0",
          "https://creativecommons.org/licenses/by-sa/"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/wiki/מקרא_על_פי_המסורה",
          "https://www.sefaria.org/api/v3/texts/Genesis%201.3?version=hebrew%7CMiqra%20according%20to%20the%20Masorah&return_format=text_only&fill_in_missing_segments=0"
        ]
      },
      "limitations": "Sefaria Ref and Texts APIs confirmed Genesis 1:3, the Masorah edition, CC-BY-SA, the canonical Wikisource attribution target, and an exact segment match using NFC and whitespace-only normalization. This entry preserves only the exact source text. It does not approve DictaLM output, commentary, interpretation, or halakhic conclusions."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": true,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "gemara_bavli-65c3bb2dddb2b69356ff",
    "approval_id": "human-source-preservation-source-preservation-gemara_bavli-65c3bb2dddb2b693",
    "domain": "gemara_bavli",
    "work": "Sanhedrin",
    "reference": "Sanhedrin 7a:8",
    "reference_aliases": [],
    "version_title": "Wikisource Talmud Bavli",
    "license": "CC-BY-SA",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Nezikin/Sanhedrin/Hebrew/Wikisource%20Talmud%20Bavli.json",
    "attribution_url": "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99",
    "source_text_sha256": "175fed8cf05b0e8488008f930fb4f23bf27afe42301d1ef4c830ba7633c52cab",
    "source_text": "ההוא דהוה קאמר ואזיל טוביה דשמע ואדיש חלפוה בישתיה מאה א\"ל שמואל לרב יהודה קרא כתיב פוטר מים ראשית מדון ריש מאה דיני",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-24",
      "source_text_sha256": "175fed8cf05b0e8488008f930fb4f23bf27afe42301d1ef4c830ba7633c52cab",
      "canonical_attribution_url": "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Sanhedrin%207a%3A8",
          "https://he.wikisource.org/wiki/בבלי_סנהדרין_ז_א"
        ],
        "edition_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Nezikin/Sanhedrin/Hebrew/Wikisource%20Talmud%20Bavli.json",
          "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99"
        ],
        "source_text_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Nezikin/Sanhedrin/Hebrew/Wikisource%20Talmud%20Bavli.json",
          "https://he.wikisource.org/wiki/בבלי_סנהדרין_ז_א"
        ],
        "license_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Nezikin/Sanhedrin/Hebrew/Wikisource%20Talmud%20Bavli.json",
          "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99",
          "https://he.wikisource.org/wiki/בבלי_סנהדרין_ז_א"
        ]
      },
      "limitations": "הטקסט המאושר נשמר בדיוק כפי שנמצא במהדורה המאומתת ב-Sefaria API, ללא החלפה בנוסח מאתר משני. קישורי ויקיטקסט שימשו להצלבת מראה המקום ולעיון בנוסח המקביל; בין מהדורות עשויים להופיע הבדלי כתיב, ניקוד, קיצורים וסימני עריכה. במקומות שבהם דף ויקיטקסט אינו מציג את אותו נוסח מהדורה במדויק, האימות המילולי נשען על ה-API ועל פרטי המהדורה והייחוס המתועדים בתור. האישור אינו כולל פרפרזה, פירוש, פסיקה או תוכן שנוצר בידי מודל."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "gemara_bavli-867f1ff2dafcfcdc9b58",
    "approval_id": "human-source-preservation-source-preservation-gemara_bavli-867f1ff2dafcfcdc",
    "domain": "gemara_bavli",
    "work": "Yoma",
    "reference": "Yoma 38a:6",
    "reference_aliases": [],
    "version_title": "Wikisource Talmud Bavli",
    "license": "CC-BY-SA",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Moed/Yoma/Hebrew/Wikisource%20Talmud%20Bavli.json",
    "attribution_url": "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99",
    "source_text_sha256": "621118b6e7645447fd5288d86e276b45cad0dc4a99bb8bedd7909fc0622786f7",
    "source_text": "הוגרס בן לוי היה יודע פרק בשיר ולא רצה ללמד בן קמצר לא רצה ללמד על מעשה הכתב על הראשונים נאמר (משלי י, ז) זכר צדיק לברכה ועל אלו נאמר (משלי י, ז) ושם רשעים ירקב",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-24",
      "source_text_sha256": "621118b6e7645447fd5288d86e276b45cad0dc4a99bb8bedd7909fc0622786f7",
      "canonical_attribution_url": "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Yoma%2038a%3A6",
          "https://he.wikisource.org/wiki/תלמוד_בבלי"
        ],
        "edition_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Moed/Yoma/Hebrew/Wikisource%20Talmud%20Bavli.json",
          "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99"
        ],
        "source_text_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Moed/Yoma/Hebrew/Wikisource%20Talmud%20Bavli.json",
          "https://he.wikisource.org/wiki/תלמוד_בבלי"
        ],
        "license_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Moed/Yoma/Hebrew/Wikisource%20Talmud%20Bavli.json",
          "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99",
          "https://he.wikisource.org/wiki/תלמוד_בבלי"
        ]
      },
      "limitations": "הטקסט המאושר נשמר בדיוק כפי שנמצא במהדורה המאומתת ב-Sefaria API, ללא החלפה בנוסח מאתר משני. קישורי ויקיטקסט שימשו להצלבת מראה המקום ולעיון בנוסח המקביל; בין מהדורות עשויים להופיע הבדלי כתיב, ניקוד, קיצורים וסימני עריכה. במקומות שבהם דף ויקיטקסט אינו מציג את אותו נוסח מהדורה במדויק, האימות המילולי נשען על ה-API ועל פרטי המהדורה והייחוס המתועדים בתור. האישור אינו כולל פרפרזה, פירוש, פסיקה או תוכן שנוצר בידי מודל."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "gemara_bavli-8c6b91ce92d51402d086",
    "approval_id": "human-source-preservation-source-preservation-gemara_bavli-8c6b91ce92d51402",
    "domain": "gemara_bavli",
    "work": "Berakhot",
    "reference": "Berakhot 36b:17",
    "reference_aliases": [],
    "version_title": "Wikisource Talmud Bavli",
    "license": "CC-BY-SA",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Zeraim/Berakhot/Hebrew/Wikisource%20Talmud%20Bavli.json",
    "attribution_url": "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99",
    "source_text_sha256": "7adfb43ef9cc1ca63f4b9447643a1fc76b04c26c6ce8b3179400a653da9ab9ba",
    "source_text": "אמרי ליה רבנן למרימר כס זנגבילא ביומא דכפורי פטור והא אמר רבא האי המלתא דאתיא מבי הנדואי שריא ומברכין עליה בפה\"א לא קשיא הא ברטיבתא הא ביבשתא",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-24",
      "source_text_sha256": "7adfb43ef9cc1ca63f4b9447643a1fc76b04c26c6ce8b3179400a653da9ab9ba",
      "canonical_attribution_url": "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Berakhot%2036b%3A17",
          "https://he.wikisource.org/wiki/תלמוד_בבלי"
        ],
        "edition_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Zeraim/Berakhot/Hebrew/Wikisource%20Talmud%20Bavli.json",
          "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99"
        ],
        "source_text_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Zeraim/Berakhot/Hebrew/Wikisource%20Talmud%20Bavli.json",
          "https://he.wikisource.org/wiki/תלמוד_בבלי"
        ],
        "license_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Zeraim/Berakhot/Hebrew/Wikisource%20Talmud%20Bavli.json",
          "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99",
          "https://he.wikisource.org/wiki/תלמוד_בבלי"
        ]
      },
      "limitations": "הטקסט המאושר נשמר בדיוק כפי שנמצא במהדורה המאומתת ב-Sefaria API, ללא החלפה בנוסח מאתר משני. קישורי ויקיטקסט שימשו להצלבת מראה המקום ולעיון בנוסח המקביל; בין מהדורות עשויים להופיע הבדלי כתיב, ניקוד, קיצורים וסימני עריכה. במקומות שבהם דף ויקיטקסט אינו מציג את אותו נוסח מהדורה במדויק, האימות המילולי נשען על ה-API ועל פרטי המהדורה והייחוס המתועדים בתור. האישור אינו כולל פרפרזה, פירוש, פסיקה או תוכן שנוצר בידי מודל."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "gemara_bavli-c9ed9b3aae6acfa0a814",
    "approval_id": "human-source-preservation-source-preservation-gemara_bavli-c9ed9b3aae6acfa0",
    "domain": "gemara_bavli",
    "work": "Chullin",
    "reference": "Chullin 94a:7",
    "reference_aliases": [],
    "version_title": "Wikisource Talmud Bavli",
    "license": "CC-BY-SA",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Kodashim/Chullin/Hebrew/Wikisource%20Talmud%20Bavli.json",
    "attribution_url": "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99",
    "source_text_sha256": "0786b2ab8d808ab1a224a62f33921804d160a7814ab96aecc5d54d732353999f",
    "source_text": "מ\"ט איקפד אמר אביי תרנגולת טרפה הואי ויהבה ניהליה במר דשחוטה רבא אמר אנפקא אמר ליה לאשקויי ואשקייה חמרא מזיגא",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-24",
      "source_text_sha256": "0786b2ab8d808ab1a224a62f33921804d160a7814ab96aecc5d54d732353999f",
      "canonical_attribution_url": "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Chullin%2094a%3A7",
          "https://he.wikisource.org/wiki/תלמוד_בבלי"
        ],
        "edition_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Kodashim/Chullin/Hebrew/Wikisource%20Talmud%20Bavli.json",
          "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99"
        ],
        "source_text_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Kodashim/Chullin/Hebrew/Wikisource%20Talmud%20Bavli.json",
          "https://he.wikisource.org/wiki/תלמוד_בבלי"
        ],
        "license_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Kodashim/Chullin/Hebrew/Wikisource%20Talmud%20Bavli.json",
          "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/wiki/%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%91%D7%91%D7%9C%D7%99",
          "https://he.wikisource.org/wiki/תלמוד_בבלי"
        ]
      },
      "limitations": "הטקסט המאושר נשמר בדיוק כפי שנמצא במהדורה המאומתת ב-Sefaria API, ללא החלפה בנוסח מאתר משני. קישורי ויקיטקסט שימשו להצלבת מראה המקום ולעיון בנוסח המקביל; בין מהדורות עשויים להופיע הבדלי כתיב, ניקוד, קיצורים וסימני עריכה. במקומות שבהם דף ויקיטקסט אינו מציג את אותו נוסח מהדורה במדויק, האימות המילולי נשען על ה-API ועל פרטי המהדורה והייחוס המתועדים בתור. האישור אינו כולל פרפרזה, פירוש, פסיקה או תוכן שנוצר בידי מודל."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "gemara_yerushalmi-0cea43ba30caedb73342",
    "approval_id": "human-source-preservation-source-preservation-gemara_yerushalmi-0cea43ba30caedb7",
    "domain": "gemara_yerushalmi",
    "work": "Jerusalem Talmud Bava Kamma",
    "reference": "Jerusalem Talmud Bava Kamma 5:2:2",
    "reference_aliases": [],
    "version_title": "The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015",
    "license": "CC-BY",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Nezikin/Jerusalem%20Talmud%20Bava%20Kamma/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json",
    "attribution_url": "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI",
    "source_text_sha256": "990933a17740326f99c0681f022f70d12fa068da5264153a1577e25a0dbfd0ae",
    "source_text": "הלכה:  הַקַּדָּר שֶׁהִנִּיחַ קְּדֵירוֹתָיו כול׳. הִכְנִיס קְּדֵירוֹתָיו לַחֲצַר בַּעַל הַבַּיִת שֶׁלֹּא בִּרְשׁוּת וּבָא שׁוֹר מִמָּקוֹם אַחֵר וְשִׁבְּרָן פָּטוּר. הוּזַּק בָּהֶן פָּטוּר. הָדָא אָמְרָה. הַקֶּרֶן פְּטוּרָה בֶחָצֵר שֶׁאֵינָהּ שֶׁלִּשְׁנֵיהֶן.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-24",
      "source_text_sha256": "990933a17740326f99c0681f022f70d12fa068da5264153a1577e25a0dbfd0ae",
      "canonical_attribution_url": "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Jerusalem%20Talmud%20Bava%20Kamma%205%3A2%3A2",
          "https://he.wikisource.org/wiki/ירושלמי_בבא_קמא_ה_ב"
        ],
        "edition_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Nezikin/Jerusalem%20Talmud%20Bava%20Kamma/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json",
          "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI"
        ],
        "source_text_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Nezikin/Jerusalem%20Talmud%20Bava%20Kamma/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json",
          "https://he.wikisource.org/wiki/ירושלמי_בבא_קמא_ה_ב"
        ],
        "license_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Nezikin/Jerusalem%20Talmud%20Bava%20Kamma/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json",
          "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI"
        ],
        "attribution_checked": [
          "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI",
          "https://he.wikisource.org/wiki/ירושלמי_בבא_קמא_ה_ב"
        ]
      },
      "limitations": "הטקסט המאושר נשמר בדיוק כפי שנמצא במהדורה המאומתת ב-Sefaria API, ללא החלפה בנוסח מאתר משני. קישורי ויקיטקסט שימשו להצלבת מראה המקום ולעיון בנוסח המקביל; בין מהדורות עשויים להופיע הבדלי כתיב, ניקוד, קיצורים וסימני עריכה. במקומות שבהם דף ויקיטקסט אינו מציג את אותו נוסח מהדורה במדויק, האימות המילולי נשען על ה-API ועל פרטי המהדורה והייחוס המתועדים בתור. האישור אינו כולל פרפרזה, פירוש, פסיקה או תוכן שנוצר בידי מודל."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "gemara_yerushalmi-2722de7dd33de4e4859a",
    "approval_id": "human-source-preservation-source-preservation-gemara_yerushalmi-2722de7dd33de4e4",
    "domain": "gemara_yerushalmi",
    "work": "Jerusalem Talmud Terumot",
    "reference": "Jerusalem Talmud Terumot 11:4:3",
    "reference_aliases": [],
    "version_title": "The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015",
    "license": "CC-BY",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Zeraim/Jerusalem%20Talmud%20Terumot/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json",
    "attribution_url": "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI",
    "source_text_sha256": "98a9f5e65565272974af7c0e207229eb2d510550f96f5729df7816d9316b8dcc",
    "source_text": "וְאֵלּוּ הֵן הַחֲדָשׁוֹת כָּל זְמָן שֶׁהַבִּרְיוֹת רְגִילִים לַחֲבוֹט. רִבִּי אָחָא אָמַר עַד שְׁלֹשִׁים יוֹם.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-24",
      "source_text_sha256": "98a9f5e65565272974af7c0e207229eb2d510550f96f5729df7816d9316b8dcc",
      "canonical_attribution_url": "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Jerusalem%20Talmud%20Terumot%2011%3A4%3A3",
          "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI"
        ],
        "edition_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Zeraim/Jerusalem%20Talmud%20Terumot/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json",
          "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI"
        ],
        "source_text_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Zeraim/Jerusalem%20Talmud%20Terumot/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json",
          "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI"
        ],
        "license_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Zeraim/Jerusalem%20Talmud%20Terumot/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json",
          "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI"
        ],
        "attribution_checked": [
          "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI",
          "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI"
        ]
      },
      "limitations": "הטקסט המאושר נשמר בדיוק כפי שנמצא במהדורה המאומתת ב-Sefaria API, ללא החלפה בנוסח מאתר משני. קישורי ויקיטקסט שימשו להצלבת מראה המקום ולעיון בנוסח המקביל; בין מהדורות עשויים להופיע הבדלי כתיב, ניקוד, קיצורים וסימני עריכה. במקומות שבהם דף ויקיטקסט אינו מציג את אותו נוסח מהדורה במדויק, האימות המילולי נשען על ה-API ועל פרטי המהדורה והייחוס המתועדים בתור. האישור אינו כולל פרפרזה, פירוש, פסיקה או תוכן שנוצר בידי מודל."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "gemara_yerushalmi-6999f28370d328260dc0",
    "approval_id": "human-source-preservation-source-preservation-gemara_yerushalmi-6999f28370d32826",
    "domain": "gemara_yerushalmi",
    "work": "Jerusalem Talmud Sukkah",
    "reference": "Jerusalem Talmud Sukkah 2:7:1",
    "reference_aliases": [],
    "version_title": "The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015",
    "license": "CC-BY",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Moed/Jerusalem%20Talmud%20Sukkah/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json",
    "attribution_url": "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI",
    "source_text_sha256": "2656a731302523c313a7c4c79f27fb990d10b6fd6f2c02954a0b85d3a23e0cb7",
    "source_text": "משנה:  רַבִּי אֱלִיעֶזֶר אוֹמֵר אַרְבַּע עֶשְׂרֵה סְעוּדוֹת חַיָיב אָדָם לוֹכַל בַּסּוּכָּה אַחַת בַּיּוֹם וְאַחַת בַּלַּיְלָה. וַחֲכָמִים אוֹמְרִים אֵין לַדָּבָר קִיצְבָה חוּץ מִלֵּילֵי יוֹם טוֹב הָרִאשׁוֹן בִּלְבָד. וְעוֹד אָמַר רַבִּי אֱלִיעֶזֶר מִי שֶׁלֹּא אָכַל לֵילֵי יוֹם טוֹב הָרִאשׁוֹן מַשְׁלִים בְּלֵילֵי יוֹם טוֹב הָאַחֲרוֹן. וַחֲכָמִים אוֹמְרִים אֵין לַדָּבָר תַּשְׁלוּמִין וְעַל זֶה נֶאֱמַר מְעוּוָת לֹא יוּכַל לִתְקוֹן וְחֶסְרוֹן לֹא יוּכַל לְהִימָּנוֹת:",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-24",
      "source_text_sha256": "2656a731302523c313a7c4c79f27fb990d10b6fd6f2c02954a0b85d3a23e0cb7",
      "canonical_attribution_url": "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Jerusalem%20Talmud%20Sukkah%202%3A7%3A1",
          "https://he.wikisource.org/wiki/ירושלמי_סוכה_ב_ז"
        ],
        "edition_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Moed/Jerusalem%20Talmud%20Sukkah/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json",
          "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI"
        ],
        "source_text_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Moed/Jerusalem%20Talmud%20Sukkah/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json",
          "https://he.wikisource.org/wiki/ירושלמי_סוכה_ב_ז"
        ],
        "license_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Moed/Jerusalem%20Talmud%20Sukkah/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json",
          "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI"
        ],
        "attribution_checked": [
          "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI",
          "https://he.wikisource.org/wiki/ירושלמי_סוכה_ב_ז"
        ]
      },
      "limitations": "הטקסט המאושר נשמר בדיוק כפי שנמצא במהדורה המאומתת ב-Sefaria API, ללא החלפה בנוסח מאתר משני. קישורי ויקיטקסט שימשו להצלבת מראה המקום ולעיון בנוסח המקביל; בין מהדורות עשויים להופיע הבדלי כתיב, ניקוד, קיצורים וסימני עריכה. במקומות שבהם דף ויקיטקסט אינו מציג את אותו נוסח מהדורה במדויק, האימות המילולי נשען על ה-API ועל פרטי המהדורה והייחוס המתועדים בתור. האישור אינו כולל פרפרזה, פירוש, פסיקה או תוכן שנוצר בידי מודל."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "gemara_yerushalmi-96b8fa495c67294126ae",
    "approval_id": "human-source-preservation-source-preservation-gemara_yerushalmi-96b8fa495c672941",
    "domain": "gemara_yerushalmi",
    "work": "Jerusalem Talmud Pesachim",
    "reference": "Jerusalem Talmud Pesachim 6:1:16",
    "reference_aliases": [],
    "version_title": "The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015",
    "license": "CC-BY",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Moed/Jerusalem%20Talmud%20Pesachim/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json",
    "attribution_url": "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI",
    "source_text_sha256": "220c1000e64eb8642365cd07cd3fc60d4b473a5c6f0a60f8ff2297130a90413f",
    "source_text": "הַרְכָּבוֹ וַהֲבָאָתוֹ מִחוּץ לַתְּחוּם. לֹא אָמַר אֶלָּא חוּץ לִרוּשָׁלֵם. הָא חוּץ לָעֲזְרְה מוּתָּר מִשּׁוּם שְׁבוּת שֶׁהִתִּירוּ בַמִּקְדָּשׁ.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-24",
      "source_text_sha256": "220c1000e64eb8642365cd07cd3fc60d4b473a5c6f0a60f8ff2297130a90413f",
      "canonical_attribution_url": "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Jerusalem%20Talmud%20Pesachim%206%3A1%3A16",
          "https://he.wikisource.org/wiki/ירושלמי_פסחים_ו_א"
        ],
        "edition_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Moed/Jerusalem%20Talmud%20Pesachim/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json",
          "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI"
        ],
        "source_text_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Moed/Jerusalem%20Talmud%20Pesachim/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json",
          "https://he.wikisource.org/wiki/ירושלמי_פסחים_ו_א"
        ],
        "license_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Yerushalmi/Seder%20Moed/Jerusalem%20Talmud%20Pesachim/Hebrew/The%20Jerusalem%20Talmud%2C%20edition%20by%20Heinrich%20W.%20Guggenheimer.%20Berlin%2C%20De%20Gruyter%2C%201999-2015.json",
          "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI"
        ],
        "attribution_checked": [
          "https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI",
          "https://he.wikisource.org/wiki/ירושלמי_פסחים_ו_א"
        ]
      },
      "limitations": "הטקסט המאושר נשמר בדיוק כפי שנמצא במהדורה המאומתת ב-Sefaria API, ללא החלפה בנוסח מאתר משני. קישורי ויקיטקסט שימשו להצלבת מראה המקום ולעיון בנוסח המקביל; בין מהדורות עשויים להופיע הבדלי כתיב, ניקוד, קיצורים וסימני עריכה. במקומות שבהם דף ויקיטקסט אינו מציג את אותו נוסח מהדורה במדויק, האימות המילולי נשען על ה-API ועל פרטי המהדורה והייחוס המתועדים בתור. האישור אינו כולל פרפרזה, פירוש, פסיקה או תוכן שנוצר בידי מודל."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-01d3a81648ce5276f727",
    "approval_id": "human-source-preservation-source-preservation-rambam-01d3a81648ce5276",
    "domain": "rambam",
    "work": "Mishneh Torah, Appraisals and Devoted Property",
    "reference": "Mishneh Torah, Appraisals and Devoted Property 4:28",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Haflaah/Mishneh%20Torah%2C%20Appraisals%20and%20Devoted%20Property/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D",
    "source_text_sha256": "f8aec5f7ce202131d8510f869970fd7169280cdf4991435245cd0045a3554670",
    "source_text": "הלוקח שדה מאביו או משאר המורישין אותו והקדישה בין שהקדישה אחר מות אביו או מורישו ובין שהקדישה בחיי אביו או שאר מורישיו ואח\"כ מת אביו הרי זה כשדה אחוזה שנאמר ואם את שדה מקנתו אשר לא משדה אחוזתו שדה שאינה ראויה להיות שדה אחוזה יצאת זו שראויה לו ליורשה.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-24",
      "source_text_sha256": "f8aec5f7ce202131d8510f869970fd7169280cdf4991435245cd0045a3554670",
      "canonical_attribution_url": "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Mishneh%20Torah%2C%20Appraisals%20and%20Devoted%20Property%204%3A28",
          "https://he.wikisource.org/wiki/רמב%22ם_הלכות_ערכים_וחרמין_ד_כח"
        ],
        "edition_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Haflaah/Mishneh%20Torah%2C%20Appraisals%20and%20Devoted%20Property/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D"
        ],
        "source_text_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Haflaah/Mishneh%20Torah%2C%20Appraisals%20and%20Devoted%20Property/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/wiki/רמב%22ם_הלכות_ערכים_וחרמין_ד_כח"
        ],
        "license_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Haflaah/Mishneh%20Torah%2C%20Appraisals%20and%20Devoted%20Property/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D",
          "https://he.wikisource.org/wiki/רמב%22ם_הלכות_ערכים_וחרמין_ד_כח"
        ]
      },
      "limitations": "הטקסט המאושר נשמר בדיוק כפי שנמצא במהדורה המאומתת ב-Sefaria API, ללא החלפה בנוסח מאתר משני. קישורי ויקיטקסט שימשו להצלבת מראה המקום ולעיון בנוסח המקביל; בין מהדורות עשויים להופיע הבדלי כתיב, ניקוד, קיצורים וסימני עריכה. במקומות שבהם דף ויקיטקסט אינו מציג את אותו נוסח מהדורה במדויק, האימות המילולי נשען על ה-API ועל פרטי המהדורה והייחוס המתועדים בתור. האישור אינו כולל פרפרזה, פירוש, פסיקה או תוכן שנוצר בידי מודל."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-3b2155fcce1a08a3bf5b",
    "approval_id": "human-source-preservation-source-preservation-rambam-3b2155fcce1a08a3",
    "domain": "rambam",
    "work": "Mishneh Torah, Second Tithes and Fourth Year's Fruit",
    "reference": "Mishneh Torah, Second Tithes and Fourth Year's Fruit 7:2",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Zeraim/Mishneh%20Torah%2C%20Second%20Tithes%20and%20Fourth%20Year%27s%20Fruit/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D",
    "source_text_sha256": "8bc6a3ab3cc19b15dd751226866c1e69cd8b983ebfb88899f9d14e25443a95a9",
    "source_text": "זה חומר בלקוח בכסף מעשר מפירות מעשר עצמן ואם נטמא בולד הטומאה מדבריהם יפדו ויאכלו בירושלים.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-24",
      "source_text_sha256": "8bc6a3ab3cc19b15dd751226866c1e69cd8b983ebfb88899f9d14e25443a95a9",
      "canonical_attribution_url": "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Mishneh%20Torah%2C%20Second%20Tithes%20and%20Fourth%20Year's%20Fruit%207%3A2",
          "https://he.wikisource.org/wiki/רמב%22ם_הלכות_מעשר_שני_ונטע_רבעי_ז_ב"
        ],
        "edition_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Zeraim/Mishneh%20Torah%2C%20Second%20Tithes%20and%20Fourth%20Year%27s%20Fruit/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D"
        ],
        "source_text_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Zeraim/Mishneh%20Torah%2C%20Second%20Tithes%20and%20Fourth%20Year%27s%20Fruit/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/wiki/רמב%22ם_הלכות_מעשר_שני_ונטע_רבעי_ז_ב"
        ],
        "license_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Zeraim/Mishneh%20Torah%2C%20Second%20Tithes%20and%20Fourth%20Year%27s%20Fruit/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D",
          "https://he.wikisource.org/wiki/רמב%22ם_הלכות_מעשר_שני_ונטע_רבעי_ז_ב"
        ]
      },
      "limitations": "הטקסט המאושר נשמר בדיוק כפי שנמצא במהדורה המאומתת ב-Sefaria API, ללא החלפה בנוסח מאתר משני. קישורי ויקיטקסט שימשו להצלבת מראה המקום ולעיון בנוסח המקביל; בין מהדורות עשויים להופיע הבדלי כתיב, ניקוד, קיצורים וסימני עריכה. במקומות שבהם דף ויקיטקסט אינו מציג את אותו נוסח מהדורה במדויק, האימות המילולי נשען על ה-API ועל פרטי המהדורה והייחוס המתועדים בתור. האישור אינו כולל פרפרזה, פירוש, פסיקה או תוכן שנוצר בידי מודל."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-cbd2cd997cb2aad9034c",
    "approval_id": "human-source-preservation-source-preservation-rambam-cbd2cd997cb2aad9",
    "domain": "rambam",
    "work": "Mishneh Torah, Sales",
    "reference": "Mishneh Torah, Sales 19:1",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Kinyan/Mishneh%20Torah%2C%20Sales/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D",
    "source_text_sha256": "60e779092e74205ce25e1bf6d5cd04127c8085287d2832e78c72ff52db530262",
    "source_text": "אסור למוכר למכור לחבירו קרקע או מטלטלין שיש בה עסיקין ויש בה דין עד שיודיעו שאע\"פ שהאחריות עליו אין אדם רוצה שיתן מעותיו ויורד לדין ויהיה נתבע מאחרים.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-24",
      "source_text_sha256": "60e779092e74205ce25e1bf6d5cd04127c8085287d2832e78c72ff52db530262",
      "canonical_attribution_url": "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Mishneh%20Torah%2C%20Sales%2019%3A1",
          "https://he.wikisource.org/wiki/רמב%22ם_הלכות_מכירה_יט_א"
        ],
        "edition_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Kinyan/Mishneh%20Torah%2C%20Sales/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D"
        ],
        "source_text_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Kinyan/Mishneh%20Torah%2C%20Sales/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/wiki/רמב%22ם_הלכות_מכירה_יט_א"
        ],
        "license_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Kinyan/Mishneh%20Torah%2C%20Sales/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D",
          "https://he.wikisource.org/wiki/רמב%22ם_הלכות_מכירה_יט_א"
        ]
      },
      "limitations": "הטקסט המאושר נשמר בדיוק כפי שנמצא במהדורה המאומתת ב-Sefaria API, ללא החלפה בנוסח מאתר משני. קישורי ויקיטקסט שימשו להצלבת מראה המקום ולעיון בנוסח המקביל; בין מהדורות עשויים להופיע הבדלי כתיב, ניקוד, קיצורים וסימני עריכה. במקומות שבהם דף ויקיטקסט אינו מציג את אותו נוסח מהדורה במדויק, האימות המילולי נשען על ה-API ועל פרטי המהדורה והייחוס המתועדים בתור. האישור אינו כולל פרפרזה, פירוש, פסיקה או תוכן שנוצר בידי מודל."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-e26d206d4963e10b2a84",
    "approval_id": "human-source-preservation-source-preservation-rambam-e26d206d4963e10b",
    "domain": "rambam",
    "work": "Mishneh Torah, One Who Injures a Person or Property",
    "reference": "Mishneh Torah, One Who Injures a Person or Property 3:11",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Nezikim/Mishneh%20Torah%2C%20One%20Who%20Injures%20a%20Person%20or%20Property/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D",
    "source_text_sha256": "1cff7de0fa97510d125926ac2effdb29baca6081a46461289e10c214b109e243",
    "source_text": "במה דברים אמורים במכובד אבל אדם שהוא מבוזה ואינו מקפיד בכל אלו הדברים וכיוצא בהן אינו נוטל אלא לפי מה שראוי לו וכמו שיראו הדיינים שהוא ראוי [י] ליטול. לפי שיש בני אדם כעורין שאין מקפידין על בושתם וכל היום מבזים עצמן בכל מיני ביזוי דרך שחוק וקלות ראש או כדי ליטול פרוטה אחת מן הלצים המשחקים עמהם.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-24",
      "source_text_sha256": "1cff7de0fa97510d125926ac2effdb29baca6081a46461289e10c214b109e243",
      "canonical_attribution_url": "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Mishneh%20Torah%2C%20One%20Who%20Injures%20a%20Person%20or%20Property%203%3A11",
          "https://he.wikisource.org/wiki/רמב%22ם_הלכות_חובל_ומזיק_ג_יא"
        ],
        "edition_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Nezikim/Mishneh%20Torah%2C%20One%20Who%20Injures%20a%20Person%20or%20Property/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D"
        ],
        "source_text_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Nezikim/Mishneh%20Torah%2C%20One%20Who%20Injures%20a%20Person%20or%20Property/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/wiki/רמב%22ם_הלכות_חובל_ומזיק_ג_יא"
        ],
        "license_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Halakhah/Mishneh%20Torah/Sefer%20Nezikim/Mishneh%20Torah%2C%20One%20Who%20Injures%20a%20Person%20or%20Property/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/wiki/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%9C%D7%A8%D7%9E%D7%91%22%D7%9D",
          "https://he.wikisource.org/wiki/רמב%22ם_הלכות_חובל_ומזיק_ג_יא"
        ]
      },
      "limitations": "הטקסט המאושר נשמר בדיוק כפי שנמצא במהדורה המאומתת ב-Sefaria API, ללא החלפה בנוסח מאתר משני. קישורי ויקיטקסט שימשו להצלבת מראה המקום ולעיון בנוסח המקביל; בין מהדורות עשויים להופיע הבדלי כתיב, ניקוד, קיצורים וסימני עריכה. במקומות שבהם דף ויקיטקסט אינו מציג את אותו נוסח מהדורה במדויק, האימות המילולי נשען על ה-API ועל פרטי המהדורה והייחוס המתועדים בתור. האישור אינו כולל פרפרזה, פירוש, פסיקה או תוכן שנוצר בידי מודל."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "tanakh-75c8b23f534463c7b0c9",
    "approval_id": "human-source-preservation-source-preservation-tanakh-75c8b23f534463c7",
    "domain": "tanakh",
    "work": "Ezekiel",
    "reference": "Ezekiel 27:11",
    "reference_aliases": [],
    "version_title": "Miqra according to the Masorah",
    "license": "CC-BY-SA",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Tanakh/Prophets/Ezekiel/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
    "attribution_url": "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94",
    "source_text_sha256": "f4aef05aa831b516e1a651b4b26d05e32fec9dd881435fd0545167ee456d3dc7",
    "source_text": "בְּנֵ֧י אַרְוַ֣ד וְחֵילֵ֗ךְ עַל־חוֹמוֹתַ֙יִךְ֙ סָבִ֔יב וְגַ֨מָּדִ֔ים בְּמִגְדְּלוֹתַ֖יִךְ הָי֑וּ שִׁלְטֵיהֶ֞ם תִּלּ֤וּ עַל־חוֹמוֹתַ֙יִךְ֙ סָבִ֔יב הֵ֖מָּה כָּלְל֥וּ יׇפְיֵֽךְ׃",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-24",
      "source_text_sha256": "f4aef05aa831b516e1a651b4b26d05e32fec9dd881435fd0545167ee456d3dc7",
      "canonical_attribution_url": "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Ezekiel%2027%3A11",
          "https://he.wikisource.org/wiki/מ%22ג_יחזקאל_כז_יא"
        ],
        "edition_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Tanakh/Prophets/Ezekiel/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
          "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94"
        ],
        "source_text_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Tanakh/Prophets/Ezekiel/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
          "https://he.wikisource.org/wiki/מ%22ג_יחזקאל_כז_יא"
        ],
        "license_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Tanakh/Prophets/Ezekiel/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
          "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94",
          "https://he.wikisource.org/wiki/מ%22ג_יחזקאל_כז_יא"
        ]
      },
      "limitations": "הטקסט המאושר נשמר בדיוק כפי שנמצא במהדורה המאומתת ב-Sefaria API, ללא החלפה בנוסח מאתר משני. קישורי ויקיטקסט שימשו להצלבת מראה המקום ולעיון בנוסח המקביל; בין מהדורות עשויים להופיע הבדלי כתיב, ניקוד, קיצורים וסימני עריכה. במקומות שבהם דף ויקיטקסט אינו מציג את אותו נוסח מהדורה במדויק, האימות המילולי נשען על ה-API ועל פרטי המהדורה והייחוס המתועדים בתור. האישור אינו כולל פרפרזה, פירוש, פסיקה או תוכן שנוצר בידי מודל."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "tanakh-93f55d26fbecc1ba3654",
    "approval_id": "human-source-preservation-source-preservation-tanakh-93f55d26fbecc1ba",
    "domain": "tanakh",
    "work": "Jeremiah",
    "reference": "Jeremiah 38:10",
    "reference_aliases": [],
    "version_title": "Miqra according to the Masorah",
    "license": "CC-BY-SA",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Tanakh/Prophets/Jeremiah/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
    "attribution_url": "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94",
    "source_text_sha256": "0ed576fa8a922cf82f694dfe493862a5b020628a2b1cf1ac62523b3c4e114030",
    "source_text": "וַיְצַוֶּ֣ה הַמֶּ֔לֶךְ אֵ֛ת עֶבֶד־מֶ֥לֶךְ הַכּוּשִׁ֖י לֵאמֹ֑ר קַ֣ח בְּיָדְךָ֤ מִזֶּה֙ שְׁלֹשִׁ֣ים אֲנָשִׁ֔ים וְֽהַעֲלִ֜יתָ אֶֽת־יִרְמְיָ֧הוּ הַנָּבִ֛יא מִן־הַבּ֖וֹר בְּטֶ֥רֶם יָמֽוּת׃",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-24",
      "source_text_sha256": "0ed576fa8a922cf82f694dfe493862a5b020628a2b1cf1ac62523b3c4e114030",
      "canonical_attribution_url": "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Jeremiah%2038%3A10",
          "https://he.wikisource.org/wiki/מ%22ג_ירמיהו_לח_י"
        ],
        "edition_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Tanakh/Prophets/Jeremiah/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
          "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94"
        ],
        "source_text_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Tanakh/Prophets/Jeremiah/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
          "https://he.wikisource.org/wiki/מ%22ג_ירמיהו_לח_י"
        ],
        "license_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Tanakh/Prophets/Jeremiah/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
          "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94",
          "https://he.wikisource.org/wiki/מ%22ג_ירמיהו_לח_י"
        ]
      },
      "limitations": "הטקסט המאושר נשמר בדיוק כפי שנמצא במהדורה המאומתת ב-Sefaria API, ללא החלפה בנוסח מאתר משני. קישורי ויקיטקסט שימשו להצלבת מראה המקום ולעיון בנוסח המקביל; בין מהדורות עשויים להופיע הבדלי כתיב, ניקוד, קיצורים וסימני עריכה. במקומות שבהם דף ויקיטקסט אינו מציג את אותו נוסח מהדורה במדויק, האימות המילולי נשען על ה-API ועל פרטי המהדורה והייחוס המתועדים בתור. האישור אינו כולל פרפרזה, פירוש, פסיקה או תוכן שנוצר בידי מודל."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "tanakh-d898ea63697883bb01a8",
    "approval_id": "human-source-preservation-source-preservation-tanakh-d898ea63697883bb",
    "domain": "tanakh",
    "work": "Genesis",
    "reference": "Genesis 31:39",
    "reference_aliases": [],
    "version_title": "Miqra according to the Masorah",
    "license": "CC-BY-SA",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Tanakh/Torah/Genesis/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
    "attribution_url": "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94",
    "source_text_sha256": "158c63c167d742e8d63b2cc7b94439c8e9c3a49e3d83e8853d7cbbc5eba5ec13",
    "source_text": "טְרֵפָה֙ לֹא־הֵבֵ֣אתִי אֵלֶ֔יךָ אָנֹכִ֣י אֲחַטֶּ֔נָּה מִיָּדִ֖י תְּבַקְשֶׁ֑נָּה גְּנֻֽבְתִ֣י י֔וֹם וּגְנֻֽבְתִ֖י לָֽיְלָה׃",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-23",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-23",
      "source_text_sha256": "158c63c167d742e8d63b2cc7b94439c8e9c3a49e3d83e8853d7cbbc5eba5ec13",
      "canonical_attribution_url": "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Genesis%2031%3A39",
          "https://github.com/kerenliron123-collab/GemachStationBuild/blob/torah-lab-stage-c/lab/sentence_learning/source_reference_validation_report.json"
        ],
        "edition_checked": [
          "https://www.sefaria.org/api/v3/texts/Genesis%2031%3A39?version=hebrew%7CMiqra+according+to+the+Masorah&return_format=text_only&fill_in_missing_segments=0",
          "https://he.wikisource.org/wiki/מקרא_על_פי_המסורה"
        ],
        "source_text_checked": [
          "https://www.sefaria.org/Genesis.31",
          "https://github.com/kerenliron123-collab/GemachStationBuild/blob/torah-lab-stage-c/lab/sentence_learning/source_reference_validation_report.json"
        ],
        "license_checked": [
          "https://he.wikisource.org/wiki/ויקיטקסט:מבוא_למקרא_על_פי_המסורה/פרק_א",
          "https://creativecommons.org/licenses/by-sa/4.0/"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/wiki/משתמש:Dovi/מקרא_על_פי_המסורה",
          "https://he.wikisource.org/wiki/מקרא_על_פי_המסורה",
          "https://he.wikisource.org/w/index.php?action=info&title=מקרא_על_פי_המסורה",
          "https://he.wikisource.org/w/index.php?title=מקרא_על_פי_המסורה&action=history"
        ]
      },
      "limitations": "הביקורת בוצעה בידי העוזר ולא בידי המשתמש. נוסח המקור הושווה מול Sefaria Texts v3 לאחר נרמול NFC ורווחים בלבד, ותצוגת Genesis 31 בספריא מציגה נוסח זהה. כתובת המשתמש הישנה בוויקיטקסט נפתרה באמצעות MediaWiki לכתובת הקנונית, וזו תואמת לשדה versionSource שהוחזר מ־Sefaria. דף המידע מציין את Dovi כיוצר הדף; דף המהדורה ומבואו מציינים CC BY-SA 4.0. השימור מוגבל להעתק מילולי מדויק בלבד; לא אושרו פרפרזה, פירוש או שינוי נוסח."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "tanakh-f0dc58c811cecc5be9c1",
    "approval_id": "human-source-preservation-source-preservation-tanakh-f0dc58c811cecc5b",
    "domain": "tanakh",
    "work": "Isaiah",
    "reference": "Isaiah 11:14",
    "reference_aliases": [],
    "version_title": "Miqra according to the Masorah",
    "license": "CC-BY-SA",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Tanakh/Prophets/Isaiah/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
    "attribution_url": "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94",
    "source_text_sha256": "b45519fee705f43140925df329a145a33180332a8090991f124c8fb2c7d7ca5c",
    "source_text": "וְעָפ֨וּ בְכָתֵ֤ף פְּלִשְׁתִּים֙ יָ֔מָּה יַחְדָּ֖ו יָבֹ֣זּוּ אֶת־בְּנֵי־קֶ֑דֶם אֱד֤וֹם וּמוֹאָב֙ מִשְׁל֣וֹחַ יָדָ֔ם וּבְנֵ֥י עַמּ֖וֹן מִשְׁמַעְתָּֽם׃",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-24",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-24",
      "source_text_sha256": "b45519fee705f43140925df329a145a33180332a8090991f124c8fb2c7d7ca5c",
      "canonical_attribution_url": "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Isaiah%2011%3A14",
          "https://he.wikisource.org/wiki/מ%22ג_ישעיהו_יא_יד"
        ],
        "edition_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Tanakh/Prophets/Isaiah/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
          "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94"
        ],
        "source_text_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Tanakh/Prophets/Isaiah/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
          "https://he.wikisource.org/wiki/מ%22ג_ישעיהו_יא_יד"
        ],
        "license_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Tanakh/Prophets/Isaiah/Hebrew/Miqra%20according%20to%20the%20Masorah.json",
          "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/wiki/%D7%9E%D7%A7%D7%A8%D7%90_%D7%A2%D7%9C_%D7%A4%D7%99_%D7%94%D7%9E%D7%A1%D7%95%D7%A8%D7%94",
          "https://he.wikisource.org/wiki/מ%22ג_ישעיהו_יא_יד"
        ]
      },
      "limitations": "הטקסט המאושר נשמר בדיוק כפי שנמצא במהדורה המאומתת ב-Sefaria API, ללא החלפה בנוסח מאתר משני. קישורי ויקיטקסט שימשו להצלבת מראה המקום ולעיון בנוסח המקביל; בין מהדורות עשויים להופיע הבדלי כתיב, ניקוד, קיצורים וסימני עריכה. במקומות שבהם דף ויקיטקסט אינו מציג את אותו נוסח מהדורה במדויק, האימות המילולי נשען על ה-API ועל פרטי המהדורה והייחוס המתועדים בתור. האישור אינו כולל פרפרזה, פירוש, פסיקה או תוכן שנוצר בידי מודל."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly approved all 19 requests in this chat on 2026-12-29. Approval is limited to exact-source read-only retrieval. No paraphrase, rewriting, SFT, LoRA, training, model-weight update, or private blind-holdout use is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "gemara_bavli-86c745d083600e77c26b",
    "approval_id": "human-source-preservation-source-preservation-gemara_bavli-86c745d083600e77",
    "domain": "gemara_bavli",
    "work": "Bava Metzia",
    "reference": "Bava Metzia 27a:1",
    "reference_aliases": [
      "בבא מציעא כ״ז ע״א:א׳"
    ],
    "version_title": "Wikisource Talmud Bavli",
    "license": "CC-BY-SA",
    "source_url": "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Nezikin/Bava%20Metzia/Hebrew/Wikisource%20Talmud%20Bavli.json",
    "attribution_url": "https://he.wikisource.org/wiki/תלמוד_בבלי",
    "source_text_sha256": "86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766",
    "source_text": "בלוקח מן התגר אבל בלוקח מבעל הבית חייב להחזיר וכן תני תנא קמיה דרב נחמן ל\"ש אלא בלוקח מן התגר אבל בלוקח מבעל הבית חייב להחזיר",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-29",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-29",
      "source_text_sha256": "86c745d083600e77c26bfcf4934a7e9d2b37452ec1b31c2a0c7e50f87d1d4766",
      "canonical_attribution_url": "https://he.wikisource.org/wiki/תלמוד_בבלי",
      "evidence_by_check": {
        "reference_checked": [
          "https://www.sefaria.org/api/ref/Bava%20Metzia%2027a.1"
        ],
        "edition_checked": [
          "https://huggingface.co/Sefaria/database_export/blob/bcae86630cee5a81feb9126d7e60142468188465/json/Talmud/Bavli/Seder%20Nezikin/Bava%20Metzia/Hebrew/Wikisource%20Talmud%20Bavli.json"
        ],
        "source_text_checked": [
          "https://huggingface.co/Sefaria/database_export/blob/bcae86630cee5a81feb9126d7e60142468188465/json/Talmud/Bavli/Seder%20Nezikin/Bava%20Metzia/Hebrew/Wikisource%20Talmud%20Bavli.json"
        ],
        "license_checked": [
          "https://storage.googleapis.com/sefaria-export/json/Talmud/Bavli/Seder%20Nezikin/Bava%20Metzia/Hebrew/Wikisource%20Talmud%20Bavli.json"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/wiki/תלמוד_בבלי"
        ]
      },
      "limitations": "The exact segment is preserved from the locked Sefaria export revision. It occurs in the current Train split and a short phrase overlaps a public Blind question; it is not eligible as a private blind holdout. This runtime permission allows only exact read-only retrieval, not evaluation or model output."
    },
    "runtime_retrieval_allowed": true,
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-29",
    "runtime_retrieval_approval_evidence": "The user explicitly instructed “תתעדכן ובצע” in direct response to the pending, source-specific read-only runtime retrieval request for Bava Metzia 27a:1. This approval applies only to exact, read-only source retrieval for this source. It does not authorize Blind evaluation, inference-generated candidates, paraphrase, rewriting, SFT, LoRA, training, or model-weight updates.",
    "sft_training_excluded_by_user": false,
    "public_test_overlap": true,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-a0d544e383d1e2b6",
    "approval_id": "human-source-preservation-source-preservation-rambam-a0d544e383d1e2b6",
    "domain": "rambam",
    "work": "Mishneh Torah, Foundations of the Torah",
    "reference": "Mishneh Torah, Foundations of the Torah 1:1",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
    "source_text_sha256": "a0d544e383d1e2b6e274bcbdcac5dd8a6d66faa969a313f9d0022474f7a01316",
    "source_text": "יסוד היסודות ועמוד החכמות לידע שיש שם מצוי ראשון והוא ממציא כל נמצא וכל הנמצאים משמים וארץ ומה שביניהם לא נמצאו אלא מאמתת המצאו.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-30",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-30",
      "source_text_sha256": "a0d544e383d1e2b6e274bcbdcac5dd8a6d66faa969a313f9d0022474f7a01316",
      "canonical_attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
      "evidence_by_check": {
        "reference_checked": [
          "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/16&oldid=2863152"
        ],
        "edition_checked": [
          "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/16&oldid=2863152"
        ],
        "source_text_checked": [
          "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/16&oldid=2863152",
          "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf"
        ],
        "license_checked": [
          "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://creativecommons.org/licenses/by-sa/4.0/",
          "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/16&oldid=2863152"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
          "https://creativecommons.org/licenses/by-sa/4.0/",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/16&oldid=2863152"
        ]
      },
      "limitations": "The exact segment is recorded from the pinned Sefaria export and visually compared with the proofread Wikisource print-scan page. The corresponding electronic chapter page remains marked unreviewed. Commons notes that the missing first-volume material is supplied from a later mechanical reprint scan; these pages are not represented as a direct scan of an original 1900 impression."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "The user explicitly approved on 2026-12-31 the exact-source read-only retrieval permission for this one passage, solely to run its baseline/memory paired diagnostic and use it in the separately authorized private blind evaluation. No paraphrase, rewrite, SFT, LoRA, training, GPU training, or model-weight update is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": true,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-43e36d5e6f303e1f",
    "approval_id": "human-source-preservation-source-preservation-rambam-43e36d5e6f303e1f",
    "domain": "rambam",
    "work": "Mishneh Torah, Foundations of the Torah",
    "reference": "Mishneh Torah, Foundations of the Torah 1:2",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
    "source_text_sha256": "43e36d5e6f303e1f77175101c4013fecb6ff41543c71c8d4d8b2907d71b33339",
    "source_text": "ואם יעלה על הדעת שהוא אינו מצוי אין דבר אחר יכול להמצאות.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-30",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-30",
      "source_text_sha256": "43e36d5e6f303e1f77175101c4013fecb6ff41543c71c8d4d8b2907d71b33339",
      "canonical_attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
      "evidence_by_check": {
        "reference_checked": [
          "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374"
        ],
        "edition_checked": [
          "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374"
        ],
        "source_text_checked": [
          "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374",
          "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf"
        ],
        "license_checked": [
          "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://creativecommons.org/licenses/by-sa/4.0/",
          "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
          "https://creativecommons.org/licenses/by-sa/4.0/",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374"
        ]
      },
      "limitations": "The exact segment is recorded from the pinned Sefaria export and visually compared with the proofread Wikisource print-scan page. The corresponding electronic chapter page remains marked unreviewed. Commons notes that the missing first-volume material is supplied from a later mechanical reprint scan; these pages are not represented as a direct scan of an original 1900 impression."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "The user explicitly approved on 2026-12-31 the exact-source read-only retrieval permission for this one passage, solely to run its baseline/memory paired diagnostic and use it in the separately authorized private blind evaluation. No paraphrase, rewrite, SFT, LoRA, training, GPU training, or model-weight update is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": true,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-083293f8be904467",
    "approval_id": "human-source-preservation-source-preservation-rambam-083293f8be904467",
    "domain": "rambam",
    "work": "Mishneh Torah, Foundations of the Torah",
    "reference": "Mishneh Torah, Foundations of the Torah 1:3",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
    "source_text_sha256": "083293f8be9044671cd285b3f49e0feedd51a93ee00c43eae1de00be74f8a91a",
    "source_text": "ואם יעלה על הדעת שאין כל הנמצאים מלבדו מצויים הוא לבדו יהיה מצוי ולא יבטל הוא לבטולם שכל הנמצאים צריכין לו והוא ברוך הוא אינו צריך להם ולא לאחד מהם לפיכך אין אמתתו כאמתת אחד מהם.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-30",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-30",
      "source_text_sha256": "083293f8be9044671cd285b3f49e0feedd51a93ee00c43eae1de00be74f8a91a",
      "canonical_attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
      "evidence_by_check": {
        "reference_checked": [
          "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374"
        ],
        "edition_checked": [
          "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374"
        ],
        "source_text_checked": [
          "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374",
          "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf"
        ],
        "license_checked": [
          "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://creativecommons.org/licenses/by-sa/4.0/",
          "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
          "https://creativecommons.org/licenses/by-sa/4.0/",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374"
        ]
      },
      "limitations": "The exact segment is recorded from the pinned Sefaria export and visually compared with the proofread Wikisource print-scan page. The corresponding electronic chapter page remains marked unreviewed. Commons notes that the missing first-volume material is supplied from a later mechanical reprint scan; these pages are not represented as a direct scan of an original 1900 impression."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "The user explicitly approved on 2026-12-31 the exact-source read-only retrieval permission for this one passage, solely to run its baseline/memory paired diagnostic and use it in the separately authorized private blind evaluation. No paraphrase, rewrite, SFT, LoRA, training, GPU training, or model-weight update is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": true,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-6fb399c862a6ae40",
    "approval_id": "human-source-preservation-source-preservation-rambam-6fb399c862a6ae40",
    "domain": "rambam",
    "work": "Mishneh Torah, Foundations of the Torah",
    "reference": "Mishneh Torah, Foundations of the Torah 1:4",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
    "source_text_sha256": "6fb399c862a6ae402b05801d1bff7fb1e75273c4121af10c10890686f2da890b",
    "source_text": "הוא שהנביא אומר וה' אלהים אמת הוא לבדו האמת ואין לאחר אמת כאמתתו והוא שהתורה אומרת אין עוד מלבדו כלומר אין שם מצוי אמת מלבדו כמותו.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-30",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-30",
      "source_text_sha256": "6fb399c862a6ae402b05801d1bff7fb1e75273c4121af10c10890686f2da890b",
      "canonical_attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
      "evidence_by_check": {
        "reference_checked": [
          "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374"
        ],
        "edition_checked": [
          "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374"
        ],
        "source_text_checked": [
          "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374",
          "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf"
        ],
        "license_checked": [
          "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://creativecommons.org/licenses/by-sa/4.0/",
          "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
          "https://creativecommons.org/licenses/by-sa/4.0/",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374"
        ]
      },
      "limitations": "The exact segment is recorded from the pinned Sefaria export and visually compared with the proofread Wikisource print-scan page. The corresponding electronic chapter page remains marked unreviewed. Commons notes that the missing first-volume material is supplied from a later mechanical reprint scan; these pages are not represented as a direct scan of an original 1900 impression."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "The user explicitly approved on 2026-12-31 the exact-source read-only retrieval permission for this one passage, solely to run its baseline/memory paired diagnostic and use it in the separately authorized private blind evaluation. No paraphrase, rewrite, SFT, LoRA, training, GPU training, or model-weight update is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": true,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-fa9192b3ab190f5f",
    "approval_id": "human-source-preservation-source-preservation-rambam-fa9192b3ab190f5f",
    "domain": "rambam",
    "work": "Mishneh Torah, Foundations of the Torah",
    "reference": "Mishneh Torah, Foundations of the Torah 1:5",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
    "source_text_sha256": "fa9192b3ab190f5f2dcee28823a195483bee458ec413764319c8435994643618",
    "source_text": "המצוי הזה הוא אלהי העולם אדון כל הארץ והוא המנהיג הגלגל בכח שאין לו קץ ותכלית בכח שאין לו הפסק שהגלגל סובב תמיד ואי אפשר שיסוב בלא מסבב והוא ברוך הוא המסבב אותו בלא יד ובלא גוף.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-30",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "source_verification_provenance": {
      "reviewer_type": "assistant_independent_source_audit",
      "reviewer_id": "GPT-6",
      "checked_at": "2026-12-30",
      "source_text_sha256": "fa9192b3ab190f5f2dcee28823a195483bee458ec413764319c8435994643618",
      "canonical_attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
      "evidence_by_check": {
        "reference_checked": [
          "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374"
        ],
        "edition_checked": [
          "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374"
        ],
        "source_text_checked": [
          "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374",
          "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf"
        ],
        "license_checked": [
          "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Foundations%20of%20the%20Torah/Hebrew/Wikisource%20Mishneh%20Torah.json",
          "https://creativecommons.org/licenses/by-sa/4.0/",
          "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374"
        ],
        "attribution_checked": [
          "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%99%D7%A1%D7%95%D7%93%D7%99_%D7%94%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=2984728",
          "https://creativecommons.org/licenses/by-sa/4.0/",
          "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/17&oldid=2867374"
        ]
      },
      "limitations": "The exact segment is recorded from the pinned Sefaria export and visually compared with the proofread Wikisource print-scan page. The corresponding electronic chapter page remains marked unreviewed. Commons notes that the missing first-volume material is supplied from a later mechanical reprint scan; these pages are not represented as a direct scan of an original 1900 impression."
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "The user explicitly approved on 2026-12-31 the exact-source read-only retrieval permission for this one passage, solely to run its baseline/memory paired diagnostic and use it in the separately authorized private blind evaluation. No paraphrase, rewrite, SFT, LoRA, training, GPU training, or model-weight update is authorized.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": true,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-77f5453bbd23cdbb",
    "approval_id": "human-source-preservation-review-rambam-rambam-blind-candidate-77f5453bbd23cdbb",
    "domain": "rambam",
    "work": "Mishneh Torah, Torah Study",
    "reference": "Mishneh Torah, Torah Study 1:1",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Torah%20Study/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=557055",
    "source_text_sha256": "77f5453bbd23cdbb6ffdd872ba6100776111f7d843e3fe659f5bd119dbf02891",
    "source_text": "נשים ועבדים וקטנים פטורים מתלמוד תורה אבל קטן אביו חייב ללמדו תורה שנאמר ולמדתם אותם את בניכם לדבר בם ואין האשה חייבת ללמד את בנה שכל החייב ללמוד חייב ללמד.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-31",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "User explicitly approved exact-source read-only retrieval for this specific source on 2026-12-31. This permission is separate from private blind evaluation and model inference.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false,
    "source_authority_review_status": "pending_unreviewed_source_page",
    "print_scan_verification_status": "verified",
    "primary_print_scan_authority_status": "verified",
    "primary_print_scan_evidence": {
      "status": "verified",
      "source_file": "משנה תורה דפוס ווארשא-ווילנא כרך ראשון 1.pdf",
      "source_file_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
      "source_file_catalog_date": 1900,
      "source_file_commons_license": "Public Domain",
      "source_file_rights_evidence_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
      "bibliography_caveat": "Commons states that the missing first-volume content in this file is supplied from a later mechanical reprint scan of the Warsaw-Vilna edition; this is not represented as a direct scan of the original 1900 impression.",
      "scan_page_index": 50,
      "scan_page_url": "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/50&oldid=2819085",
      "scan_page_oldid": "2819085",
      "wikisource_scan_page_status": "not_proofread",
      "comparison_method": "Exact segment visually compared with the scan image; Wikisource scan-page transcription remains unproofread, so no formal proofreading claim is made.",
      "scan_image_visually_compared": true,
      "transcription_license": "CC BY-SA 4.0",
      "transcription_license_evidence_url": "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/50&oldid=2819085",
      "attribution_required": true,
      "image_access_review": {
        "checked_at": "2026-12-30",
        "direct_image_reopened": true,
        "scan_page_index": 50,
        "scan_page_oldid": "2819085",
        "source_page_url": "https://en.wikisource.org/wiki/Page:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/50",
        "pinned_text_page_url": "https://he.wikisource.org/w/index.php?title=רמב%22ם_הלכות_תלמוד_תורה_א&oldid=557055",
        "source_text_section": "דפוס",
        "visible_heading": "הלכות תלמוד תורה",
        "visible_chapter_heading": "פרק ראשון",
        "visible_candidate_location": "תחילת הפרק והלכה א׳",
        "page_transcription_status": "not_proofread",
        "source_page_review_status": "unreviewed",
        "verification_scope": "Direct visual confirmation of scanned page identity, heading and halakhah location only; not formal proofreading and not a new character-level hash verification."
      }
    },
    "limitations": "Read-only source retrieval is active. Print-page source authority remains pending; this record does not authorize inference, blind evaluation or training."
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-b0963318b0f0d4ba",
    "approval_id": "human-source-preservation-review-rambam-rambam-blind-candidate-b0963318b0f0d4ba",
    "domain": "rambam",
    "work": "Mishneh Torah, Torah Study",
    "reference": "Mishneh Torah, Torah Study 1:3",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Torah%20Study/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=557055",
    "source_text_sha256": "b0963318b0f0d4ba38781103f3d8e8f6287147ac81e4238cc8a70852e9824f91",
    "source_text": "וחייב לשכור מלמד לבנו ללמדו ואינו חייב ללמד בן חבירו אלא בחנם מי שלא למדו אביו חייב ללמד את עצמו כשיכיר שנאמר ולמדתם אותם ושמרתם לעשותם וכן אתה מוצא בכל מקום שהתלמוד קודם למעשה מפני שהתלמוד מביא לידי מעשה ואין המעשה מביא לידי תלמוד.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-31",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "User explicitly approved exact-source read-only retrieval for this specific source on 2026-12-31. This permission is separate from private blind evaluation and model inference.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false,
    "source_authority_review_status": "pending_unreviewed_source_page",
    "print_scan_verification_status": "verified",
    "primary_print_scan_authority_status": "verified",
    "primary_print_scan_evidence": {
      "status": "verified",
      "source_file": "משנה תורה דפוס ווארשא-ווילנא כרך ראשון 1.pdf",
      "source_file_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
      "source_file_catalog_date": 1900,
      "source_file_commons_license": "Public Domain",
      "source_file_rights_evidence_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
      "bibliography_caveat": "Commons states that the missing first-volume content in this file is supplied from a later mechanical reprint scan of the Warsaw-Vilna edition; this is not represented as a direct scan of the original 1900 impression.",
      "scan_page_index": 51,
      "scan_page_url": "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/51&oldid=2819089",
      "scan_page_oldid": "2819089",
      "wikisource_scan_page_status": "not_proofread",
      "comparison_method": "Exact segment visually compared with the scan image; Wikisource scan-page transcription remains unproofread, so no formal proofreading claim is made.",
      "scan_image_visually_compared": true,
      "transcription_license": "CC BY-SA 4.0",
      "transcription_license_evidence_url": "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/51&oldid=2819089",
      "attribution_required": true,
      "latest_direct_image_access_attempt": {
        "checked_at": "2026-12-30",
        "direct_image_reopened": false,
        "attempted_source_page_url": "https://en.wikisource.org/wiki/Page:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/51",
        "attempt_result": "The next-page target returned a redlink/inaccessible page in the current review.",
        "existing_prior_visual_comparison_record_preserved": true,
        "page_transcription_status": "not_proofread"
      }
    },
    "limitations": "Read-only source retrieval is active. Print-page source authority remains pending; this record does not authorize inference, blind evaluation or training."
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-152614424a12b51c",
    "approval_id": "human-source-preservation-review-rambam-rambam-blind-candidate-152614424a12b51c",
    "domain": "rambam",
    "work": "Mishneh Torah, Torah Study",
    "reference": "Mishneh Torah, Torah Study 1:4",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Torah%20Study/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=557055",
    "source_text_sha256": "152614424a12b51ce5f136ba375424639e83128537ce9ee9eefd30066e08024c",
    "source_text": "היה הוא רוצה ללמוד תורה ויש לו בן ללמוד תורה הוא קודם לבנו ואם היה בנו נבון ומשכיל להבין מה שילמוד יותר ממנו בנו קודם ואף על פי שבנו קודם לא יבטל הוא שכשם שמצוה עליו ללמד את בנו כך הוא מצווה ללמד עצמו.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-31",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "User explicitly approved exact-source read-only retrieval for this specific source on 2026-12-31. This permission is separate from private blind evaluation and model inference.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false,
    "source_authority_review_status": "pending_unreviewed_source_page",
    "print_scan_verification_status": "verified",
    "primary_print_scan_authority_status": "verified",
    "primary_print_scan_evidence": {
      "status": "verified",
      "source_file": "משנה תורה דפוס ווארשא-ווילנא כרך ראשון 1.pdf",
      "source_file_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
      "source_file_catalog_date": 1900,
      "source_file_commons_license": "Public Domain",
      "source_file_rights_evidence_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
      "bibliography_caveat": "Commons states that the missing first-volume content in this file is supplied from a later mechanical reprint scan of the Warsaw-Vilna edition; this is not represented as a direct scan of the original 1900 impression.",
      "scan_page_index": 51,
      "scan_page_url": "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/51&oldid=2819089",
      "scan_page_oldid": "2819089",
      "wikisource_scan_page_status": "not_proofread",
      "comparison_method": "Exact segment visually compared with the scan image; Wikisource scan-page transcription remains unproofread, so no formal proofreading claim is made.",
      "scan_image_visually_compared": true,
      "transcription_license": "CC BY-SA 4.0",
      "transcription_license_evidence_url": "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/51&oldid=2819089",
      "attribution_required": true,
      "latest_direct_image_access_attempt": {
        "checked_at": "2026-12-30",
        "direct_image_reopened": false,
        "attempted_source_page_url": "https://en.wikisource.org/wiki/Page:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/51",
        "attempt_result": "The next-page target returned a redlink/inaccessible page in the current review.",
        "existing_prior_visual_comparison_record_preserved": true,
        "page_transcription_status": "not_proofread"
      }
    },
    "limitations": "Read-only source retrieval is active. Print-page source authority remains pending; this record does not authorize inference, blind evaluation or training."
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-cc5f6e74eb8cf21f",
    "approval_id": "human-source-preservation-review-rambam-rambam-blind-candidate-cc5f6e74eb8cf21f",
    "domain": "rambam",
    "work": "Mishneh Torah, Torah Study",
    "reference": "Mishneh Torah, Torah Study 1:6",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Madda/Mishneh%20Torah%2C%20Torah%20Study/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%AA%D7%9C%D7%9E%D7%95%D7%93_%D7%AA%D7%95%D7%A8%D7%94_%D7%90&oldid=557055",
    "source_text_sha256": "cc5f6e74eb8cf21fe14902a591317bbacb333643f2e152434cd87a45d78f301f",
    "source_text": "מאימתי אביו חייב ללמדו תורה משיתחיל לדבר מלמדו תורה צוה לנו משה ושמע ישראל ואח\"כ מלמדו מעט מעט פסוקים פסוקים עד שיהיה בן שש או בן שבע הכל לפי בוריו ומוליכו אצל מלמד התינוקות.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-31",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "User explicitly approved exact-source read-only retrieval for this specific source on 2026-12-31. This permission is separate from private blind evaluation and model inference.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false,
    "source_authority_review_status": "pending_unreviewed_source_page",
    "print_scan_verification_status": "verified",
    "primary_print_scan_authority_status": "verified",
    "primary_print_scan_evidence": {
      "status": "verified",
      "source_file": "משנה תורה דפוס ווארשא-ווילנא כרך ראשון 1.pdf",
      "source_file_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
      "source_file_catalog_date": 1900,
      "source_file_commons_license": "Public Domain",
      "source_file_rights_evidence_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
      "bibliography_caveat": "Commons states that the missing first-volume content in this file is supplied from a later mechanical reprint scan of the Warsaw-Vilna edition; this is not represented as a direct scan of the original 1900 impression.",
      "scan_page_index": 51,
      "scan_page_url": "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/51&oldid=2819089",
      "scan_page_oldid": "2819089",
      "wikisource_scan_page_status": "not_proofread",
      "comparison_method": "Exact segment visually compared with the scan image; Wikisource scan-page transcription remains unproofread, so no formal proofreading claim is made.",
      "scan_image_visually_compared": true,
      "transcription_license": "CC BY-SA 4.0",
      "transcription_license_evidence_url": "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/51&oldid=2819089",
      "attribution_required": true,
      "latest_direct_image_access_attempt": {
        "checked_at": "2026-12-30",
        "direct_image_reopened": false,
        "attempted_source_page_url": "https://en.wikisource.org/wiki/Page:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/51",
        "attempt_result": "The next-page target returned a redlink/inaccessible page in the current review.",
        "existing_prior_visual_comparison_record_preserved": true,
        "page_transcription_status": "not_proofread"
      }
    },
    "limitations": "Read-only source retrieval is active. Print-page source authority remains pending; this record does not authorize inference, blind evaluation or training."
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-e9ef9e9a9186d75e",
    "approval_id": "human-source-preservation-review-rambam-rambam-blind-candidate-e9ef9e9a9186d75e",
    "domain": "rambam",
    "work": "Mishneh Torah, Slaves",
    "reference": "Mishneh Torah, Slaves 1:1",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Kinyan/Mishneh%20Torah%2C%20Slaves/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%A2%D7%91%D7%93%D7%99%D7%9D_%D7%90&oldid=2722808",
    "source_text_sha256": "e9ef9e9a9186d75e5b233d15830bb1e5f4a5b3a818b7ab69c99bb687b349d1d7",
    "source_text": "עבד עברי האמור בתורה זה ישראלי שמכרו אותו ב\"ד על כרחו או המוכר עצמו לרצונו כיצד גנב ואין לו לשלם את הקרן ב\"ד מוכרין אותו כמו שאמרנו בהלכות גניבה ואין לך איש בישראל שמוכרין אותו בית דין אלא הגנב בלבד ועל זה שמכרוהו ב\"ד הוא אומר כי תקנה עבד עברי ועליו הוא אומר במשנה תורה כי ימכר לך אחיך העברי מוכר עצמו כיצד זה ישראל שהעני ביותר נתנה לו תורה רשות למכור את עצמו שנאמר כי ימוך אחיך עמך ונמכר לך ואינו רשאי למכור את עצמו ולהצניע את דמיו או לקנות בהם סחורה או כלים או ליתנם לבעל חוב אא\"כ צריך לאכלן בלבד ואין אדם רשאי למכור את עצמו עד שלא ישאר לו כלום ואפילו כסות לא תשאר לו ואח\"כ ימכור את עצמו.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-31",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "User explicitly approved exact-source read-only retrieval for this specific source on 2026-12-31. This permission is separate from private blind evaluation and model inference.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false,
    "source_authority_review_status": "pending_unreviewed_source_page",
    "print_scan_verification_status": "pending",
    "primary_print_scan_authority_status": "pending",
    "primary_print_scan_evidence": {
      "status": "pending",
      "source_file": "משנה תורה דפוס ווארשא-ווילנא כרך רביעי.pdf",
      "source_file_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_רביעי.pdf",
      "source_file_catalog_date": 1900,
      "source_file_commons_license": "Public Domain Mark 1.0",
      "source_file_page_count_pdf": 904,
      "source_file_sha1": "9c312603581e9c95146c152a0f038348516ab94c",
      "archive_item_url": "https://archive.org/details/sefermishnehtora048800",
      "archive_identifier": "sefermishnehtora048800",
      "archive_volume_label": "v.4",
      "archive_item_page_count": 906,
      "archive_ocr_engine": "ABBYY FineReader 11.0",
      "archive_ocr_status": "listed_in_item_metadata_not_independently_fetched",
      "volume_scope_from_commons_description": "Sefer Nezikin through Sefer Shofetim (end of Mishneh Torah)",
      "source_page_review_status": "unreviewed",
      "page_mapping_status": "pending",
      "scan_page_index": null,
      "scan_page_url": null,
      "pagination_note": "Internet Archive states that no table-of-contents pages were found and pagination restarts with each section. Commons lists 904 PDF pages while the Internet Archive item metadata lists 906 pages; this count discrepancy is preserved rather than normalized.",
      "wikisource_page_map_status": "page-number links 1-904 are listed, but individual page targets are redlinks and no page image/transcription was retrieved in this review.",
      "image_visually_compared": false,
      "reason": "The correct volume IV file has been identified as the relevant print witness for Sefer Kinyan / Hilkhot Avadim, but no exact printed page has been mapped to these five candidate segments. Do not treat volume identification or catalog metadata as page-level source verification."
    },
    "limitations": "Read-only source retrieval is active. Print-page source authority remains pending; this record does not authorize inference, blind evaluation or training."
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-b5528947317e3566",
    "approval_id": "human-source-preservation-review-rambam-rambam-blind-candidate-b5528947317e3566",
    "domain": "rambam",
    "work": "Mishneh Torah, Slaves",
    "reference": "Mishneh Torah, Slaves 1:2",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Kinyan/Mishneh%20Torah%2C%20Slaves/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%A2%D7%91%D7%93%D7%99%D7%9D_%D7%90&oldid=2722808",
    "source_text_sha256": "b5528947317e35668f512f9ac5a47530dca569f124910ae71ad6573db4d86c07",
    "source_text": "כבר ביארנו שאין האשה נמכרת בגניבתה וכן אינה מוכרת את עצמה ואינה קונה לא עבד עברי ולא עבד כנעני מפני החשד ואין הגר נקנה בעבד עברי שנאמר ושב אל משפחתו מי שיש לו משפחה.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-31",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "User explicitly approved exact-source read-only retrieval for this specific source on 2026-12-31. This permission is separate from private blind evaluation and model inference.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false,
    "source_authority_review_status": "pending_unreviewed_source_page",
    "print_scan_verification_status": "pending",
    "primary_print_scan_authority_status": "pending",
    "primary_print_scan_evidence": {
      "status": "pending",
      "source_file": "משנה תורה דפוס ווארשא-ווילנא כרך רביעי.pdf",
      "source_file_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_רביעי.pdf",
      "source_file_catalog_date": 1900,
      "source_file_commons_license": "Public Domain Mark 1.0",
      "source_file_page_count_pdf": 904,
      "source_file_sha1": "9c312603581e9c95146c152a0f038348516ab94c",
      "archive_item_url": "https://archive.org/details/sefermishnehtora048800",
      "archive_identifier": "sefermishnehtora048800",
      "archive_volume_label": "v.4",
      "archive_item_page_count": 906,
      "archive_ocr_engine": "ABBYY FineReader 11.0",
      "archive_ocr_status": "listed_in_item_metadata_not_independently_fetched",
      "volume_scope_from_commons_description": "Sefer Nezikin through Sefer Shofetim (end of Mishneh Torah)",
      "source_page_review_status": "unreviewed",
      "page_mapping_status": "pending",
      "scan_page_index": null,
      "scan_page_url": null,
      "pagination_note": "Internet Archive states that no table-of-contents pages were found and pagination restarts with each section. Commons lists 904 PDF pages while the Internet Archive item metadata lists 906 pages; this count discrepancy is preserved rather than normalized.",
      "wikisource_page_map_status": "page-number links 1-904 are listed, but individual page targets are redlinks and no page image/transcription was retrieved in this review.",
      "image_visually_compared": false,
      "reason": "The correct volume IV file has been identified as the relevant print witness for Sefer Kinyan / Hilkhot Avadim, but no exact printed page has been mapped to these five candidate segments. Do not treat volume identification or catalog metadata as page-level source verification."
    },
    "limitations": "Read-only source retrieval is active. Print-page source authority remains pending; this record does not authorize inference, blind evaluation or training."
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-46bf6722d35983b6",
    "approval_id": "human-source-preservation-review-rambam-rambam-blind-candidate-46bf6722d35983b6",
    "domain": "rambam",
    "work": "Mishneh Torah, Slaves",
    "reference": "Mishneh Torah, Slaves 1:4",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Kinyan/Mishneh%20Torah%2C%20Slaves/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%A2%D7%91%D7%93%D7%99%D7%9D_%D7%90&oldid=2722808",
    "source_text_sha256": "46bf6722d35983b63e2cbba75402bb7cbb4c71ac343b75164a68f30ce6927159",
    "source_text": "בא ואמר לך הריני מוכר עצמי לעכו\"ם אין אתה זקוק לו עד שימכר אבל לאחר שנמכר לעכו\"ם אע\"פ שעבר ועשה שלא כהוגן מצוה לפדותו ולא יטמע בהם שנאמר אחרי נמכר גאולה תהיה לו.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-31",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "User explicitly approved exact-source read-only retrieval for this specific source on 2026-12-31. This permission is separate from private blind evaluation and model inference.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false,
    "source_authority_review_status": "pending_unreviewed_source_page",
    "print_scan_verification_status": "pending",
    "primary_print_scan_authority_status": "pending",
    "primary_print_scan_evidence": {
      "status": "pending",
      "source_file": "משנה תורה דפוס ווארשא-ווילנא כרך רביעי.pdf",
      "source_file_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_רביעי.pdf",
      "source_file_catalog_date": 1900,
      "source_file_commons_license": "Public Domain Mark 1.0",
      "source_file_page_count_pdf": 904,
      "source_file_sha1": "9c312603581e9c95146c152a0f038348516ab94c",
      "archive_item_url": "https://archive.org/details/sefermishnehtora048800",
      "archive_identifier": "sefermishnehtora048800",
      "archive_volume_label": "v.4",
      "archive_item_page_count": 906,
      "archive_ocr_engine": "ABBYY FineReader 11.0",
      "archive_ocr_status": "listed_in_item_metadata_not_independently_fetched",
      "volume_scope_from_commons_description": "Sefer Nezikin through Sefer Shofetim (end of Mishneh Torah)",
      "source_page_review_status": "unreviewed",
      "page_mapping_status": "pending",
      "scan_page_index": null,
      "scan_page_url": null,
      "pagination_note": "Internet Archive states that no table-of-contents pages were found and pagination restarts with each section. Commons lists 904 PDF pages while the Internet Archive item metadata lists 906 pages; this count discrepancy is preserved rather than normalized.",
      "wikisource_page_map_status": "page-number links 1-904 are listed, but individual page targets are redlinks and no page image/transcription was retrieved in this review.",
      "image_visually_compared": false,
      "reason": "The correct volume IV file has been identified as the relevant print witness for Sefer Kinyan / Hilkhot Avadim, but no exact printed page has been mapped to these five candidate segments. Do not treat volume identification or catalog metadata as page-level source verification."
    },
    "limitations": "Read-only source retrieval is active. Print-page source authority remains pending; this record does not authorize inference, blind evaluation or training."
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-3ebc46748be478c7",
    "approval_id": "human-source-preservation-review-rambam-rambam-blind-candidate-3ebc46748be478c7",
    "domain": "rambam",
    "work": "Mishneh Torah, Slaves",
    "reference": "Mishneh Torah, Slaves 1:5",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Kinyan/Mishneh%20Torah%2C%20Slaves/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%A2%D7%91%D7%93%D7%99%D7%9D_%D7%90&oldid=2722808",
    "source_text_sha256": "3ebc46748be478c7bb7cfa49fab7457ef6e6a7a454d45ee11fac32e23091f597",
    "source_text": "אחד המוכר את עצמו או שמכרוהו ב\"ד אינו נמכר בפרהסיא על אבן המקח ולא בסימטא כדרך שהעבדים נמכרין שנאמר לא ימכרו ממכרת עבד אינו נמכר אלא בצנעה ודרך כבוד.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-31",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "User explicitly approved exact-source read-only retrieval for this specific source on 2026-12-31. This permission is separate from private blind evaluation and model inference.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false,
    "source_authority_review_status": "pending_unreviewed_source_page",
    "print_scan_verification_status": "pending",
    "primary_print_scan_authority_status": "pending",
    "primary_print_scan_evidence": {
      "status": "pending",
      "source_file": "משנה תורה דפוס ווארשא-ווילנא כרך רביעי.pdf",
      "source_file_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_רביעי.pdf",
      "source_file_catalog_date": 1900,
      "source_file_commons_license": "Public Domain Mark 1.0",
      "source_file_page_count_pdf": 904,
      "source_file_sha1": "9c312603581e9c95146c152a0f038348516ab94c",
      "archive_item_url": "https://archive.org/details/sefermishnehtora048800",
      "archive_identifier": "sefermishnehtora048800",
      "archive_volume_label": "v.4",
      "archive_item_page_count": 906,
      "archive_ocr_engine": "ABBYY FineReader 11.0",
      "archive_ocr_status": "listed_in_item_metadata_not_independently_fetched",
      "volume_scope_from_commons_description": "Sefer Nezikin through Sefer Shofetim (end of Mishneh Torah)",
      "source_page_review_status": "unreviewed",
      "page_mapping_status": "pending",
      "scan_page_index": null,
      "scan_page_url": null,
      "pagination_note": "Internet Archive states that no table-of-contents pages were found and pagination restarts with each section. Commons lists 904 PDF pages while the Internet Archive item metadata lists 906 pages; this count discrepancy is preserved rather than normalized.",
      "wikisource_page_map_status": "page-number links 1-904 are listed, but individual page targets are redlinks and no page image/transcription was retrieved in this review.",
      "image_visually_compared": false,
      "reason": "The correct volume IV file has been identified as the relevant print witness for Sefer Kinyan / Hilkhot Avadim, but no exact printed page has been mapped to these five candidate segments. Do not treat volume identification or catalog metadata as page-level source verification."
    },
    "limitations": "Read-only source retrieval is active. Print-page source authority remains pending; this record does not authorize inference, blind evaluation or training."
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-b2054f29d22df405",
    "approval_id": "human-source-preservation-review-rambam-rambam-blind-candidate-b2054f29d22df405",
    "domain": "rambam",
    "work": "Mishneh Torah, Slaves",
    "reference": "Mishneh Torah, Slaves 1:6",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Kinyan/Mishneh%20Torah%2C%20Slaves/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%A2%D7%91%D7%93%D7%99%D7%9D_%D7%90&oldid=2722808",
    "source_text_sha256": "898732928ef72dc0f130e6dfad2ca9a08081cea2677406c8811e13f1c963a8ab",
    "source_text": "כל עבד עברי אסור לעבוד בו בפרך ואיזו היא עבודת פרך זו עבודה שאין לה קצבה ועבודה שאינו צריך לה אלא תהיה מחשבתו להעבידו בלבד שלא יבטל מכאן אמרו חכמים שלא יאמר לו עדור תחת הגפנים עד שאבא שהרי לא נתן לו קצבה אלא יאמר לו עדור עד שעה פלונית או עד מקום פלוני וכן לא יאמר לו חפור מקום זה והוא אינו צריך לו ואפילו להחם לו כוס של חמין או להצן ואינו צריך לו אסור ועובר עליו בלא תעשה שנאמר לא תרדה בו בפרך הא אינו עושה לו אלא דבר קצוב שהוא צריך לו וכן העכו\"ם שנמכר לו אם רדה בו בפרך הרי ישראל מצווין למנעו ואם הניחוהו עוברים בלא תעשה שנאמר לא ירדנו בפרך לעיניך ואין אנו נזקקין לכנוס לרשותו של עכו\"ם ולבדוק אחריו שלא יעבידנו בפרך שנאמר לעיניך בזמן שאתה רואה.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-31",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "User explicitly approved exact-source read-only retrieval for this specific source on 2026-12-31. This permission is separate from private blind evaluation and model inference.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false,
    "source_authority_review_status": "pending_unreviewed_source_page",
    "print_scan_verification_status": "pending",
    "primary_print_scan_authority_status": "pending",
    "primary_print_scan_evidence": {
      "status": "pending",
      "source_file": "משנה תורה דפוס ווארשא-ווילנא כרך רביעי.pdf",
      "source_file_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_רביעי.pdf",
      "source_file_catalog_date": 1900,
      "source_file_commons_license": "Public Domain Mark 1.0",
      "source_file_page_count_pdf": 904,
      "source_file_sha1": "9c312603581e9c95146c152a0f038348516ab94c",
      "archive_item_url": "https://archive.org/details/sefermishnehtora048800",
      "archive_identifier": "sefermishnehtora048800",
      "archive_volume_label": "v.4",
      "archive_item_page_count": 906,
      "archive_ocr_engine": "ABBYY FineReader 11.0",
      "archive_ocr_status": "listed_in_item_metadata_not_independently_fetched",
      "volume_scope_from_commons_description": "Sefer Nezikin through Sefer Shofetim (end of Mishneh Torah)",
      "source_page_review_status": "unreviewed",
      "page_mapping_status": "pending",
      "scan_page_index": null,
      "scan_page_url": null,
      "pagination_note": "Internet Archive states that no table-of-contents pages were found and pagination restarts with each section. Commons lists 904 PDF pages while the Internet Archive item metadata lists 906 pages; this count discrepancy is preserved rather than normalized.",
      "wikisource_page_map_status": "page-number links 1-904 are listed, but individual page targets are redlinks and no page image/transcription was retrieved in this review.",
      "image_visually_compared": false,
      "reason": "The correct volume IV file has been identified as the relevant print witness for Sefer Kinyan / Hilkhot Avadim, but no exact printed page has been mapped to these five candidate segments. Do not treat volume identification or catalog metadata as page-level source verification."
    },
    "limitations": "Read-only source retrieval is active. Print-page source authority remains pending; this record does not authorize inference, blind evaluation or training."
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-e15feb184d7ec425",
    "approval_id": "human-source-preservation-review-rambam-rambam-blind-candidate-e15feb184d7ec425",
    "domain": "rambam",
    "work": "Mishneh Torah, Prayer and the Priestly Blessing",
    "reference": "Mishneh Torah, Prayer and the Priestly Blessing 1:1",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Ahavah/Mishneh%20Torah%2C%20Prayer%20and%20the%20Priestly%20Blessing/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%AA%D7%A4%D7%99%D7%9C%D7%94_%D7%95%D7%91%D7%A8%D7%9B%D7%AA_%D7%9B%D7%94%D7%A0%D7%99%D7%9D_%D7%90&oldid=2833681",
    "source_text_sha256": "e15feb184d7ec425655a2067843780e8a260ad5ee61b177cf5e6afaa84d12d5d",
    "source_text": "מצות עשה להתפלל בכל יום שנאמר ועבדתם את ה' אלהיכם מפי השמועה למדו שעבודה זו היא תפלה שנאמר ולעבדו בכל לבבכם אמרו חכמים אי זו היא עבודה שבלב זו תפלה ואין מנין התפלות מן התורה ואין משנה התפלה הזאת מן התורה ואין לתפלה זמן קבוע מן התורה.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-31",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "User explicitly approved exact-source read-only retrieval for this specific source on 2026-12-31. This permission is separate from private blind evaluation and model inference.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false,
    "source_authority_review_status": "pending_unreviewed_source_page",
    "print_scan_verification_status": "verified_with_orthographic_variants",
    "primary_print_scan_authority_status": "verified_with_orthographic_variants",
    "primary_print_scan_evidence": {
      "status": "verified_with_orthographic_variants",
      "source_file": "משנה תורה דפוס ווארשא-ווילנא כרך ראשון 1.pdf",
      "source_file_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
      "source_file_catalog_date": 1900,
      "source_file_commons_license": "Public Domain",
      "bibliography_caveat": "Commons notes the missing first-volume part is supplied from a later mechanical reprint scan of the Warsaw-Vilna edition; this is not described as a direct scan of the original 1900 impression.",
      "scan_page_index": 156,
      "scan_page_url": "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/156&oldid=2820791",
      "scan_page_oldid": "2820791",
      "wikisource_scan_page_status": "not_proofread",
      "scan_image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/49/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%A9%D7%95%D7%9F_1.pdf/page156-500px-%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%A9%D7%95%D7%9F_1.pdf.jpg",
      "scan_image_visually_compared": true,
      "transcription_license": "CC BY-SA 4.0",
      "transcription_license_evidence_url": "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/156&oldid=2820791",
      "comparison_note": "The printed-page transcription is unproofread. Visual page and halacha position were matched, but the transcription and pinned source vary in conventional abbreviations/orthography; for example, ואח\"כ versus ואחר כך. This is not asserted to be character-for-character identity.",
      "attribution_required": true,
      "image_access_review": {
        "checked_at": "2026-12-30",
        "direct_image_reopened": true,
        "scan_page_index": 156,
        "scan_page_oldid": "2820791",
        "source_page_url": "https://en.wikisource.org/wiki/Page:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/156",
        "scan_image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/49/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%A9%D7%95%D7%9F_1.pdf/page156-500px-%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%Aש%D7%ון_1.pdf.jpg",
        "pinned_text_page_url": "https://he.wikisource.org/w/index.php?title=רמב%22ם_הלכות_תפילה_וברכת_כהנים_א&oldid=2833681",
        "source_text_section": "דפוס",
        "visible_heading": "הלכות תפילה וברכת כהנים",
        "visible_chapter_heading": "פרק ראשון",
        "visible_candidate_location": "הלכות א׳–ג׳",
        "page_transcription_status": "not_proofread",
        "source_page_review_status": "unreviewed",
        "orthographic_note": "The print-page transcription and pinned source contain conventional abbreviation/orthography variants; no character-for-character identity is asserted.",
        "verification_scope": "Direct visual confirmation of scanned page identity, heading and location of the first three halakhot only; not formal proofreading and not a new character-level hash verification."
      }
    },
    "limitations": "Read-only source retrieval is active. Print-page source authority remains pending; this record does not authorize inference, blind evaluation or training."
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-57fc533d0905b581",
    "approval_id": "human-source-preservation-review-rambam-rambam-blind-candidate-57fc533d0905b581",
    "domain": "rambam",
    "work": "Mishneh Torah, Prayer and the Priestly Blessing",
    "reference": "Mishneh Torah, Prayer and the Priestly Blessing 1:2",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Ahavah/Mishneh%20Torah%2C%20Prayer%20and%20the%20Priestly%20Blessing/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%AA%D7%A4%D7%99%D7%9C%D7%94_%D7%95%D7%91%D7%A8%D7%9B%D7%AA_%D7%9B%D7%94%D7%A0%D7%99%D7%9D_%D7%90&oldid=2833681",
    "source_text_sha256": "57fc533d0905b5817e692e18c6a2c3f883e0ae53dd93bea6d8a09e233146c810",
    "source_text": "ולפיכך נשים ועבדים חייבין בתפלה לפי שהיא מצות עשה שלא הזמן גרמא אלא חיוב מצוה זו כך הוא שיהא אדם מתחנן ומתפלל בכל יום ומגיד שבחו של הקדוש ברוך הוא ואח\"כ שואל צרכיו שהוא צריך להם בבקשה ובתחנה ואחר כך נותן שבח והודיה לה' על הטובה שהשפיע לו כל אחד לפי כחו.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-31",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "User explicitly approved exact-source read-only retrieval for this specific source on 2026-12-31. This permission is separate from private blind evaluation and model inference.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false,
    "source_authority_review_status": "pending_unreviewed_source_page",
    "print_scan_verification_status": "verified_with_orthographic_variants",
    "primary_print_scan_authority_status": "verified_with_orthographic_variants",
    "primary_print_scan_evidence": {
      "status": "verified_with_orthographic_variants",
      "source_file": "משנה תורה דפוס ווארשא-ווילנא כרך ראשון 1.pdf",
      "source_file_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
      "source_file_catalog_date": 1900,
      "source_file_commons_license": "Public Domain",
      "bibliography_caveat": "Commons notes the missing first-volume part is supplied from a later mechanical reprint scan of the Warsaw-Vilna edition; this is not described as a direct scan of the original 1900 impression.",
      "scan_page_index": 156,
      "scan_page_url": "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/156&oldid=2820791",
      "scan_page_oldid": "2820791",
      "wikisource_scan_page_status": "not_proofread",
      "scan_image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/49/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%A9%D7%95%D7%9F_1.pdf/page156-500px-%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%A9%D7%95%D7%9F_1.pdf.jpg",
      "scan_image_visually_compared": true,
      "transcription_license": "CC BY-SA 4.0",
      "transcription_license_evidence_url": "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/156&oldid=2820791",
      "comparison_note": "The printed-page transcription is unproofread. Visual page and halacha position were matched, but the transcription and pinned source vary in conventional abbreviations/orthography; for example, ואח\"כ versus ואחר כך. This is not asserted to be character-for-character identity.",
      "attribution_required": true,
      "image_access_review": {
        "checked_at": "2026-12-30",
        "direct_image_reopened": true,
        "scan_page_index": 156,
        "scan_page_oldid": "2820791",
        "source_page_url": "https://en.wikisource.org/wiki/Page:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/156",
        "scan_image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/49/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%A9%D7%95%D7%9F_1.pdf/page156-500px-%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%Aש%D7%ון_1.pdf.jpg",
        "pinned_text_page_url": "https://he.wikisource.org/w/index.php?title=רמב%22ם_הלכות_תפילה_וברכת_כהנים_א&oldid=2833681",
        "source_text_section": "דפוס",
        "visible_heading": "הלכות תפילה וברכת כהנים",
        "visible_chapter_heading": "פרק ראשון",
        "visible_candidate_location": "הלכות א׳–ג׳",
        "page_transcription_status": "not_proofread",
        "source_page_review_status": "unreviewed",
        "orthographic_note": "The print-page transcription and pinned source contain conventional abbreviation/orthography variants; no character-for-character identity is asserted.",
        "verification_scope": "Direct visual confirmation of scanned page identity, heading and location of the first three halakhot only; not formal proofreading and not a new character-level hash verification."
      }
    },
    "limitations": "Read-only source retrieval is active. Print-page source authority remains pending; this record does not authorize inference, blind evaluation or training."
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-4c9218e9a89c8565",
    "approval_id": "human-source-preservation-review-rambam-rambam-blind-candidate-4c9218e9a89c8565",
    "domain": "rambam",
    "work": "Mishneh Torah, Prayer and the Priestly Blessing",
    "reference": "Mishneh Torah, Prayer and the Priestly Blessing 1:3",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Ahavah/Mishneh%20Torah%2C%20Prayer%20and%20the%20Priestly%20Blessing/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%AA%D7%A4%D7%99%D7%9C%D7%94_%D7%95%D7%91%D7%A8%D7%9B%D7%AA_%D7%9B%D7%94%D7%A0%D7%99%D7%9D_%D7%90&oldid=2833681",
    "source_text_sha256": "4c9218e9a89c8565c469208e7fc3a85e837d3eeedce8f74ecc800f6131b79198",
    "source_text": "אם היה רגיל מרבה בתחנה ובקשה ואם היה ערל שפתים מדבר כפי יכלתו ובכל עת שירצה וכן מנין התפלות כל אחד כפי יכלתו יש מתפלל פעם אחת ביום ויש מתפללין פעמים הרבה והכל יהיו מתפללין נכח המקדש בכ\"מ שיהיה וכן היה הדבר תמיד ממשה רבינו ועד עזרא.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-31",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "User explicitly approved exact-source read-only retrieval for this specific source on 2026-12-31. This permission is separate from private blind evaluation and model inference.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false,
    "source_authority_review_status": "pending_unreviewed_source_page",
    "print_scan_verification_status": "verified_with_orthographic_variants",
    "primary_print_scan_authority_status": "verified_with_orthographic_variants",
    "primary_print_scan_evidence": {
      "status": "verified_with_orthographic_variants",
      "source_file": "משנה תורה דפוס ווארשא-ווילנא כרך ראשון 1.pdf",
      "source_file_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
      "source_file_catalog_date": 1900,
      "source_file_commons_license": "Public Domain",
      "bibliography_caveat": "Commons notes the missing first-volume part is supplied from a later mechanical reprint scan of the Warsaw-Vilna edition; this is not described as a direct scan of the original 1900 impression.",
      "scan_page_index": 156,
      "scan_page_url": "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/156&oldid=2820791",
      "scan_page_oldid": "2820791",
      "wikisource_scan_page_status": "not_proofread",
      "scan_image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/49/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%A9%D7%95%D7%9F_1.pdf/page156-500px-%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%A9%D7%95%D7%9F_1.pdf.jpg",
      "scan_image_visually_compared": true,
      "transcription_license": "CC BY-SA 4.0",
      "transcription_license_evidence_url": "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/156&oldid=2820791",
      "comparison_note": "The printed-page transcription is unproofread. Visual page and halacha position were matched, but the transcription and pinned source vary in conventional abbreviations/orthography; for example, ואח\"כ versus ואחר כך. This is not asserted to be character-for-character identity.",
      "attribution_required": true,
      "image_access_review": {
        "checked_at": "2026-12-30",
        "direct_image_reopened": true,
        "scan_page_index": 156,
        "scan_page_oldid": "2820791",
        "source_page_url": "https://en.wikisource.org/wiki/Page:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/156",
        "scan_image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/49/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%A9%D7%95%D7%9F_1.pdf/page156-500px-%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%Aש%D7%ון_1.pdf.jpg",
        "pinned_text_page_url": "https://he.wikisource.org/w/index.php?title=רמב%22ם_הלכות_תפילה_וברכת_כהנים_א&oldid=2833681",
        "source_text_section": "דפוס",
        "visible_heading": "הלכות תפילה וברכת כהנים",
        "visible_chapter_heading": "פרק ראשון",
        "visible_candidate_location": "הלכות א׳–ג׳",
        "page_transcription_status": "not_proofread",
        "source_page_review_status": "unreviewed",
        "orthographic_note": "The print-page transcription and pinned source contain conventional abbreviation/orthography variants; no character-for-character identity is asserted.",
        "verification_scope": "Direct visual confirmation of scanned page identity, heading and location of the first three halakhot only; not formal proofreading and not a new character-level hash verification."
      }
    },
    "limitations": "Read-only source retrieval is active. Print-page source authority remains pending; this record does not authorize inference, blind evaluation or training."
  },
  {
    "record_type": "approved_runtime_source_memory",
    "usage_scope": "read_only_exact_source_retrieval",
    "source_id": "rambam-blind-candidate-cc08f3290c71dd17",
    "approval_id": "human-source-preservation-review-rambam-rambam-blind-candidate-cc08f3290c71dd17",
    "domain": "rambam",
    "work": "Mishneh Torah, Prayer and the Priestly Blessing",
    "reference": "Mishneh Torah, Prayer and the Priestly Blessing 1:5",
    "reference_aliases": [],
    "version_title": "Wikisource Mishneh Torah",
    "license": "CC-BY-SA",
    "source_url": "https://huggingface.co/Sefaria/database_export/resolve/bcae86630cee5a81feb9126d7e60142468188465/json/Halakhah/Mishneh%20Torah/Sefer%20Ahavah/Mishneh%20Torah%2C%20Prayer%20and%20the%20Priestly%20Blessing/Hebrew/Wikisource%20Mishneh%20Torah.json",
    "attribution_url": "https://he.wikisource.org/w/index.php?title=%D7%A8%D7%9E%D7%91%22%D7%9D_%D7%94%D7%9C%D7%9B%D7%95%D7%AA_%D7%AA%D7%A4%D7%99%D7%9C%D7%94_%D7%95%D7%91%D7%A8%D7%9B%D7%AA_%D7%9B%D7%94%D7%A0%D7%99%D7%9D_%D7%90&oldid=2833681",
    "source_text_sha256": "cc08f3290c71dd177dc42163cf82a2c72c3bb24fba5de27b40cc6898d538037f",
    "source_text": "וכן תקנו שיהא מנין התפלות כמנין הקרבנות שתי תפלות בכל יום כנגד שני תמידין וכל יום שיש קרבן מוסף תקנו בו תפלה שלישית כנגד קרבן מוסף ותפלה שהיא כנגד תמיד של בקר היא הנקראת תפלת השחר ותפלה שכנגד תמיד של בין הערבים היא הנקראת תפלת מנחה ותפלה שכנגד המוספין היא נקראת תפלת המוספין.",
    "approved_by": "user_explicit_chat_approval",
    "approved_at": "2026-12-31",
    "approval_scope": "exact_source_preservation_only",
    "source_checks": {
      "reference_checked": true,
      "edition_checked": true,
      "source_text_checked": true,
      "license_checked": true,
      "attribution_checked": true
    },
    "runtime_retrieval_allowed": true,
    "runtime_retrieval_approved_by": "user_explicit_chat_approval",
    "runtime_retrieval_approved_at": "2026-12-31",
    "runtime_retrieval_approval_evidence": "User explicitly approved exact-source read-only retrieval for this specific source on 2026-12-31. This permission is separate from private blind evaluation and model inference.",
    "sft_eligible": false,
    "lora_eligible": false,
    "model_rewrite_approved": false,
    "model_weights_update_allowed": false,
    "sft_training_excluded_by_user": false,
    "public_test_overlap": false,
    "private_blind_holdout_eligible": false,
    "blind_evaluation_allowed": false,
    "source_authority_review_status": "pending_unreviewed_source_page",
    "print_scan_verification_status": "verified_with_orthographic_variants",
    "primary_print_scan_authority_status": "verified_with_orthographic_variants",
    "primary_print_scan_evidence": {
      "status": "verified_with_orthographic_variants",
      "source_file": "משנה תורה דפוס ווארשא-ווילנא כרך ראשון 1.pdf",
      "source_file_url": "https://commons.wikimedia.org/wiki/File:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf",
      "source_file_catalog_date": 1900,
      "source_file_commons_license": "Public Domain",
      "bibliography_caveat": "Commons notes the missing first-volume part is supplied from a later mechanical reprint scan of the Warsaw-Vilna edition; this is not described as a direct scan of the original 1900 impression.",
      "scan_page_index": 157,
      "scan_page_url": "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/157&oldid=2820792",
      "scan_page_oldid": "2820792",
      "wikisource_scan_page_status": "not_proofread",
      "scan_image_url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/4/49/%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%A9%D7%95%D7%9F_1.pdf/page157-500px-%D7%9E%D7%A9%D7%A0%D7%94_%D7%AA%D7%95%D7%A8%D7%94_%D7%93%D7%A4%D7%95%D7%A1_%D7%95%D7%95%D7%90%D7%A8%D7%A9%D7%90-%D7%95%D7%95%D7%99%D7%9C%D7%A0%D7%90_%D7%9B%D7%A8%D7%9A_%D7%A8%D7%90%D7%A9%D7%95%D7%9F_1.pdf.jpg",
      "scan_image_visually_compared": true,
      "transcription_license": "CC BY-SA 4.0",
      "transcription_license_evidence_url": "https://he.wikisource.org/w/index.php?title=עמוד:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/157&oldid=2820792",
      "comparison_note": "The printed-page transcription is unproofread. Visual page and halacha position were matched, but the transcription and pinned source vary in conventional abbreviations/orthography; for example, ואח\"כ versus ואחר כך. This is not asserted to be character-for-character identity.",
      "attribution_required": true,
      "latest_direct_image_access_attempt": {
        "checked_at": "2026-12-30",
        "direct_image_reopened": false,
        "attempted_source_page_url": "https://en.wikisource.org/wiki/Page:משנה_תורה_דפוס_ווארשא-ווילנא_כרך_ראשון_1.pdf/157",
        "attempt_result": "The next-page target returned a redlink/inaccessible page in the current review.",
        "existing_prior_visual_comparison_record_preserved": true,
        "page_transcription_status": "not_proofread"
      }
    },
    "limitations": "Read-only source retrieval is active. Print-page source authority remains pending; this record does not authorize inference, blind evaluation or training."
  }
]);
  if (typeof module !== 'undefined' && module.exports) module.exports = records;
  if (root) root.ApprovedRuntimeSourceMemory = records;
})(typeof globalThis !== 'undefined' ? globalThis : this);
