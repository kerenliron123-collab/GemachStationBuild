# MAM CC BY-SA 4.0 — AI training, model and distribution rights review

Date: 1 January 2027  
Branch: `torah-track1-sft-rights-20270101`  
Scope: rights-risk review for the five verified MAM/Sefaria Tanakh candidate passages. This is a source-rights research note, not legal advice or a final legal opinion.

## 1. Facts established for the five passages

- MAM's data notice identifies the MAM data as CC BY-SA 4.0, distinct from the MAM-basics software code license (GPL-3.0).
- Required attribution is recorded in the source ledger: "ויקיטקסט" in Hebrew with a link to the Hebrew project page; "Hebrew Wikisource" or an equivalent translation with a link in non-Hebrew languages.
- The five exact passage segments match the pinned 14 December 2026 MAM export CSV, the exact live Sefaria version and the preserved project source text (5/5 exact raw SHA-256 matches).
- The live Sefaria response identifies version title `Miqra according to the Masorah`, `CC-BY-SA` and the same source URL as the CSV.
- The source revision IDs downloaded on 7 December 2026 are pinned in `in/mam-ws-revisions.json` from MAM source-refresh commit `ca74c042e72c1af7d81b09a4f624bbae7fd34296`.

These facts close identity and attribution metadata for the five tested passages. They do not resolve every legal question about the downstream model.

## 2. Creative Commons' own AI guidance

Creative Commons states that CC licenses are copyright tools: they communicate permissions where copyright applies. In jurisdictions where copyright exceptions or limitations permit the activity, a CC license does not override those exceptions. The 2026 guidance emphasizes that AI uses may raise questions outside copyright licensing and that a CC license is not a complete tool for those issues.

Creative Commons' AI-training primer separates:
- **Training/data acquisition:** training usually requires copies; whether those copies require permission depends on the applicable jurisdiction, its exceptions and the facts.
- **Memorization/output:** a model may sometimes reproduce copyrightable expression from its training material; outputs that reproduce protected expression can raise separate questions.
- **Attribution and ShareAlike:** BY and SA conditions are generally triggered when the original work or an adaptation is publicly shared. The primer's conservative, risk-minimizing approach recommends attribution to the dataset source and, where models or outputs are based on SA content and publicly shared, using the same CC license for them. Creative Commons expressly describes that approach as conservative and likely to over-comply, not as a definitive finding that every trained model is an adaptation.

Official sources:
- CC License Guidance in the Age of AI: https://creativecommons.org/cc-license-guidance/
- Using CC-Licensed Works for AI Training: https://creativecommons.org/using-cc-licensed-works-for-ai-training-2/
- CC BY-SA 4.0 Legal Code: https://creativecommons.org/licenses/by-sa/4.0/legalcode

## 3. Israel-specific context

The Israeli Ministry of Justice, Legal Counsel and Legislation Department (Civil Law) published an opinion dated 18 December 2022 on uses of copyrighted works for machine learning. It concludes that, except in certain circumstances, use of copyrighted materials for ML is generally permitted under doctrines including fair use, incidental use and, in narrow cases, transient copying.

Its own abstract and text set limits:
- the opinion does not apply to ML outputs;
- it describes an example outside its safe-harbour reasoning: a dataset consisting exclusively of one author's works used to compete with that author in the author's existing markets;
- transient-copying analysis is narrow and depends, among other things, on deletion after training;
- the opinion acknowledges legal uncertainty and the case-specific nature of the analysis.

The opinion is an official Ministry legal position, not a court judgment granting blanket permission for every training project. The ICLG 2027 Israel copyright chapter (published in December 2026) reports that the role of copyright in AI is not addressed specifically in the Israeli Copyright Act and has not yet been resolved in local case law. An Israeli analysis alone also does not determine law in every jurisdiction where training, hosting, distribution or use may occur.

Sources:
- Ministry of Justice opinion: https://www.gov.il/BlobFolder/legalinfo/machine-learning/he/18-12-2022.pdf
- ICLG 2027 Israel chapter: https://iclg.com/practice-areas/copyright-laws-and-regulations/israel

## 4. Source-rights gate for this project

The sources establish that CC BY-SA 4.0 permits reuse subject to attribution and ShareAlike conditions where those conditions are triggered. They do not produce a single certain conclusion about:
1. whether the particular training copies made in the actual compute jurisdiction require copyright permission or fall within an exception;
2. whether, and in what circumstances, a fine-tuned model, adapter, checkpoint or weight file would be an adaptation of the MAM text;
3. whether publicly distributing those artifacts or outputs would trigger ShareAlike;
4. how the project should implement attribution, modification notices and reciprocal licensing if the conservative approach is adopted;
5. whether every contributor/rightsholder relevant to the MAM data had authority to license all included components.

For a clean project gate, keep the five MAM decisions as `pending` until one of the following is documented:
- a written permission/addendum from the relevant rightsholder(s) that expressly addresses use in AI/ML training, fine-tuning, adapters/checkpoints/weights, distribution and attribution/ShareAlike; or
- a project-specific written legal determination addressing the jurisdictions of acquisition, training, hosting and distribution, the source rights chain, and the status of the resulting artifacts.

A general statement that a source is CC BY-SA 4.0, or the Israeli Ministry opinion in isolation, is not recorded as approval for this project's weight training or public distribution.

## 5. Operational conditions to preserve even if another legal basis is relied upon

- Keep the exact source and contributor lineage, attribution text and CC BY-SA URL in the source manifest.
- Preserve the pinned MAM release tag, CSV row hashes and live Sefaria comparison evidence.
- Track any text cleaning/normalization as a modification, with exact processing metadata.
- Keep source-level and output-level testing distinct; test model outputs for substantial verbatim reproduction before any public release.
- Do not assume that private training, adapter creation, weight release and public output have identical legal treatment.
- Maintain the existing fail-closed source gate until the matter is resolved.

## 6. Decision

**All five MAM passages remain `pending` for training authorization.**  
The source identity check passed 5/5; the license-rights gate is not yet closed. This note authorizes no SFT/LoRA run, optimizer/adapter creation, weight update, or model distribution.

Full queue: 15 pending, 0 approved, 0 rejected. Blind remains unopened.


## 7. Separate assessment by type of use — 2 January 2027

The project must not collapse the following questions into one generic "license passed" flag.

| Use category | What the evidence supports | What it does not settle |
|---|---|---|
| Reading and retaining the source text internally | The five exact candidate passages are traceable to the pinned MAM release, its declared CC BY-SA 4.0 data license and the matching live Sefaria version. | It does not establish that every copy, source contribution or upstream component is owned/licensable by the person who published the notice. |
| Reproducing or redistributing the text | CC BY-SA 4.0 provides a license to reproduce and share the licensed material, subject to attribution, license notice and applicable ShareAlike requirements for shared adapted material. The recorded Hebrew/non-Hebrew attributions must be preserved. | A downstream redistribution cannot omit license/attribution conditions merely because the text was used for model development. It is not a public-domain grant. |
| Making training copies and training | If permission is required, the declared CC license may be a relevant permission basis; applicable copyright exceptions may also matter depending on the countries and facts of acquisition, copying, training and hosting. | The license label alone is not a project-specific determination that every training copy is authorized in every jurisdiction. The Israeli Ministry of Justice opinion is a government legal position on ML use, not a court ruling or a blanket clearance for this project's model outputs or artifacts. |
| Creating adapters, checkpoints or model weights | The source material and CC BY-SA terms are identified. The model can separately be tested for memorized or substantially reproduced source expression. | The materials reviewed do not conclusively establish that every resulting adapter/checkpoint/weight file is, or is not, an adaptation of the MAM text. |
| Publicly distributing models, weights or outputs | Public distribution is a separate act from private preparation/training and must be evaluated separately, including whether an artifact or output reproduces protected expression. | Creative Commons' AI guidance describes applying the same ShareAlike license to publicly shared models/outputs based on SA material as a conservative, risk-minimizing approach; it expressly does not establish that every model is legally an adaptation. It is not a substitute for a project-specific legal determination. |

### Legal sources reviewed and scope

- CC BY-SA 4.0 legal code: the license grants reproduction/sharing of licensed material and creation/sharing of adapted material; ShareAlike conditions apply when adapted material is shared. The definition of adapted material depends on whether the change would require permission under copyright law: https://creativecommons.org/licenses/by-sa/4.0/legalcode
- Creative Commons AI training guidance: explains training-copy, memorization, attribution and ShareAlike risk, and labels its recommendation as a conservative approach that may over-comply: https://creativecommons.org/using-cc-licensed-works-for-ai-training-2/
- Israeli Ministry of Justice opinion of 18 December 2022: discusses copyright exceptions for some machine-learning uses, but explicitly does not resolve rights in ML-based products/outputs and describes case-specific limits: https://www.gov.il/BlobFolder/legalinfo/machine-learning/he/18-12-2022.pdf

### Decision remains unchanged

- **Five MAM candidates: pending for project training and model/weight distribution.**
- Source-text identity: closed for the five compared passages only (5/5 exact).
- Text license metadata and requested attribution: recorded.
- Rights-holder authority/chain and the treatment of training copies, adapters, weights and public distribution: not closed.
- No SFT/LoRA execution, adapter/checkpoint/weight creation or weight distribution is authorized by this review.
