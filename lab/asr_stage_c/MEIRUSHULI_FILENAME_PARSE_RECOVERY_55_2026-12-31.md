# Meirushuli — filename parser recovery queue (55 transcript-marker rows)

Date: 31 December 2026  
Branch: `torah-ws4-asr-editor-quality-20261230`  
Input: completed 3,457-row Commons/Wikisource crosswalk artifact, run [53026174391](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026174391), artifact `18354509790`.

## Scope

Of the 2,999 rows with an exact filename-stem match plus nearby `תמלול` marker, the current strict filename parser accepts 2,944 candidate rows. These parse to 692 distinct tractate/daf/side page refs. The remaining **55 marker rows** were not parsed and therefore were not queried against Sefaria by the current deterministic mapper.

The 55 rows are grouped by the linked Wikisource author-page identity:
- Shabbat: 32
- Pesachim: 9
- Eruvin: 7
- Berakhot: 7

This count uses the already-recorded Wikisource page title for grouping; it does not assign a daf/side from the malformed filename.

## Main failure patterns

The filename deviations include:
1. Missing daf-side token, or a missing side token, e.g. `תוס_שבת_24_קנו_אין_מזל_לישראל.ogg`.
2. A side letter apparently fused with the incipit, e.g. `תוס_שבת_17_קכב_ב-אדרבה_בשבת_מוכנין_אגב_אביהן.ogg` and `תוס_פסחים_1_ג_אשהרי_בזב_קראו_מרכב.ogg`.
3. Nonstandard numeric separators or a leading sequence prefix, e.g. `תוס_שבת_14-קז_ב_הצד_את_הפרעוש.ogg`, `2_תוס_שבת_3_מו_ב_מי_יימר_דמיזדקיק_לה_בעל.ogg`, and `2תוס_פסחים_1_ט_א_כדי_שתהא_בהמה_אוכלת.ogg`.
4. Tractate-label spelling/format variations, e.g. `תוס_פבחים_1_ו_א_...`, `תוס_עירוביו_1_ד_ב_...`, `תוס_שבצ_16_קכא_ב_...`, and `תוס_בראכות_טו_א_...`.
5. Very short incipits below the strict five-Hebrew-letter threshold, e.g. `קמ"ל`, `חרם`, `הגה"ה`, and `חובה`.

Some rows can likely be recovered with deterministic format normalization; others lack enough information to safely infer the missing side or the exact daf. Do not auto-correct tractate spelling, split a fused side marker, or infer a missing side without a separate, auditable rule and corroborating page evidence.

## Decision and next step

- Keep all 55 rows in a dedicated parser-recovery queue; do not drop them from the candidate inventory.
- Build parser rules with explicit recovery flags (such as `leading_numeric_prefix`, `hyphenated_page_token`, `fused_side_incipt`, `short_incipit`, `tractate_spelling_variant`, `missing_side`).
- Accept a recovered page only after a test fixture for that pattern and an independent Sefaria page check. If the daf or side is genuinely absent, leave the row `pending`.
- A short or ambiguous incipit can produce a candidate page lookup, but cannot approve a unique segment unless one exact canonical segment is found and fetched separately.
- No audio was downloaded/listened to, no human alignment review was done, and no project training or split approval was granted in this audit.

This queue is separate from the 302 unqueried **well-parsed** pages currently in the follow-on workflow. Do not count the 55 parser-recovery rows as part of those 302.
