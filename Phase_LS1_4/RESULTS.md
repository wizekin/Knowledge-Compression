# LS-1.4 — Frozen benchmark results

**Status:** completed; leakage-controlled evaluation passed in GitHub Actions.

- Workflow run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52910366750
- Pull request: https://github.com/wizekin/Knowledge-Compression/pull/13
- Dataset version: 1.1.0
- Evaluation report version: 1.1.1
- Source: Open English WordNet 2026 core (2026-edition)
- Source archive SHA-256: `8a53511788bc8c93192bb4abb27a9a0bc257cebe09bfece2a1f6b364d350fb20`
- Dataset SHA-256: `4fdfa28e1ef83a9ef26c08ae47c5165d26dbd73d2a2eced9c9e4cc6a2c0a1f24`

## Frozen sample

| Measure | Value |
|---|---:|
| Eligible machine-derived instances before sampling | 45,963 |
| Frozen evaluation instances | 800 |
| Unique source synsets | 790 |
| Unique target lemmas | 773 |
| Noun / verb / adjective / adverb | 200 each |
| Polysemous / single-sense targets | 400 / 400 |

The sample uses up to 100 cases in each POS × ambiguity stratum, selected deterministically by instance SHA-256.

## Leakage control

The initial preliminary run was discarded because the target example appeared verbatim inside the parent synset gloss used by the scoring methods. Version 1.1 removes every double-quoted example span from all candidate sense glosses before scoring, while retaining the definition text and same-synset members. The underlying LS-1.2 and LS-1.3 scoring rules, weights and thresholds were not changed. A regression test verifies this removal.

## Paired evaluation

Abstentions count as incorrect in the all-instance accuracy column. Selective accuracy is measured only on selected predictions.

| System | Selected | Coverage | Correct selected | Incorrect selected | Selective accuracy (Wilson 95% CI) | All-instance accuracy (Wilson 95% CI) |
|---|---:|---:|---:|---:|---:|---:|
| LS-1.2 | 100/800 | 12.50% | 64 | 36 | 64.00% (54.24–72.73%) | 8.00% (6.31–10.09%) |
| LS-1.3 | 298/800 | 37.25% | 168 | 130 | 56.38% (50.70–61.89%) | 21.00% (18.32–23.96%) |

### By lexical ambiguity

| System | Target type | Selected | Coverage | Selective accuracy | All-instance accuracy |
|---|---|---:|---:|---:|---:|
| LS-1.2 | Polysemous | 40/400 | 10.00% | 40.00% | 4.00% |
| LS-1.2 | Single-sense | 60/400 | 15.00% | 80.00% | 12.00% |
| LS-1.3 | Polysemous | 139/400 | 34.75% | 30.22% | 10.50% |
| LS-1.3 | Single-sense | 159/400 | 39.75% | 79.25% | 31.50% |

### By part of speech

| POS | LS-1.2 coverage | LS-1.2 selective accuracy | LS-1.2 all-instance accuracy | LS-1.3 coverage | LS-1.3 selective accuracy | LS-1.3 all-instance accuracy |
|---|---:|---:|---:|---:|---:|---:|
| Adjective | 11.50% | 69.57% | 8.00% | 33.50% | 47.76% | 16.00% |
| Noun | 22.00% | 77.27% | 17.00% | 60.50% | 65.29% | 39.50% |
| Adverb | 2.50% | 40.00% | 1.00% | 21.50% | 60.47% | 13.00% |
| Verb | 14.00% | 42.86% | 6.00% | 33.50% | 46.27% | 15.50% |

### Paired decision comparison

| Paired outcome | Count |
|---|---:|
| Both systems selected | 94 |
| LS-1.2 selected only | 6 |
| LS-1.3 selected only | 204 |
| Neither selected | 496 |
| Same predicted synset among the 94 jointly selected | 88 |
| Different predicted synset among the 94 jointly selected | 6 |
| Both systems correct | 60 |
| Only LS-1.2 correct | 4 |
| Only LS-1.3 correct | 108 |
| Neither system correct | 628 |

LS-1.3 increased coverage by 24.75 percentage points and made 104 more correct selections on this sample, but its selective accuracy was 7.62 points lower and it made substantially more incorrect selections. On polysemous targets, LS-1.3 selected more often but had lower selective accuracy than LS-1.2 (30.22% versus 40.00%). This is a coverage-versus-selectivity trade-off, not an across-the-board improvement. No statistical significance test was run; the confidence intervals should not be read as a paired significance test.

## Interpretation and limits

- Labels are machine-assigned projections of OEWN's existing example-to-synset links. OEWN is editorially curated; the upstream links inherit that editorial curation. This project performed no human annotation, correction, adjudication or independent semantic validation.
- The examples and labels come from OEWN itself, not an independent natural-language corpus. The evaluation is intrinsic and source-derived.
- Removing quoted examples prevents direct target-text leakage, but does not remove all source overlap or construction bias.
- The 800-case sample is a controlled pilot comparison, not evidence of broad real-world word-sense-disambiguation accuracy.
- The role breakdown uses LS-1.3's own role hypotheses, not independent grammatical gold.
- The run does not establish semantic understanding, external-source fidelity, factual truth, compression advantage or visual-carrier usefulness.
- A separate source audit passed all six WNDB-to-SQLite counts: 127,365 distinct lemmas; 135,338 lemma/POS entries; 185,181 lemma-sense links; 107,535 synsets; 185,133 normalized member rows; 337,692 pointers. Publisher cross-format deltas of 680 words and 10,825 relations remain unresolved.

## Validation

GitHub Actions run 52910366750 completed successfully. Standard-library unittest counts:

| Suite | Passed |
|---|---:|
| Phase 3 | 29 |
| LS-1.1 | 18 |
| LS-1.2 | 7 |
| LS-1.3 | 7 |
| LS-1.4 | 7 |
| LS-1 | 14 |
| **Total** | **82** |

No pytest was used. The run uploaded the frozen JSONL dataset, manifest, evaluation report, SQLite database and integration reports as artifact `LS-1-lexical-semantic-benchmark` (artifact ID 18306509212; retention through 2027-03-31).

## Connection to the visual-carrier objective

This phase supplies a measurable lexical-semantic quality gate before mapping words, senses and roles into typed mathematical structures and natural-image patterns. No image encoding, image decoding or visual usefulness experiment was performed.
