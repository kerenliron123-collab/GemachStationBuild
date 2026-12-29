# Torah split content-collision audit — historical reproduction

Date: 29 December 2026
Source run: 52008908088
Builder commit: e89ed83c75f5d23682b9a283e6e70e410837a14
Source Artifact ID: 17673027660
Source Artifact SHA-256: 57921420f293958e75f067db32309a98a110836bf7a92b1839f07c89dbb00c3c

## Downloaded split artifacts
- train/validation ZIP Artifact 17934748913; SHA-256 3a8abe7131adf766678430579fc9cb2ad96094e08d4966ddcf1a61bea1dd4fa6.
- blind questions ZIP Artifact 17935556904; SHA-256 48a34c8e38d9e9291c764a91097725e389393b2841be2f75e4029520b43c4f05.
- blind answer-key Artifact 17935272475 was previously checksum-verified for archival provenance, but this audit did not open or use it.

## Reproduction output
| Split | Rows audited |
|---|---:|
| train | 101,539 |
| validation | 12,480 |
| blind reference-lookup excerpt prompts | 12,326 |

| Boundary | Normalized collisions | Raw exact matches |
|---|---:|---:|
| train / validation | 10 | 0 |
| train / blind | 7 | 0 |
| validation / blind | 1 | 0 |
| Total | 18 | 0 |

Within-split normalized duplicate groups: train 35 (35 extra rows), validation 0, blind 0.

The 8 blind collisions correspond to 8 reference_lookup_exact_excerpt questions. The paired reference-only prompts are not counted as text-overlap questions because they contain a locator, not the repeated excerpt.

The audit read the train and validation corpora and blind questions file only. It did not read the answer key, source text mapping, secrets, or model outputs. It did not modify the artifacts or any active workflow. This is a content-overlap audit, not a source-rights approval, citation-verification report, or proof of model quality.
