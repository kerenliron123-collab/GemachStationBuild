# Rambam / Torat Emet 363 — license metadata reconciliation
Date: 31 December 2026  
Branch: `torah-ws1-sft-format-20261231`  
Scope: source/license investigation and metadata preflight only. No dataset creation, SFT/LoRA, model loading, or weight update.

## Result

**All four sampled Torat Emet 363 Rambam passages remain blocked for training.** The About-page metadata and two API license fields disagree. The About page's Hebrew source-version label must be kept separate from the English translation's license. The API conflict remains unresolved, and the upstream digital collection terms also identify non-commercial restrictions for books in the relevant category.

No authorization was inferred from the age of the underlying work, from the Public Domain label alone, or from the user's permission to preserve exact source text.

## 1. Exact candidates checked

All references are Hebrew-source version `Torat Emet 363` from `toratemetfreeware.com`:

| Work | Reference | About-page label |
|---|---|---|
| משנה תורה — יסודי התורה | 5:1 | Public Domain |
| משנה תורה — תלמוד תורה | 1:6 | Public Domain |
| משנה תורה — בית הבחירה | 4:1 | Public Domain |
| משנה תורה — עבדים | 1:1 | Public Domain |

Sefaria's About page for the sampled Hebrew source versions identifies:
- Current Version: `Torat Emet 363`
- Source: `toratemetfreeware.com`
- License: `Public Domain`

The same About display separately lists the English translation by Eliyahu Touger (Jerusalem, Moznaim Publications, c.1986–2007) with license `CC-BY-NC`. That is a separate translation entry, not the Hebrew Torat Emet source-version field. The translation license must not be copied to the Hebrew-source record without evidence.

The exact About pages reviewed:
- https://www.sefaria.org/Mishneh_Torah,_Foundations_of_the_Torah.5.1?lang2=en&with=About
- https://www.sefaria.org/Mishneh_Torah,_Torah_Study.1.6?lang=bi&vhe=hebrew%7CTorat_Emet_363&with=About
- https://www.sefaria.org/Mishneh_Torah,_The_Chosen_Temple.4.1?lang=bi&vhe=hebrew%7CTorat_Emet_363&with=About
- https://www.sefaria.org/Mishneh_Torah,_Slaves.1.1?lang=bi&with=About

## 2. API conflict remains real and independently reproduced

For each of the four exact references:
- Sefaria Texts v3 returned the exact reference, Hebrew language, version title `Torat Emet 363`, and version source `toratemetfreeware.com`.
- Sefaria Versions API returned exactly one matching Hebrew row for `Torat Emet 363`, also sourced from `toratemetfreeware.com`.
- Both API endpoints returned license `CC-BY-NC`.
- The manually reviewed Hebrew source-version About label is `Public Domain`.

This is not the same issue as the separate Touger translation row. Nevertheless, both APIs agree with each other and disagree with the Hebrew source-version About label. The conflict is therefore not cleared.

### Important correction to the old probe

The previous probe's `about_page_license` value was hard-coded as `Public Domain`; it did not fetch or scrape the About HTML. The underlying human-reviewed page label remains recorded, but the script description overstated the automation.

The probe is now explicit:
- The About-page license and layer are supplied as manually reviewed configuration evidence.
- The script records the evidence URL and method (`manual_review_of_exact_about_page_not_live_scraped`).
- The separate translation title/license are stored as separate fields.
- The conflict check compares the Hebrew About source-version label to the Hebrew license fields returned by both APIs.
- Missing About evidence fails closed.
- A regression test verifies that a separate CC-BY-NC translation label does not override a Public Domain source-version label.

Files updated:
- `lab/training_data/rambam_sefaria_pd_version_probe.py`
- `lab/training_data/test_rambam_sefaria_pd_version_probe.py`
- `lab/training_data/rambam_sefaria_pd_refs.json`
- `.github/workflows/rambam-sefaria-pd-probe.yml`

## 3. Torat Emet's own published reuse conditions

The Torat Emet rights pages state that the books' rights remain with their respective authors/publishers and distinguish the books by their individual notices. They state that books not marked as Wikisource fall under `CC BY-NC-SA 2.5` for non-commercial use, and that a condition may be waived only with permission from the relevant copyright holders.

Relevant official pages:
- https://www.toratemetfreeware.com/contents/copyrights2.html
- https://www.toratemetfreeware.com/contents/copyrights.html
- https://www.toratemetfreeware.com/contents/FAQ.html

The site also explains that books are added after the team obtains permission from copyright holders, and that permissions may be limited to free, non-commercial dissemination.

**Scope caveat:** the general terms do not, by themselves, establish which specific book-level notice applies to each of the four Torat Emet 363 samples, or establish that any waiver covers commercial ML training. The specific Mishneh Torah entry's own attribution/copyright notice and permission chain still need to be examined. The general published terms are sufficient to prevent treating the source as unconditionally cleared for commercial use.

## 4. Current independent CI result

GitHub Actions:
- Run: https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/52963999567
- Status: `completed / success`.
- Commit: `5fb20d9ea10313198c4fc5b5f30e1066edcab99a`.
- Unit tests passed.
- Four exact references passed the two-API structural checks.
- API calls returned no errors.
- About/API license conflicts: **4/4**.
- Training-authorized candidates: **0**.
- Dataset created: `false`.
- Training started: `false`.
- Model weights changed: `false`.

Evidence artifact:
- Artifact ID: `18329338038`
- Name: `rambam-sefaria-license-conflict-crosscheck`
- ZIP SHA-256: `8c13122ae843b5fc54acdcd48a6526cbaa0aaba565b16054170ddbc71db3884f`
- Local download ZIP CRC: valid.
- Extracted JSON SHA-256: `6ac7e3897851a3c6e6e77ea7398eeabbcc4bfa674f8e6b0413fe4be6302e916b`.

The artifact confirms for all four samples:
- About Hebrew-source label = Public Domain
- About translation label = CC-BY-NC (separate layer)
- Texts v3 = CC-BY-NC
- Versions API = CC-BY-NC
- `license_metadata_conflict=true`
- `training_authorized=false`

## 5. Outreach

A Gmail draft was created to:
- To: `developers@sefaria.org`
- CC: `hello@sefaria.org`
- Subject: `Clarification of conflicting Hebrew license metadata — Torat Emet 363 (Mishneh Torah)`

The draft asks Sefaria to determine whether the API license is incorrectly attributed from the translation, identify the correct Hebrew-version rights evidence, provide version/revision provenance, and direct the project to the authorized source rights holder if necessary.

**The draft has not been sent.** No permission request to the original Torat Emet rights holders has yet been submitted because a verified direct contact/authorized rights-holder route has not been established.

## 6. Decision and next conditions

Keep all four entries:
- `status=pending`
- `training_authorized=false`
- `dataset_imported=false`
- `model_weights_changed=false`

Before any of these entries could be considered for training:
1. Sefaria must resolve the About/API discrepancy or provide the authoritative version-level license and revision evidence.
2. The exact Torat Emet book entry and rights notice must be identified.
3. The relevant copyright holder(s) must confirm, in writing, the scope required by the project: copying into an SFT corpus, SFT/LoRA, model-weight updates, commercial use, model/weight distribution, and required attribution/ShareAlike notices.
4. The permission must be tied to the exact source/version and a source-text hash.
5. A separate rights review must record the evidence. No change of status based on an automated label alone.

If the exact work remains under a non-commercial license and the rights holder does not grant an explicit waiver, exclude it from a commercial-training corpus.

## 7. Training boundary

No data from these Rambam samples has been added to the Tanach.us bundle or any Train/Validation/Test partition. No blind material was opened. No SFT/LoRA or model-weight update was performed. This report and code changes are isolated to the research branch; `main` and production remain untouched.
