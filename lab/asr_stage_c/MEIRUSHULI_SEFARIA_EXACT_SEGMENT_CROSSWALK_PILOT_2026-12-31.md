# Meirushuli — Sefaria exact segment crosswalk pilot (20 candidates)

Date: 31 December 2026  
Branch: `torah-ws4-asr-editor-quality-20261230`  
Workflow: [53031775075](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53031775075) — success  
Artifact: [18358065486](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53031775075/artifacts/18358065486), SHA-256 `cf530a8db59537a9f30555f68e0f539531d15af25095d2431d7e5e5fe74d3289`.

## Method and scope

Input: the completed metadata-only Wikisource crosswalk (3,298 author-subpage candidate rows). The mapper selected 20 rows: five from each of Shabbat, Eruvin, Pesachim and Berakhot, with one candidate per distinct daf/side page. It parsed the daf, side and incipit from each filename, retrieved the Sefaria page, searched the Hebrew Vilna segments, then made a separate canonical segment request for every single proposed segment match. It checked that the individual segment response itself declared `Vilna Edition`, source NLI catalogue `NNL_ALEPH001300957`, and `Public Domain`.

Only filenames, file/page identifiers, version metadata, status flags and SHA-256 hashes were saved. No Hebrew text payload or audio bytes were persisted.

## Result

| Tractate | Candidates checked | Exact segment + per-segment PD metadata | Pending |
|---|---:|---:|---:|
| Shabbat | 5 | 4 | 1 |
| Eruvin | 5 | 5 | 0 |
| Pesachim | 5 | 5 | 0 |
| Berakhot | 5 | 4 | 1 |
| **Total** | **20** | **18** | **2** |

The 18 exact results:

| Commons audio file title | Canonical Sefaria reference |
|---|---|
| `תוס_שבת_2_כז_ב_סד"א_כי_דוקיא_דרבא.ogg` | [Tosafot on Shabbat 27b:1](https://www.sefaria.org/Tosafot_on_Shabbat.27b.1) |
| `תוס_שבת_2_כב_ב_וכי_לאורה_הוא_צריך.ogg` | [Tosafot on Shabbat 22b:2](https://www.sefaria.org/Tosafot_on_Shabbat.22b.2) |
| `תוס_שבת_4_נ_א_בפקורין_ובציפא.ogg` | [Tosafot on Shabbat 50a:8](https://www.sefaria.org/Tosafot_on_Shabbat.50a.8) |
| `תוס_שבת_12_קג_ב_טיתין_פיפין.ogg` | [Tosafot on Shabbat 103b:13](https://www.sefaria.org/Tosafot_on_Shabbat.103b.13) |
| `תוס_עירובין_5_נה_א_פחות_מד'_אלפים_מודדין_מן_היתר.ogg` | [Tosafot on Eruvin 55a:10](https://www.sefaria.org/Tosafot_on_Eruvin.55a.10) |
| `תוס_עירובין_6_סה_ב_דלא_הוה_שוכר.ogg` | [Tosafot on Eruvin 65b:15](https://www.sefaria.org/Tosafot_on_Eruvin.65b.15) |
| `תוס_עירובין_5_נו_ב_משכחת_לה_במתא.ogg` | [Tosafot on Eruvin 56b:7](https://www.sefaria.org/Tosafot_on_Eruvin.56b.7) |
| `תוס_עירובין_10_קא_א_וכן_ביעתא.ogg` | [Tosafot on Eruvin 101a:9](https://www.sefaria.org/Tosafot_on_Eruvin.101a.9) |
| `תוס_עירובין_10_קג_א_יבישה_אפילו_בכלי_שרי.ogg` | [Tosafot on Eruvin 103a:10](https://www.sefaria.org/Tosafot_on_Eruvin.103a.10) |
| `תוס_פסחים_3_מג_א_מאן_תנא_חמץ_גמור_ע"י_תערובת_ונוקשה_בעיניה_בלאו.ogg` | [Tosafot on Pesachim 43a:7](https://www.sefaria.org/Tosafot_on_Pesachim.43a.7) |
| `תוס_פסחים_3_מג_ב_חוץ_מאיסורי_נזיר.ogg` | [Tosafot on Pesachim 43b:12](https://www.sefaria.org/Tosafot_on_Pesachim.43b.12) |
| `תוס_פסחים_1_י_ב_בממוניה_לא_אטרחוהו_רבנן.ogg` | [Tosafot on Pesachim 10b:12](https://www.sefaria.org/Tosafot_on_Pesachim.10b.12) |
| `תוס_פסחים_1_טו_א_מדברי_ר"א_ור'_יהושע.ogg` | [Tosafot on Pesachim 15a:2](https://www.sefaria.org/Tosafot_on_Pesachim.15a.2) |
| `תוס_פסחים_4_נה_ב_ואם_מתיירא_שמא_יגנבו.ogg` | [Tosafot on Pesachim 55b:13](https://www.sefaria.org/Tosafot_on_Pesachim.55b.13) |
| `.תוס_ברכות_לה_א_אחליה_והדר_אכליה.ogg` | [Tosafot on Berakhot 35a:3](https://www.sefaria.org/Tosafot_on_Berakhot.35a.3) |
| `תוס_ברכות_ד_ב_דאמר_רבי_יוחנן.ogg` | [Tosafot on Berakhot 4b:6](https://www.sefaria.org/Tosafot_on_Berakhot.4b.6) |
| `תוס_ברכות_מג_א_כל_אחד_נוטל_ידו_אחת.ogg` | [Tosafot on Berakhot 43a:4](https://www.sefaria.org/Tosafot_on_Berakhot.43a.4) |
| `תוס_ברכות_מד_א_מברך_על_המליח.ogg` | [Tosafot on Berakhot 44a:1](https://www.sefaria.org/Tosafot_on_Berakhot.44a.1) |

## Pending rows

| Commons audio file title | Result |
|---|---|
| `תוס_שבת_8_פ_ב_למימרא_דשיעורא_דר'_יהודה_נפיש.ogg` | No exact incipit substring found among the Sefaria Vilna segments for Shabbat 80b. No segment ref assigned. |
| `תוס_ברכות_נ_א_אבל_אי_אקדימו_ואזמינו_עלייהו_בדוכתייהו.ogg` | No exact incipit substring found among the Sefaria Vilna segments for Berakhot 50a. No segment ref assigned. |

These are deliberately left pending. A filename may contain a variant wording, extra phrase or a recording label that differs from the printed edition; a fuzzy/near match is not silently converted to an exact reference.

## Interpretation and approval status

The 18 results verify a **filename incipit locator to one canonical Sefaria segment** and the Public Domain metadata of that segment's Hebrew Vilna Edition. This is not a word-for-word audio/text alignment, not proof that the whole recording reads only that Tosafot paragraph, and not proof of independent recording or speaker identity.

- Candidate audio rows: 20.
- Exact Sefaria segment locators with per-segment PD metadata: 18.
- Unresolved candidate locators: 2.
- Audio payloads downloaded by this mapping workflow: 0.
- Full listening reviews: 0.
- Blind human audio/text alignment reviews: 0.
- Project rights approvals / training approvals: 0 / 0.
- Train / Validation / Test admissions: 0.
- ASR inference / model training / weight changes: none.

The Commons inventory's CC0/Own-work page metadata is a separate evidence layer; this run did not redownload or re-open each audio page and did not grant project-side training permission. Every candidate remains `tosafot_reading`, candidate-only. The 20 unique Commons SHA-1s and 20 distinct daf pages do not prove 20 independent original recording sessions.

## Next gate

Expand the metadata-only mapping across a larger balanced tranche after this pilot, then review only exact-ref candidates for individual audio-page rights, local SHA-256 after authorized acquisition, full listening, source/recording identity and human alignment with model predictions hidden. Until those separate gates pass, do not add any row to a split or use it for model training/evaluation.
