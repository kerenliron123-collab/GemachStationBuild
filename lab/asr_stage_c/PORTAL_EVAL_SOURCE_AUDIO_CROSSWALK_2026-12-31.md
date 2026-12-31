# Portal Eval source filename to original audio crosswalk
Date: 31 December 2026
Repository: `kerenliron123-collab/GemachStationBuild`
Research branch: `torah-ws4-asr-editor-quality-20261230`
Status: `SOURCE_ENTRY_ID_DERIVATION_VERIFIED; 74_GROUPS_HAVE_EXPLICIT_SOURCE_CODE_AUDIO_TEMPLATE; ALL_RECORDING_HASHES_PENDING`

## What was inspected

The public source repository associated with the dataset curator was inspected read-only:

- Repository: [shaiengel/aligner](https://github.com/shaiengel/aligner)
- Current `main` commit: [`2d86702ef0a543570b588ae2369d87c872c9e9d2`](https://github.com/shaiengel/aligner/commit/2d86702ef0a543570b588ae2369d87c872c9e9d2), 5 August 2025.
- Dataset preparation code: [`align/handler/prepare_data_whisper.py`](https://github.com/shaiengel/aligner/blob/2d86702ef0a543570b588ae2369d87c872c9e9d2/align/handler/prepare_data_whisper.py).
- Dataset audio serialization: [`align/services/create_dataset.py`](https://github.com/shaiengel/aligner/blob/2d86702ef0a543570b588ae2369d87c872c9e9d2/align/services/create_dataset.py).
- Source text acquisition / tractate inventory: [`get_files.py`](https://github.com/shaiengel/aligner/blob/2d86702ef0a543570b588ae2369d87c872c9e9d2/get_files.py).
- Excluded local data directories: [`.gitignore`](https://github.com/shaiengel/aligner/blob/2d86702ef0a543570b588ae2369d87c872c9e9d2/.gitignore).

This is the dataset-curator account's public preparation source, not an independently supplied recording registry. It is useful provenance evidence, but does not expose the original audio files themselves.

## 1. Entry ID derivation — verified for all pending groups

The public preparation code does all of the following:

- Creates the MP3 path using `audio_repo + audio_file_template.format(index)`.
- Creates the SRT path using `doc_repo + doc_file_template.format(index)` with the **same index**.
- Sets `source_id` to `doc_file_template.format(index)`.
- Sets `source_entry_id` to `uuid.uuid5(uuid.NAMESPACE_DNS, doc_file_template.format(index))`.

The dataset serialization code stores `audio.path` as the same `source_entry_id`, while `metadata.source` is the source SRT identifier and `metadata.entry_id` is that generated UUID. Thus `audio.path` / `entry_id` is a derived source-entry key, not an audio-content hash.

I recomputed UUID5 using each exact SRT basename in the 121-group worklist:

| Check | Result |
|---|---:|
| Pending source groups | 121 |
| Groups whose listed entry IDs exactly equal UUID5(NAMESPACE_DNS, source SRT basename) | 121 |
| Mismatched groups | 0 |
| Pending Eval rows | 157 |

This verifies the source-entry identifier generation across every pending group. It does not independently identify the audio bytes or establish recording uniqueness.

## 2. Original audio path templates explicitly present in public source

The public generator includes exact paired SRT/MP3 templates for five series:

| Prefix | Audio directory in generator | MP3 filename template | Pending groups | Pending rows |
|---|---|---|---:|---:|
| `01_BR` | `repo_audio\brachot` | `Bsafa_Brura-01_BR-{}.mp3` | 14 | 22 |
| `02_SB` | `repo_audio\shabat` | `Bsafa_Brura-02_SB-{}.mp3` | 25 | 31 |
| `03_ER` | `repo_audio\eruvin` | `Bsafa_Brura-03_ER-{}.mp3` | 14 | 20 |
| `04_PS` | `repo_audio\psachim` | `Bsafa_Brura-04_PS-{}.mp3` | 9 | 10 |
| `06_YM` | `repo_audio\yoma` | `Bsafa_Brura-06_YM-{}.mp3` | 12 | 19 |
| **Total explicit** | | | **74** | **102** |

For these 74 groups, the source code establishes the filename pairing rule: same series and numeric index, with the SRT suffix mapped to the MP3 suffix, under the listed local audio directory. It does not establish that a particular file is currently present or that its bytes are distinct from every other source recording.

## 3. Seven series lacking an explicit public MP3 template

The pending worklist also contains 47 groups / 55 rows from these prefixes:

- `07_SK`: 9 groups / 10 rows
- `08_BZ`: 10 groups / 13 rows
- `09_RH`: 7 groups / 7 rows
- `10_TN`: 9 groups / 11 rows
- `11_MG`: 6 groups / 7 rows
- `12_MD`: 3 groups / 4 rows
- `13_HG`: 3 groups / 3 rows

The source code contains these names in the SRT/source metadata patterns and the separate tractate inventory, but the inspected public generator snapshot does not define the corresponding `audio_repo` and `audio_file_template` pairs. A basename made by replacing `.srt` with `.mp3` is retained as a **candidate naming convention only**, not an authoritative path. No directory is guessed.

## 4. Original audio files are not in the public code repository

The inspected `.gitignore` excludes `repo*/` and `output_repo/`. The repository tree contains the preparation code but not the original local audio/SRT data directories. Consequently, no original MP3 file could be checked for existence, duration, or SHA-256 in this pass.

The dataset card describes each row as a 30-second audio slice and `metadata.seek` as its offset in the original source audio. This confirms that multiple rows may point into the same source recording; it does not provide the complete original recording file or hash. Dataset card evidence: [Daf Yomi Whisper dataset](https://huggingface.co/datasets/portal-daf-yomi/daf-yomi-talmud-whisper-training).

## 5. Updated decision

The previous filename-alias audit remains valid: 280 rows / 205 groups are exact overlap with the old data; 157 rows / 121 groups remain unmatched at the source-name level.

This new source-code evidence resolves part of the provenance question, but it does **not** prove 20 independent recording hashes:

- 121/121 source-entry IDs are now explained by the producer's UUID5 algorithm.
- 74 groups / 102 rows have an explicit source-code SRT-to-MP3 filename/path template.
- 47 groups / 55 rows still lack an explicit public audio path template.
- Original MP3 bytes available for verification: 0.
- New local audio SHA-256 values: 0.
- New source-level rights approvals: 0.
- New human-verified blind references: 0.
- New independent recordings admitted to the fresh test: 0.

All 121 groups remain pending for recording-level identity. A path/template or unique filename is not a content hash and cannot exclude duplicate recordings under different names.

## 6. Next safe step

Request the dataset owner's authoritative mapping or a rights-cleared source package containing, for every candidate:

1. exact SRT filename and source-entry UUID;
2. canonical original audio asset identifier and MP3 path;
3. source creator / recording attribution and item-level reuse permission;
4. original audio SHA-256.

Only after per-recording rights clear, obtain the selected original MP3s through an authorized route and calculate hashes locally against the full old 434-source hash inventory. Do not use the 30-second dataset chunks as if they were the original full-recording hashes.

No audio/transcript bytes were fetched in this audit. No inference, training, model-weight change, production edit, main update, merge or deployment occurred.
