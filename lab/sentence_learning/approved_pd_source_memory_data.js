'use strict';
(function attach(root) {
  const records = Object.freeze([
  {
    "record_type": "approved_public_domain_source_memory",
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
    "model_weights_update_allowed": false
  }
]);
  if (typeof module !== 'undefined' && module.exports) module.exports = records;
  if (root) root.ApprovedPdSourceMemory = records;
})(typeof globalThis !== 'undefined' ? globalThis : this);
