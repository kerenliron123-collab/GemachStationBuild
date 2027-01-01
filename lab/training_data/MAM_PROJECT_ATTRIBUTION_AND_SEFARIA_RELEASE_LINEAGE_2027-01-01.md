# MAM project attribution, data license and Sefaria release lineage — 1 January 2027

Branch: `torah-track1-sft-rights-20270101`  
Candidate scope: the five MAM Tanakh verses in the Track 1 pending source queue.  
This investigation records source provenance and project metadata only. It does not grant training permission or decide the legal treatment of CC-BY-SA content in model training/weights.

## 1. Project/editorial attribution

The project's participant page lists:
- **Dovi** — founded the project and edited the Tanakh text, documentation notes and edition introduction.
- **Nahum** — professional consultation and proofreading.
- **Erel Segal** — technical support/programming through 5775 (2014/2015), and uploaded content to the online spreadsheet.
- **Inkbug** — created the chapter/verse margin navigation.
- **Bdenckla** — foundational technical support/programming from 5780 (2019/2020), including the GitHub project and uploading the text to Sefaria.

The MAM-basics data-license statement separately identifies **Seth (Avi) Kadish** as the person who prepared the spreadsheet's MAM material from content he had originally developed on Hebrew Wikisource, with major technical assistance from **Erel Segal-Halevi** and **Benjamin Denckla**. Its Hebrew text names **אבי קדיש**. The two records are retained as written; this report does not silently collapse the contributor account name and license notice into a different attribution.

Sources pinned:
- Project participant page: https://en.wikisource.org/wiki/User:Dovi/Miqra_according_to_the_Masorah#beginning
- MAM-basics `DATA-LICENSES.md`, blob `992e26cb0d857fd936e7392a96a502e5842d8bcb`, at repository main commit `a73973af9ec0e57ad0c092d78b9c8118959061d7`.
- MAM-for-Sefaria's own `LICENSE.md` repeats the CC-BY-SA statement for that export.

## 2. License and mandatory attribution

The MAM data statement declares **Creative Commons Attribution-ShareAlike 4.0 (CC-BY-SA 4.0)**. MAM-basics explicitly separates code and data: the repository's authored software is generally GPL-3.0, while the MAM text retains its own CC-BY-SA 4.0 terms. The code license must not be read as the license for the MAM text.

The notice sets two attribution forms:
- Hebrew: **ויקיטקסט**, with a direct link to https://he.wikisource.org/wiki/מקרא_על_פי_המסורה#ראש
- English and every other non-Hebrew language: **Hebrew Wikisource** (or equivalent translation), with a direct link to https://en.wikisource.org/wiki/User:Dovi/Miqra_according_to_the_Masorah#beginning

This records the source's own attribution requirements. It is not a conclusion that every proposed SFT, fine-tuning, adapter, weight distribution, or derivative use has already been cleared.

## 3. Data pipeline

MAM-basics documents the following source/export chain:
1. Download MAM's Hebrew Wikisource pages into `in/mam-ws/`.
2. Parse them into Wikisource-derived `MAM-parsed/plus/`.
3. Produce `MAM-simple/`.
4. Generate `MAM-for-Sefaria/`, an extract suitable for Sefaria import.

Pinned repository evidence:
- MAM-basics main commit: `a73973af9ec0e57ad0c092d78b9c8118959061d7`.
- `README.md` blob: `4a0416783e62ca714cc19029aa404c4b4f6ea919`.
- `DATA-LICENSES.md` blob: `992e26cb0d857fd936e7392a96a502e5842d8bcb`.
- `MAM-for-Sefaria/README.md` blob: `db07438d3adccbabf30ac2ca1bb6f7539e355cfe`.

The Sefaria export is not continuously synchronized: its README says it has not been continuously kept current since 2026-09-12 and is regenerated deliberately. Therefore a current Wikisource page, current MAM source tree, Sefaria export, and live Sefaria version cannot be assumed to be the same snapshot without a version comparison.

## 4. Exact Sefaria export snapshot found

An annotated Git tag exists:
- Tag: `mam-for-sefaria-2026-12-14`
- Tag object SHA: `21df13d1ad423f5342a15f0d652b88e4a189b0e6`
- Target commit: `f883a439325ababfbb2b5d7d5eaba317b8f0cecb`
- Tagger timestamp: `2026-12-14T16:09:41Z`
- Tag signature: unsigned (GitHub reports `verified=false` because it is unsigned).

The committed official notes say that the 39 CSV files in the release were made from MAM's Hebrew Wikisource text **downloaded on 2026-12-07**; edits through 2026-12-14 were documentation-note changes, not text changes in the released files. The release notes compare that export with the previously served `v2025-03-15` snapshot and report changes to 274 verses across 27 books.

The release runbook says Sefaria staff load each release themselves. It records that, in December 2026, Sefaria served `v2025-03-15` and had not loaded `v2025-03-19`. For the 2026-12-14 release, the runbook records Sefaria's permission to update version source/notes and that Sefaria later updated those fields by hand on 2026-12-17. The expected dated receipt `doc/mam-for-sefaria-release-record-2026-12-14.md` was not present at the pinned release tag.

Pinned source links:
- Release notes: https://github.com/bdenckla/MAM-basics/blob/mam-for-sefaria-2026-12-14/doc/mam-for-sefaria-release-notes-2026-12-14.md
- Release runbook: https://github.com/bdenckla/MAM-basics/blob/mam-for-sefaria-2026-12-14/doc/mam-for-sefaria-release.md
- Genesis CSV: https://github.com/bdenckla/MAM-basics/blob/mam-for-sefaria-2026-12-14/MAM-for-Sefaria/csv/Genesis.csv

## 5. What remains unproven for the five candidate verses

The following are now pinned independently:
- MAM project participant and license notices.
- Data license and attribution terms.
- Pipeline from Hebrew Wikisource to the Sefaria CSV product.
- A precise 2026-12-14 Git tag and target commit for a Sefaria export.
- The declared source-download date of 2026-12-07 for that export.

The following are **not yet proven**:
1. The exact MediaWiki revision ID for each of the five relevant MAM chapter pages as downloaded on 2026-12-07. The current live Wikisource histories retrieved in the separate audit show revisions, but that is not the same as pinning the December 7 snapshot.
2. That each exact Sefaria API segment currently returned for Genesis 31:39, Genesis 1:3, Isaiah 11:14, Jeremiah 38:10 and Ezekiel 27:11 is byte-/normalized-text identical to the corresponding CSV row in the tagged export.
3. That the currently served live Sefaria version was loaded from this tag and not another version or later manual update.
4. The legal/project approval for applying the CC-BY-SA 4.0 content license to the intended model training, fine-tuning, weight distribution and derivative model uses.

A release tag is a reproducible source artifact; it is not, by itself, proof that Sefaria's live content equals that artifact. Next technical test: retrieve only the five relevant CSV rows from the pinned tag, query the exact version from Sefaria using the project's established API contract, compare the five segments with deterministic normalization, and save only lengths, hashes and match statuses. Then retrieve Wikisource revision IDs at the 2026-12-07 cutoff. No page images are needed for these textual checks.

## 6. Decision and safety invariants

- Five MAM Tanakh candidates retain decision `pending`.
- The full source queue remains **15 pending, 0 approved, 0 rejected**.
- No corpus membership or dataset split changed.
- No SFT/LoRA, optimizer/adapter, model-weight update, or training execution is authorized by this report.
- Blind remains unopened.
- Main, production, and merge remain untouched.

Recorded: 1 January 2027.


## 7. Verified Wikisource download manifest at the 2026-12-07 MAM refresh

A repository commit query for `in/mam-ws/A1-Genesis.json` identified the exact source refresh commit:
- Repository: `bdenckla/MAM-basics`
- Commit: `ca74c042e72c1af7d81b09a4f624bbae7fd34296`
- Timestamp: `2026-12-07T22:30:14Z`
- Commit message: `Refresh MAM from Wikisource`
- Its commit message says it checked revisions for 929 chapters and 36 declared special pages; 927 other chapters and all special pages matched the mirror, with two explicitly described source edits in Genesis 13:3 and Exodus 28:28.
- The commit updated `in/mam-ws-revisions.json` and the raw chapter mirror. The manifest file content blob is `a043a0a8c51fd9b00863f9a170848c6ceb86e911`.

The five exact MAM source chapter pages are in the manifest at this commit:

| Candidate | Downloaded Wikisource revision | Page ID | Manifest SHA-256 |
|---|---:|---:|---|
| Genesis 31:39 | 2987618 | 236060 | `8d41d6026a5a487f32866ffa263dd3519c0d2d33f9caa3dd53bb8eaec2f0fb18` |
| Genesis 1:3 | 2987209 | 235906 | `23515646005d6fcc38bd7cae939859706ab965fb291363fe27a7e197a14ddeb0` |
| Isaiah 11:14 | 2987929 | 237320 | `e5aef388bfdb9d9ac07e90a7be144aa89f81f9c0d71589c6073fce8e832f0da0` |
| Jeremiah 38:10 | 2988022 | 237718 | `0f9c75c87494fa2176f2ad8590aa65d7b45d66c215b86fbe1c346b9a58abd4b3` |
| Ezekiel 27:11 | 3007130 | 237882 | `dde6308cd9245bcb3318a373ff06ec9517a579ee72481331aec9304e72f17aec` |

For four chapters, the pinned December 7 revision equals the latest revision in the previously retrieved live page history. Ezekiel 27 differs: the release snapshot uses revision 3007130, while a later visible page history showed revision 3108306 on 14 December 2026. The December 7 revision is therefore the relevant source revision for the release, not the current revision.

This closes the historical page-revision identification gap for the five MAM rows at the declared download date. It does not yet prove that the five exact live Sefaria passages are loaded from the tagged CSV; the hash-only CSV-versus-live-API comparison is a separate workflow. The precise 2026-12-14 release tag remains the export artifact; the 2026-12-07 refresh commit and `in/mam-ws-revisions.json` manifest provide its source-page provenance.


## 8. Exact live Sefaria comparison completed

Workflow `53149628542` completed successfully. The five exact CSV rows in tag `mam-for-sefaria-2026-12-14` were compared with the live Sefaria v3 response for the single exact version title and with the preserved pending source text:
- 5/5 CSV-to-live exact matches.
- 5/5 CSV-to-preserved-source exact matches.
- 5/5 live-to-preserved-source exact matches.
- All responses HTTP 200; exactly one matching version title; license `CC-BY-SA`; source URL equal to the CSV source URL.
- Raw SHA-256 of each extracted CSV passage exactly equals the live API text and preserved source text. Normalization was NFC + whitespace folding only; niqqud, taamim and punctuation were retained.
- No passage text was persisted or printed.

Report: `MAM_TAG_LIVE_SEFARIA_COMPARISON_2027-01-01.md`; evidence JSON: `MAM_TAG_LIVE_SEFARIA_COMPARISON_EVIDENCE_2027-01-01.json`; artifact 18406160468, ZIP SHA-256 `5e0db0968cff923dae6da8d7379ed78e3c882e6ea6af2c9e000671f4ad87645f`.

This closes text identity for these five tested segments. It does not prove that all 39 CSV files were loaded or independently document the manual import event. The separate CC-BY-SA 4.0 assessment for model training/weights remains pending. All five MAM source decisions remain pending.
