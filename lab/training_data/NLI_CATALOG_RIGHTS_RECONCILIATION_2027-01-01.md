# NLI catalog rights reconciliation — 1 January 2027

Branch: `torah-track1-sft-rights-20270101`  
Scope: read-only catalog and rights-record investigation for the existing four Yerushalmi candidates and the Shulchan Aruch Orach Chayim candidate.  
No source decision, dataset membership, or training permission is changed by this report.

## 1. Yerushalmi — Guggenheimer edition

### Verified catalog facts
- Sefaria's exact version metadata for all four pending Yerushalmi references points to NLI item alias `NNL_ALEPH001901012`, with version title `The Jerusalem Talmud, edition by Heinrich W. Guggenheimer. Berlin, De Gruyter, 1999-2015` and Sefaria API license value `CC-BY`.
- Opening the NLI alias resolves to canonical catalog record `NNL_ALEPH990019010120205171`.
- The NLI record title is `The Jerusalem Talmud`; the subtitle/attribution shown on the NLI page identifies the edition, translation and commentary by Heinrich W. Guggenheimer.
- The NLI usage section on that canonical record states: `כפוף לזכויות יוצרים – אין רישיון שימוש`; the page also says the item is subject to copyright and requests that users obtain a license from the rightsholder where required.
- Sources:
  - NLI alias: https://www.nli.org.il/he/books/NNL_ALEPH001901012/NLI
  - NLI canonical record: https://www.nli.org.il/he/books/NNL_ALEPH990019010120205171/NLI

### Interpretation and remaining gap
The Sefaria version metadata and the NLI catalog usage notice are different records/claims. The version's `CC-BY` field does not, by itself, establish that the underlying 1999–2015 published edition, translation, commentary, or a particular scan is licensed under the same terms. Conversely, the NLI item-level notice does not by itself establish the scope of rights in Sefaria's independently supplied digital transcription. The evidence is therefore a material rights/provenance discrepancy, not a resolved legal conclusion.

No direct scan, IIIF manifest, page canvas, printed page locator, or page-to-passage mapping was obtained for the four candidates. The NLI catalog alias-to-canonical redirect is verified, but a link from that bibliographic record to the exact digital page images is not.

**Decision:** all four Yerushalmi candidates remain `pending`. No import or license expansion.

## 2. Shulchan Aruch — Maginei Eretz / Orach Chayim

### Verified catalog facts
- The exact Sefaria version metadata for `Shulchan Arukh, Orach Chayim 117:4` identifies `Maginei Eretz: Shulchan Aruch Orach Chaim, Lemberg, 1893`, license `Public Domain`, and NLI source alias `NNL_ALEPH002084080`.
- The NLI legacy alias resolves to canonical rights/catalog record `NNL_ALEPH990020840800205171`.
- That NLI record is titled `זה שולחן הטהור`; its extended title describes `מגיני ארץ [אורח חיים] עם חמשה ועשרים מפורשים` (Maginei Eretz, Orach Chayim, with twenty-five commentators).
- Its NLI usage section explicitly marks the catalog item `נחלת הכלל – שימוש חופשי` and says the item was identified as Public Domain, including use for commercial purposes subject to law.
- The record identifies Yosef Karo and has a subject tag for Shulchan Aruch, Orach Chayim.
- Sources:
  - NLI legacy alias: https://www.nli.org.il/he/books/NNL_ALEPH002084080/NLI
  - NLI canonical rights record: https://www.nli.org.il/he/books/NNL_ALEPH990020840800205171/NLI
  - NLI MARC/source record surfaced by the catalog: https://merhav.nli.org.il/primo-explore/sourceRecord?docId=NNL_ALEPH21287224920005171&vid=NLI

### Interpretation and remaining gap
The canonical NLI record provides positive item-level Public Domain evidence for that cataloged item. It does not yet prove that the separate scan object previously recorded as `NNL_ALEPH001157672` is the same physical edition/copy, is linked to this rights record, or is the scan used to generate the Sefaria segment. The catalog's online-reading control did not expose a stable page manifest in the accessible result; a direct manifest/page-canvas mapping was not obtained.

The extended title also confirms that the cataloged volume is a composite edition containing twenty-five commentators. No page-level extraction evidence has yet isolated the exact base Shulchan Aruch text (and any relevant Rema text) from all commentary layers for Orach Chayim 117:4. A book-level Public Domain marker is not a substitute for proving that the data pipeline extracted only the authorized target layer from the correct scan.

NLI's developer documentation explains that its Presentation API manifest can expose the sequence of canvases/pages and rights metadata, and that a book's Canvas represents a page. The required manifest and target page canvases remain unverified:
- https://www.nli.org.il/he/research-and-teach/open-library/presentation-api
- https://www.nli.org.il/he/research-and-teach/open-library/image-api

**Decision:** the NLI catalog Public Domain fact is recorded as supporting evidence, but the Shulchan Aruch candidate remains `pending` until scan identity, page/canvas mapping, and text-layer isolation are demonstrated.

## 3. Required evidence to close these items

### Yerushalmi
1. Obtain the NLI digital object's stable `RecordId` and IIIF manifest, if one exists.
2. Record the manifest's rights metadata and every relevant Canvas/image identifier.
3. Map each of Terumot 11:4:3, Sukkah 2:7:1, Pesachim 6:1:16, and Bava Kamma 5:2:2 to the corresponding printed folio/page and exact edition.
4. Resolve the conflict between the NLI catalog usage notice and the Sefaria `CC-BY` version metadata with rights-holder/source-lineage evidence. Keep Terumot's previously recorded rights note open.

### Shulchan Aruch
1. Prove whether scan object `NNL_ALEPH001157672` is the same edition/copy as canonical NLI rights record `NNL_ALEPH990020840800205171`, or identify the exact scan that is.
2. Obtain the matching IIIF manifest, Canvas identifiers, and relevant printed page images.
3. Map Orach Chayim 117:4 to the exact scan page.
4. Demonstrate deterministic separation of base text and any Rema text from the twenty-five commentary layers; preserve a separate provenance record for every included layer.

## 4. Project decision and safety invariants

- The fifteen original source decisions remain: **15 pending, 0 approved, 0 rejected**.
- The four Yerushalmi records and the Shulchan Aruch record discussed here remain pending.
- No new source is imported and no source-specific permission is broadened.
- This report does not authorize SFT, LoRA, model-weight updates, optimizer/adapter creation, or training.
- Blind remains unopened; no blind quality gate is passed.
- Only the Track 1 research branch is updated. Main, production, and merge remain untouched.

Recorded: 2027-01-01.


## 5. IIIF Manifest attempts and NLI API availability — 1 January 2027

The Track 1 workflow `53146404303` completed all five matrix jobs successfully. Each job ran the probe unit tests, requested a metadata-only Presentation API manifest, and uploaded its result. No page image was requested or downloaded.

| Attempted identifier | Role | HTTP result | Artifact ID |
|---|---|---:|---:|
| `NNL_ALEPH001901012` | Yerushalmi legacy alias | 403 | `18403927678` |
| `NNL_ALEPH990019010120205171` | Yerushalmi canonical record | 403 | `18404002787` |
| `NNL_ALEPH001157672` | Shulchan Aruch scan-object candidate | 403 | `18404437553` |
| `NNL_ALEPH002084080` | Shulchan Aruch legacy alias | 403 | `18404491579` |
| `NNL_ALEPH990020840800205171` | Shulchan Aruch canonical rights record | 403 | `18404272985` |

All five results report:
- `manifest_bytes_downloaded=false`
- `page_images_downloaded=false`
- `training_authorized=false`
- `dataset_created=false`
- `model_weights_changed=false`

### Correct interpretation of the 403 responses

The NLI developer homepage currently displays an explicit notice that its API infrastructure is undergoing significant upgrades and that all services/content on that developer site are unavailable until the new service is brought online:
https://nli-dev.webflow.io/

The NLI Presentation API documentation separately says that a 403 may be returned when access is denied due to copyright restrictions, while the manifest, when available, is expected to include rights metadata and the page-level Canvas sequence:
https://nli-dev.webflow.io/presentationapi

Because the library's developer site currently announces general API unavailability, these five 403 responses cannot be attributed to per-item copyright restrictions, nor do they prove that a scan or digital object does not exist. They are a technical access blocker. The catalog pages remain accessible independently of the IIIF API.

### Follow-up

- Retain all five outcomes as `api_unavailable_403`, not as copyright refusals or missing-item findings.
- Retry the metadata-only manifest lookup after NLI announces that the upgraded APIs are available, or obtain a stable RecordId/manifest directly from NLI staff/catalog support.
- Do not download images or infer page mapping until a valid manifest and rights metadata are obtained.

This result adds no source approval and does not change the pending decisions.


## 6. Current official Presentation API routes and recheck plan — 2 January 2027

The official NLI Presentation API documentation is currently accessible on the NLI domain:
https://www.nli.org.il/he/research-and-teach/open-library/presentation-api

It documents two distinct IIIF Presentation 2 manifest address patterns:
1. Primary: `http://iiif.nli.org.il/IIIFv21/{RecordId}/manifest`. The documentation says the `RecordId` is returned by the NLI Search API in its `RecordId` field.
2. Secondary: `http://iiif.nli.org.il/IIIFv21/DOCID/{DOCID}/manifest`. The `DOCID` is the Primo identifier supplied by Search API under `Identifier`.

This matters because the earlier 1 January workflow tested only the HTTPS DOCID form. It did not test the documented primary RecordId route or the documented HTTP scheme. The catalog strings in this project's source ledger are Primo/NLI identifiers; they are therefore treated as unverified RecordId candidates until a Search API response or NLI confirmation maps them to a RecordId.

A new Track 1 probe and workflow have been added. For each of the five existing NLI identifiers, it tests the HTTPS and HTTP variants of both documented routes, records the response and redirect status, and, only if a valid manifest is returned, extracts manifest metadata and Canvas/page locators. The probe does not request image bytes. Every output explicitly keeps `record_id_verified=false`, `page_images_downloaded=false`, `training_authorized=false`, `dataset_created=false` and `model_weights_changed=false`.

The Search API documentation states that an API key is required for Search API access. No verified RecordId-to-catalog mapping is currently recorded for these candidates. If direct manifest attempts remain unavailable, the next authoritative fallback is to obtain the Search API RecordId (using an authorized API key) or request the exact Manifest URL/RecordId from NLI staff. A catalog alias or successful bibliographic redirect is not a substitute.

The old 1 January reference to a general outage on the former developer-site homepage is retained only as historical context. It is not treated as proof of the present operational state: the active NLI documentation is now accessible, and the new route-matrix run is the relevant current test.

### Rights decisions remain independent of API status

- A returned Manifest and rights metadata could help connect a catalog record to the scanned object and page canvases; it would not by itself resolve all copyright in an edition, translation or commentary.
- HTTP 403 is recorded as an access result, not as a copyright determination, unless item-specific rights metadata or an authoritative NLI statement establishes that reason.
- No page image is to be downloaded until the Manifest and its rights metadata have been reviewed and the relevant scope is documented.


## 7. Live route-matrix results — 2 January 2027

Workflow [53335831598 — success](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53335831598). All five matrix jobs completed successfully; each job first passed the six focused route/fail-closed unit tests, then attempted all four documented URL variants.

| NLI catalog identifier | Candidate RecordId URL (HTTPS + HTTP) | Primo DOCID URL (HTTPS + HTTP) | Result |
|---|---|---|---|
| `NNL_ALEPH001901012` | 404 / 404 | 403 / 403 | No Manifest |
| `NNL_ALEPH990019010120205171` | 404 / 404 | 403 / 403 | No Manifest |
| `NNL_ALEPH001157672` | 404 / 404 | 403 / 403 | No Manifest |
| `NNL_ALEPH002084080` | 404 / 404 | 403 / 403 | No Manifest |
| `NNL_ALEPH990020840800205171` | 404 / 404 | 403 / 403 | No Manifest |

The first two columns are intentionally different tests. The RecordId URLs used the known catalog identifier only as an **unverified candidate**; a 404 there does not prove that the proper RecordId route fails. The DOCID URLs used the Primo identifiers as documented; all four DOCID attempts for every item returned 403. No response contained a Manifest. All five reports retained `record_id_verified=false`, `page_images_downloaded=false`, `training_authorized=false`, `dataset_created=false` and `model_weights_changed=false`.

Artifact/job mapping:
- `NNL_ALEPH990020840800205171`: job `165176760113`, artifact `18480338275`
- `NNL_ALEPH990019010120205171`: job `165176760381`, artifact `18480607267`
- `NNL_ALEPH001901012`: job `165176760414`, artifact `18481092712`
- `NNL_ALEPH001157672`: job `165176760484`, artifact `18480762398`
- `NNL_ALEPH002084080`: job `165176760540`, artifact `18480937031`

### Meaning and next authoritative route

This run establishes that the alternate URL forms were tried and preserves their actual HTTP statuses. It does **not** establish that NLI's service is generally down, that access is denied because of copyright, or that the candidate RecordId strings are correct. The current documentation requires the actual `RecordId` returned by Search API; no API-key-backed Search API result has yet been obtained for these items.

Next action: obtain the five actual `RecordId` values from NLI Search API using an authorized API key, or request the exact Manifest URL/RecordId from NLI. Do not continue guessing from catalog aliases. Once a Manifest is returned, verify Canvas/page mapping and rights metadata before any image request. The four Yerushalmi records and Shulchan Aruch remain pending.


## 8. Numeric Presentation API responses: item identity and rights metadata — 2 January 2027

The official NLI Presentation API documentation shows that the primary route uses a numeric `RecordId`, while the secondary route uses a Primo `DOCID` with its `NNL_ALEPH` identifier. The first Track 1 route-matrix attempt incorrectly placed the full `NNL_ALEPH...` identifier in the numeric route. That test is superseded. A corrected metadata-only probe strips the prefix and tests the numeric candidate, while preserving the full identifier only for the DOCID route.

Workflow [53339324629 — success](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53339324629). All five matrix jobs passed the parser/unit tests and completed their metadata-only requests. The result is materially better than the earlier 404 finding: several numeric routes returned actual IIIF Presentation `sc:Manifest` JSON, with bibliographic metadata and rights URLs, but each returned zero sequences/Canvas pages.

| Original NLI identifier supplied to the probe | Numeric path candidate | Returned Manifest `@id` | Returned title / item identity | NLI Manifest rights metadata | Page mapping |
|---|---:|---|---|---|---|
| `NNL_ALEPH001901012` | `001901012` | `NNL_ALEPH21184496670005171` | The Jerusalem Talmud; edition, translation and commentary by Heinrich W. Guggenheimer; publisher Berlin: W. de Gruyter; 17 volumes | No license — subject to copyright | 0 sequences; 0 Canvases |
| `NNL_ALEPH990019010120205171` | `990019010120205171` | `NNL_ALEPH21184496670005171` | Same Guggenheimer Manifest/record as the previous alias | No license — subject to copyright | 0 sequences; 0 Canvases |
| `NNL_ALEPH002084080` | `002084080` | `NNL_ALEPH21287224920005171` | Maginei Eretz / Orach Chayim, Lemberg; publisher Lemberg: F. Balaban; two volumes | Public Domain — Free Use | 0 sequences; 0 Canvases |
| `NNL_ALEPH001157672` | `001157672` | `NNL_ALEPH21170486230005171` | `שלחן ערוך.`; publisher Jerusalem: Pe'er HaTorah; four volumes | No license — subject to copyright | 0 sequences; 0 Canvases |
| `NNL_ALEPH990020840800205171` | `990020840800205171` | No valid Manifest object returned by this candidate route | HTTP 200 response was not a usable `sc:Manifest`; full DOCID route still returned 403 | No rights metadata from this response | No page mapping |

The two Yerushalmi identifiers resolve through their numeric candidates to the same returned Manifest identity, title, publisher and rights URL. This supplies a direct NLI-side record identity for the Guggenheimer collection and reinforces the previously documented conflict with Sefaria's CC BY 4.0 version metadata. It does not provide a volume/page Canvas map.

The two Shulchan Aruch results must **not** be merged:
- The `NNL_ALEPH002084080` route returns a Manifest titled for the Lemberg Maginei Eretz item, with the Public Domain Free Use rights URL and publisher/format metadata matching the two-volume Lemberg edition.
- The separate `NNL_ALEPH001157672` route returns a Manifest titled `שלחן ערוך.`, attributed to a Jerusalem: Pe'er HaTorah four-volume item, with the NLI no-license / subject-to-copyright rights URL.
- These are distinct returned Manifest IDs. No Canvas pages were present in either Manifest, and no evidence yet proves that the separate Sefaria scan object is the same digital copy or physical edition as the Public Domain Lemberg item.

The guest Search API returned HTTP 429 despite a single combined lookup using the public guest key; the legacy Primo search route returned HTTP 403. The probe therefore leaves `record_id_verified=false` in its machine record: the successful Manifest responses are strong item-identity and rights evidence, but the API's Search API `RecordId` field was not independently retrieved. The full DOCID IIIF route continued to return 403 for each tested identifier.

### Updated source-level decisions

- **Yerushalmi — all four passage candidates remain pending.** NLI's returned Manifest identifies the Guggenheimer edition and explicitly supplies the no-license/subject-to-copyright rights URI. There is no Canvas/page map, and Sefaria's CC BY 4.0 metadata still conflicts with the NLI notice. Do not approve from the Sefaria label alone.
- **Shulchan Aruch Orach Chayim 117:4 remains pending.** There is positive item-level Public Domain evidence for the Lemberg Maginei Eretz catalog/Manifest record, but the separately identified four-volume Pe'er HaTorah scan object carries a no-license/copyright notice and has not been linked to the Lemberg Manifest. The 25-commentary composition and base Shulchan Aruch/Rema layer are still not isolated.
- No images were downloaded, no text was extracted from these Manifests, and no source decision, training permission, dataset or model state was changed.

The next authoritative step is to obtain the exact Search API `RecordId`/Manifest mapping and the digitized object/Canvas association from NLI. Repeating guessed numeric IDs or converting a bibliographic title match into a scan/page match would not close the evidence gap.
