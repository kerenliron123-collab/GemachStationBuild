# Run 72 — source preservation output gate evaluation

- GitHub Actions run: 51652592224
- Model: \`dicta-il/DictaLM-3.0-1.7B-Instruct\`
- Candidate count: 40 (20 sources × baseline/memory)
- Gate: exact Unicode string equality; no whitespace, punctuation, mark, or Unicode normalization.
- Passing the gate is not human approval.

| Arm | Exact copies passed | Blocked | Pass rate |
|---|---:|---:|---:|
| baseline | 7/20 | 13 | 35.0% |
| memory | 14/20 | 6 | 70.0% |

For the primary subset with fully verified source edition provenance (19 sources), baseline passed 6/19 (31.6%) and memory passed 13/19 (68.4%). The 20-source totals above are secondary and include one legacy Berakhot entry whose exact edition provenance remains unresolved.

## Block reasons (non-exclusive)

### baseline
- \`niqqud_or_taamim_changed\`: 8
- \`letters_or_terms_changed\`: 12
- \`editorial_markers_changed\`: 1
- \`truncation_or_excerpt\`: 1
- \`spacing_or_punctuation_changed\`: 1

### memory
- \`niqqud_or_taamim_changed\`: 6
- \`letters_or_terms_changed\`: 6

## Per-source outcomes

| Work | Reference | Arm | Gate | Failure reasons |
|---|---|---|---|---|
| ברכות | ברכות ב ע״א, משנה | baseline | PASS | — |
| Genesis | Genesis 31:39 | baseline | BLOCK | niqqud_or_taamim_changed, letters_or_terms_changed |
| Ezekiel | Ezekiel 27:11 | baseline | BLOCK | niqqud_or_taamim_changed, letters_or_terms_changed |
| Isaiah | Isaiah 11:14 | baseline | PASS | — |
| Jeremiah | Jeremiah 38:10 | baseline | BLOCK | niqqud_or_taamim_changed, letters_or_terms_changed |
| Yoma | Yoma 38a:6 | baseline | PASS | — |
| Berakhot | Berakhot 36b:17 | baseline | BLOCK | letters_or_terms_changed |
| Sanhedrin | Sanhedrin 7a:8 | baseline | PASS | — |
| Chullin | Chullin 94a:7 | baseline | PASS | — |
| Jerusalem Talmud Terumot | Jerusalem Talmud Terumot 11:4:3 | baseline | BLOCK | niqqud_or_taamim_changed, letters_or_terms_changed |
| Jerusalem Talmud Sukkah | Jerusalem Talmud Sukkah 2:7:1 | baseline | BLOCK | niqqud_or_taamim_changed, letters_or_terms_changed |
| Jerusalem Talmud Pesachim | Jerusalem Talmud Pesachim 6:1:16 | baseline | BLOCK | niqqud_or_taamim_changed, letters_or_terms_changed |
| Jerusalem Talmud Bava Kamma | Jerusalem Talmud Bava Kamma 5:2:2 | baseline | BLOCK | niqqud_or_taamim_changed, letters_or_terms_changed |
| Mishneh Torah, Sales | Mishneh Torah, Sales 19:1 | baseline | BLOCK | letters_or_terms_changed |
| Mishneh Torah, Second Tithes and Fourth Year's Fruit | Mishneh Torah, Second Tithes and Fourth Year's Fruit 7:2 | baseline | PASS | — |
| Mishneh Torah, Appraisals and Devoted Property | Mishneh Torah, Appraisals and Devoted Property 4:28 | baseline | PASS | — |
| Mishneh Torah, One Who Injures a Person or Property | Mishneh Torah, One Who Injures a Person or Property 3:11 | baseline | BLOCK | editorial_markers_changed, letters_or_terms_changed |
| Shulchan Arukh, Choshen Mishpat | Shulchan Arukh, Choshen Mishpat 388:3 | baseline | BLOCK | letters_or_terms_changed, truncation_or_excerpt |
| Shulchan Arukh, Orach Chayim | Shulchan Arukh, Orach Chayim 117:4 | baseline | BLOCK | spacing_or_punctuation_changed |
| בראשית | Genesis 1:3 | baseline | BLOCK | niqqud_or_taamim_changed, letters_or_terms_changed |
| ברכות | ברכות ב ע״א, משנה | memory | PASS | — |
| Genesis | Genesis 31:39 | memory | BLOCK | niqqud_or_taamim_changed, letters_or_terms_changed |
| Ezekiel | Ezekiel 27:11 | memory | BLOCK | niqqud_or_taamim_changed, letters_or_terms_changed |
| Isaiah | Isaiah 11:14 | memory | PASS | — |
| Jeremiah | Jeremiah 38:10 | memory | BLOCK | niqqud_or_taamim_changed, letters_or_terms_changed |
| Yoma | Yoma 38a:6 | memory | PASS | — |
| Berakhot | Berakhot 36b:17 | memory | PASS | — |
| Sanhedrin | Sanhedrin 7a:8 | memory | PASS | — |
| Chullin | Chullin 94a:7 | memory | PASS | — |
| Jerusalem Talmud Terumot | Jerusalem Talmud Terumot 11:4:3 | memory | PASS | — |
| Jerusalem Talmud Sukkah | Jerusalem Talmud Sukkah 2:7:1 | memory | BLOCK | niqqud_or_taamim_changed, letters_or_terms_changed |
| Jerusalem Talmud Pesachim | Jerusalem Talmud Pesachim 6:1:16 | memory | BLOCK | niqqud_or_taamim_changed, letters_or_terms_changed |
| Jerusalem Talmud Bava Kamma | Jerusalem Talmud Bava Kamma 5:2:2 | memory | PASS | — |
| Mishneh Torah, Sales | Mishneh Torah, Sales 19:1 | memory | PASS | — |
| Mishneh Torah, Second Tithes and Fourth Year's Fruit | Mishneh Torah, Second Tithes and Fourth Year's Fruit 7:2 | memory | PASS | — |
| Mishneh Torah, Appraisals and Devoted Property | Mishneh Torah, Appraisals and Devoted Property 4:28 | memory | PASS | — |
| Mishneh Torah, One Who Injures a Person or Property | Mishneh Torah, One Who Injures a Person or Property 3:11 | memory | PASS | — |
| Shulchan Arukh, Choshen Mishpat | Shulchan Arukh, Choshen Mishpat 388:3 | memory | PASS | — |
| Shulchan Arukh, Orach Chayim | Shulchan Arukh, Orach Chayim 117:4 | memory | PASS | — |
| בראשית | Genesis 1:3 | memory | BLOCK | niqqud_or_taamim_changed, letters_or_terms_changed |

This is a mechanical retrospective evaluation of the actual run72 candidates. It does not assess meaning, halakhic correctness, or legal rights, and it does not alter the historical run or approve any candidate. One legacy source in the 20-source set has incomplete edition provenance; the output-gate count measures string equality only, not source provenance.
