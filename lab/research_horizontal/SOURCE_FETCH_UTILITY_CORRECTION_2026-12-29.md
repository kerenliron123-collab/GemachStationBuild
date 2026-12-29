# Source retrieval utility correction — 2026-12-29

## What was found

A direct review of the committed retrieval utility found two escaping defects:

1. The Git blob header used the two literal bytes backslash and zero instead of the required NUL byte. That makes the pinned Git blob SHA-1 verification fail even when the downloaded books.json is the expected object.
2. Two strings intended to contain line breaks used a literal backslash-n sequence. The dry-run message displayed backslash-n, and the downloaded JSON manifest would have had those literal bytes after the JSON object rather than a normal trailing newline.

## Correction

- Git blob header now uses the actual NUL byte escape: b backslash-zero.
- Dry-run/completion messages and manifest output now use actual newline escapes.
- Exact-version record selection now rejects entries with a missing json_url before listing or downloading.

## Tests

Added lab/research_horizontal/tests/test_fetch_orach_chaim_reference.py.

Local run:
python -m unittest discover -s lab/research_horizontal/tests -v

Result: **4 tests passed**:
- Git blob SHA-1 matches the known Git hash for hello.
- Exact-version filter excludes another edition and places the base text first.
- An incomplete 14-record index is rejected.
- A record without a JSON URL is rejected.

These are offline unit tests. They do not claim that network retrieval, the live export index, the 14 source JSON files, or scan-page alignment were verified in this session.

## Current state and boundaries

- Pinned Sefaria export commit and 14-record index remain unchanged.
- The actual Sefaria JSON files are still not downloaded in this environment.
- No physical-page/text alignment, full overlap audit, OCR hold-out freeze, CER/WER measurement, or training approval has been completed.
- Downloaded source text remains local-only by design and must not be copied to Git or a training set.
- No model weights, training workflows, test data, application/production code, central progress report, or torah-lab-stage-c were modified.
- No paid compute or GPU job was started.

## Next useful step

Run the corrected utility from a machine with network access. First use its dry-run mode; only then explicitly use --download to a new local folder. After retrieval, validate the exact version metadata and individual JSON records, then map a few page regions to the scan and run text-overlap checks before freezing any OCR evaluation set.
