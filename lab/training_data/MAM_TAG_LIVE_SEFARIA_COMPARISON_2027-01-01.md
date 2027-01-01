# MAM release CSV vs live Sefaria — exact five-segment comparison

Date: 1 January 2027  
Branch: `torah-track1-sft-rights-20270101`  
Workflow: [53149628542 — success](https://github.com/kerenliron123-collab/GemachStationBuild/actions/runs/53149628542)  
Artifact: `18406160468`, ZIP SHA-256 `5e0db0968cff923dae6da8d7379ed78e3c882e6ea6af2c9e000671f4ad87645f`.

## Result

<badge label="5/5 exact matches" color="success"/>

All five candidate passages match across all three independently compared sources:
1. The exact CSV row in the pinned MAM release tag `mam-for-sefaria-2026-12-14`.
2. The single matching version returned by the live Sefaria v3 API.
3. The source text preserved in the project's pending approval/preservation records.

Counts: 5/5 compared, 5/5 CSV-to-live matches, 5/5 CSV-to-preserved-text matches, 5/5 live-to-preserved-text matches, 0 errors. All API calls returned HTTP 200, a single exact `versionTitle`, and the expected `CC-BY-SA` license and matching `versionSource`.

No passage text was saved in the artifact or printed in the logs. The report contains hashes, lengths, version metadata and match flags only.

## Pinned source and release

- MAM tag: `mam-for-sefaria-2026-12-14`.
- Tag object: `21df13d1ad423f5342a15f0d652b88e4a189b0e6`.
- Export commit: `f883a439325ababfbb2b5d7d5eaba317b8f0cecb`.
- Source download commit: `ca74c042e72c1af7d81b09a4f624bbae7fd34296`, dated 7 December 2026.
- Source revision manifest: `in/mam-ws-revisions.json`, blob `a043a0a8c51fd9b00863f9a170848c6ceb86e911`.

| Passage | Wikisource revision at source download | Page ID | Text chars | Exact text SHA-256 |
|---|---:|---:|---:|---|
| Genesis 31:39 | 2987618 | 236060 | 122 | `158c63c167d742e8d63b2cc7b94439c8e9c3a49e3d83e8853d7cbbc5eba5ec13` |
| Genesis 1:3 | 2987209 | 235906 | 49 | `15da9f05ea03b1fbc8f4414eca91856d9951bd98efb5de14cc731fd2bab4a044` |
| Isaiah 11:14 | 2987929 | 237320 | 149 | `b45519fee705f43140925df329a145a33180332a8090991f124c8fb2c7d7ca5c` |
| Jeremiah 38:10 | 2988022 | 237718 | 183 | `0ed576fa8a922cf82f694dfe493862a5b020628a2b1cf1ac62523b3c4e114030` |
| Ezekiel 27:11 | 3007130 | 237882 | 174 | `f4aef05aa831b516e1a651b4b26d05e32fec9dd881435fd0545167ee456d3dc7` |

For the four first items, this pinned source revision equals the most recent revision in the current Wikisource history snapshot. Ezekiel's pinned 7 December revision is 3007130; a later 14 December revision 3108306 is not part of this downloaded source snapshot.

## Comparison method

- Live endpoint: Sefaria `/api/v3/texts/{reference}`.
- Exact version selection: `hebrew|Miqra according to the Masorah`.
- Response format: `text_only`; no missing-segment filling.
- Rate limit: minimum 1.05 seconds between API requests; checked `robots.txt` first.
- Normalization: Unicode NFC and whitespace folding only; preserve niqqud, taamim, punctuation and all other characters. CSV HTML wrappers/entities were decoded before comparison.
- The raw passage SHA-256 matched exactly between CSV text, live Sefaria text and preserved text in all five rows.

## What this closes — and what it does not

Closed for these five rows: exact text equality of the pinned release export, live Sefaria passage and preserved candidate text; version title, source URL and CC-BY-SA metadata match.

Still open:
- This five-row test does not prove all 39 CSV book files were loaded into Sefaria.
- A separate human import receipt was not located. Exact live equality does not prove the physical/manual import event or its provenance.
- CC-BY-SA 4.0 remains subject to a separate review for use in SFT, fine-tuning, model weights and weight distribution; no legal permission is inferred here.
- The source decision stays `pending` until the rights conditions and project-specific approval are closed.

## Safety state

All five MAM rows remain `pending`. The full queue remains 15 pending, 0 approved, 0 rejected. No dataset rows or splits changed. No SFT/LoRA, optimizer/adapter creation, training execution or model weight changes. Blind remains unopened; main/production/merge remain untouched.
