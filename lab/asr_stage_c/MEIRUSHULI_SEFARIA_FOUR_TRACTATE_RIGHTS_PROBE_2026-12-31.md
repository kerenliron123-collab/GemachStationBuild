# Meirushuli Tosafot — four-tractate Sefaria Vilna rights probe

Date: 31 December 2026  
Research branch: `torah-ws4-asr-editor-quality-20261230`  
Workflow: [GitHub Actions run 53030122213](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53030122213) — success  
Artifact: `sefaria-tosafot-vilna-reference-probe-53030122213`, ID `18356536942`, SHA-256 `9966fd9cf071d89574b782052e475842405bf00fdbf89fc2117c4cbdb78d9247`.

## Verified version metadata

The Sefaria version-metadata API returned HTTP 200 for all four Tosafot indexes. Each returned a Hebrew `Vilna Edition` version, source NLI catalogue record `NNL_ALEPH001300957`, and a `Public Domain` license label.

| Sefaria index | HTTP | Hebrew version | Source | License |
|---|---:|---|---|---|
| `Tosafot_on_Shabbat` | 200 | Vilna Edition | NLI `NNL_ALEPH001300957` | Public Domain |
| `Tosafot_on_Eruvin` | 200 | Vilna Edition | NLI `NNL_ALEPH001300957` | Public Domain |
| `Tosafot_on_Pesachim` | 200 | Vilna Edition | NLI `NNL_ALEPH001300957` | Public Domain |
| `Tosafot_on_Berakhot` | 200 | Vilna Edition | NLI `NNL_ALEPH001300957` | Public Domain |

This is evidence for the identified Hebrew Vilna version only. It does not transfer to translations, modern annotations, explanatory layers, or audio recordings. It is a project metadata/rights screen, not a complete legal opinion or project-side training authorization.

## Exact segment probe already closed

The Pesachim sample `תוס_פסחים_3_מט_א_ושורפו_לפני_הבירה.ogg` was independently resolved to canonical Sefaria ref **Tosafot on Pesachim 49a:5**. Dot and colon URL notations returned the same canonical ref and identical Hebrew-payload SHA-256. See [single-file technical QA](MEIRUSHULI_PESACHIM_49A_5_TECHNICAL_QA_2026-12-31.md).

The other three tractates have version-level rights verification, not yet exact candidate-to-segment references. The crosswalk workflow added in this branch is designed to test a bounded sample of up to 25 transcript-marker candidates per tractate. It parses the daf/side/incipit from each filename, locates a page-level segment, then separately requests the proposed canonical segment and checks the incipit and that segment's own Vilna/NLI/Public Domain metadata.

## Guardrails

- No audio was downloaded or played by this version probe.
- No transcript text was saved; the existing Pesachim reference text is represented by a hash and a locator only.
- No audio/text pair was human-reviewed.
- No data was admitted to Train, Validation, or Test.
- No model inference, weight training, or weight change was performed.
- Wikisource CC BY-SA 4.0 remains a locator only. Do not copy its modern explanatory layer into the Public Domain text lane.

**Decision:** the Public Domain Hebrew Vilna reference route is supported at the version-metadata level for four tractates. Only Pesachim 49a:5 has an exact segment locator so far. All remaining candidate pairs stay pending until the canonical segment and the full spoken recording are human-verified.
