# Meirushuli Tosafot — Wikisource filename/transcript-marker crosswalk

Date: 31 December 2026  
Branch: `torah-ws4-asr-editor-quality-20261230`  
Workflow: [Actions run 53026174391](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53026174391) — success  
Artifact: `meirushuli-wikisource-crosswalk-53026174391`, ID `18354509790`, SHA-256 `7990fdc725c348c3d032b700969b15e6042840456f2d6967c564bf294f8c7e89`.

## Metadata-only crosswalk result

The workflow reused the complete Commons metadata artifact from run `52961133668` (artifact `18328137625`) and fetched current Wikisource revision metadata/wikitext by the 726 page IDs from Commons global usage. Only booleans, page identifiers, revision IDs/timestamps and site rights metadata were persisted. No audio payloads or transcript text were downloaded or saved.

| Measure | Result |
|---|---:|
| Commons Tosafot audio candidates | 3,457 |
| Candidates linked to an author subpage | 3,298 |
| Unique author Wikisource subpages fetched | 726 / 726 |
| Candidate rows with exact filename stem plus nearby `תמלול` marker | **2,999** |
| Candidate rows with filename stem but no nearby `תמלול` marker | 299 |
| Candidate rows with only a public/other Wikisource usage, no author subpage | 52 |
| Candidate rows with no Wikisource usage | 107 |
| Unique Wikisource pages with at least one exact marker match | 691 |
| Distinct `source_as_listed` values among exact-marker rows | 2,998 |
| Transcript text persisted | No |
| Audio payloads downloaded/listened to | 0 / 0 |
| Local audio SHA-256 values | 0 |
| Human-approved audio/transcript pairs | 0 |
| Project rights approvals / training approvals | 0 / 0 |

The earlier title-based crosswalk attempt did not retrieve usable page revisions; it was discarded. The corrected implementation uses the authoritative page IDs from Commons global usage. The latest run passed the crosswalk unit tests, the metadata download, all 726 page fetches and artifact publication.

## Interpretation and limitations

An exact filename plus a nearby `תמלול` marker is a strong **candidate locator** from an audio file to an item on a Wikisource page. It is not proof that the recording reads that text verbatim, completely, or without modern explanation. No audio was played, and no spoken word was checked. A file may include a reading, a modern explanation, omissions or multiple text layers. The source transcript remains a draft until the full recording is human-reviewed against a separately identified text edition with ASR suggestions hidden.

The crosswalk found 299 further exact filename matches without a nearby marker; keep those pending rather than guessing that the marker is simply missing. A `לא בדוק` marker was present on three unique author pages (20 candidate rows); the absence of that marker on other pages is **not** evidence of human verification.

The Wikisource site rights metadata (`rightsinfo`) reports **Creative Commons Attribution-ShareAlike 4.0** for its text layer. One inspected sample page also explicitly displays this licence in its footer. This is separate from the Commons audio file-page metadata, which reports CC0 1.0 for the 3,457 candidate audio pages. The CC0 audio declaration does not license the Wikisource text, modern explanatory layer, or page compilation. The precise text layer to be used must still be selected and rights-reviewed; where possible, use a separately pinned public-domain classical Tosafot edition rather than copying modern explanatory text. No project reuse decision has been granted for either layer.

Commons SHA-1 uniqueness is file-byte uniqueness, not proof of independent original recording sessions. Re-encodes or alternate takes may have different SHA-1 values. The 33 repeated `source_as_listed` groups from the metadata inventory remain variant-review candidates. The crosswalk must not be used as an independent-recording or speaker count.

## Review-priority queue

A deterministic queue of 100 candidate rows was generated for later human/rights review:
- 25 each from Shabbat, Eruvin, Pesachim and Berakhot;
- exact filename plus nearby `תמלול` marker;
- listed duration between 60 and 600 seconds;
- one row per Wikisource page ID and per source label within this queue.

The queue is only a prioritization aid. Its 100 Commons SHA-1 values and different page IDs do not prove 100 independent original recordings. All rows remain pending and must not enter Train, Validation or Test until rights, local SHA-256, recording identity, exact text, and full human review pass.

## Artifacts and decisions

The following metadata-only CSV files were generated in the work session and attached to the conversation:
- `MEIRUSHULI_TOSAFOT_TEXT_CROSSWALK_2026-12-31.csv` — full 3,457-row merged inventory.
- `MEIRUSHULI_TOSAFOT_REVIEW_PRIORITY_100_2026-12-31.csv` — 100-row candidate review queue.
- `MEIRUSHULI_TOSAFOT_CROSSWALK_SUMMARY_2026-12-31.json` — summary counts and guardrails.

**Decision:** 2,999 candidate text locators found; 0 audio/transcript pairs approved. Keep the lane as `tosafot_reading`, separate from spontaneous `gemara_shiur`, Daf Yomi `gemara_reading`, Yerushalmi Meir and Tanakh cantillation. Do not download audio or perform inference/training until the audio and reference-text rights decision is closed and the selected text reference is identified.

## Next gate

Obtain a project decision for the paired rights path: CC0 Commons audio plus either (a) a separately pinned public-domain classical Tosafot text, or (b) an explicit approval for the Wikisource CC BY-SA 4.0 text layer and its ShareAlike obligations. After that, acquire only the bounded selected sample, compute local full-file SHA-256, listen to each full recording, verify exact alignment and record blinded human review. No model weights, main/production files or active editor files were changed.


## Alternative classical reference-text route — Sefaria / Vilna Edition

A potentially cleaner reference-text route was identified for the classical Tosafot layer, avoiding the modern Wikisource page and its CC BY-SA 4.0 terms:

- Sefaria's collection page for [Tosafot on Pesachim](https://www.sefaria.org/Tosafot_on_Pesachim) includes Daf 49a and the Tosafot section entries 4, 5, 6, 10 and 17.
- Sefaria's metadata for the same `Tosafot on Pesachim` corpus identifies the current Hebrew version as **Vilna Edition**, source NLI, digitization Sefaria, and license **Public Domain**. A separately inspected Tosafot-on-Pesachim segment page also displays this same version/source/license metadata.
- The Meirushuli sample filename `תוס_פסחים_3_מט_א_ושורפו לפני הבירה` maps at the locator level to the Tosafot section around Pesachim 49a:5 (the second comment is described in a public catalogue as 49a:5:2). This is a strong candidate for a segment-specific cross-reference, but the exact Sefaria segment page and the full file-to-text wording still require verification.

This route is **candidate-only, not yet approved**. Before treating it as the training/reference text:
1. Resolve the exact Sefaria Vilna Edition segment for the selected filename/incipit and capture its canonical ref and version metadata.
2. Compare the full classical text to the source passage and keep all translation/commentary layers excluded.
3. Confirm the source reference version and record its pinned identifier/revision.
4. After audio rights clearance, human-listen to the entire recording and verify complete spoken alignment.

Do not use Sefaria's separately listed English translation or other translation layer. The Public Domain label applies to the identified Vilna Edition text, not automatically to unrelated translations, annotations, modern paraphrases or the audio. This is a promising alternative to the Wikisource CC BY-SA layer; it is not a completed legal sign-off or a replacement for the audio listening gate.

Evidence checked: [Sefaria Tosafot on Pesachim collection and Daf 49a index](https://www.sefaria.org/Tosafot_on_Pesachim); [Sefaria Tosafot on Pesachim segment metadata showing Vilna Edition / NLI / Public Domain](https://www.sefaria.org/Tosafot_on_Pesachim.3b.11.1?lang=en&with=About); [candidate Pesachim 49a:5:2 locator](https://torahlm.org/web/book/Tosafot%20on%20Pesachim/r/49a).


## Four-tractate Sefaria Vilna license probe — 31 December 2026

The Sefaria versions endpoint returned HTTP 200 for all four Hebrew Tosafot indexes — Shabbat, Eruvin, Pesachim and Berakhot. Each exposed the Hebrew `Vilna Edition`, source NLI catalogue record `NNL_ALEPH001300957`, license `Public Domain`. Workflow [53030122213](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53030122213), artifact `18356536942`. This verifies the version metadata only; exact candidate-to-segment mapping and full audio alignment remain pending except for the single Pesachim 49a:5 locator described in the technical-QA report.

A bounded filename-to-Sefaria mapper and unit tests have been added as `map_meirushuli_candidates_to_sefaria.py` and `test_map_meirushuli_candidates_to_sefaria.py`. The associated workflow selects up to 25 transcript-marker candidates per tractate, requests the page-level Hebrew segments, and independently checks any proposed canonical segment. It persists only locators, license metadata, match status and hashes; no full text or audio is persisted. The result is not a training or evaluation manifest.

Full rights-probe note: `MEIRUSHULI_SEFARIA_FOUR_TRACTATE_RIGHTS_PROBE_2026-12-31.md`.


### Completed 20-candidate exact segment crosswalk — 31 December 2026

The bounded Sefaria workflow [53031775075](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53031775075) completed successfully and published artifact [18358065486](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53031775075/artifacts/18358065486), SHA-256 `cf530a8db59537a9f30555f68e0f539531d15af25095d2431d7e5e5fe74d3289`. Full findings and 18 canonical refs: `lab/asr_stage_c/MEIRUSHULI_SEFARIA_EXACT_SEGMENT_CROSSWALK_PILOT_2026-12-31.md`.

- The input was 3,298 candidate rows; the deterministic sample used 20 distinct daf/side pages, five from each of Shabbat, Eruvin, Pesachim and Berakhot.
- 18/20 filename incipits were found in exactly one canonical Sefaria Vilna segment. Each proposed segment was then fetched separately and independently returned Hebrew `Vilna Edition`, NLI source `NNL_ALEPH001300957`, and `Public Domain` metadata.
- Per tractate: Shabbat 4/5; Eruvin 5/5; Pesachim 5/5; Berakhot 4/5.
- Two rows remain `pending`: Shabbat 80b candidate `למימרא דשיעורא דר' יהודה נפיש`, and Berakhot 50a candidate `אבל אי אקדימו ואזמינו עלייהו בדוכתייהו`. No guessed ref is assigned.
- The exact locator result is not a proof of full spoken alignment. Audio payloads downloaded/listened to by this mapper: 0/0; blind human alignment reviews: 0; project training approvals: 0; split admissions: 0; inference/training/weight changes: none.
- Commons CC0/Own-work metadata is a separate layer; this run did not re-open each audio file page or grant project-side authorization. Distinct file hashes and daf pages do not prove distinct original recording sessions.

The first 100-row attempt [53031331223] was cancelled when the workflow was narrowed to this pilot; it yielded no artifact and is not a result. The 20-row pilot has now passed. The next run expands the same method to 25 candidates per tractate, 100 total, while preserving all pending/rights/listening/training guardrails.
