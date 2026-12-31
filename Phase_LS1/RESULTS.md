# LS-1 — Execution results

**Status:** complete for the implemented OEWN 2026 WNDB lexical-index scope; publisher-count reconciliation remains open.

## Execution evidence

- GitHub Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52880368568 — success.
- Python: 3.12.
- Fixture tests: 14 passed, 0 failed.
- Full resource download, checksum verification, WNDB import, SQLite build and artifact upload: succeeded.
- Source archive SHA-256: `8a53511788bc8c93192bb4abb27a9a0bc257cebe09bfece2a1f6b364d350fb20`.
- SQLite size: 68,796,416 bytes.
- SQLite SHA-256: `2834d13249eeadaa0580904dbd6349f5b5d701bd2a23aa1d26d28494a012e4d9`.
- Actions artifact: `LS-1-OEWN-2026-lexical-database`, artifact ID `18294838041`, compressed size 21,972,234 bytes, retained until 30 January 2027.

## Imported counts

| Measure | Observed |
|---|---:|
| Distinct lemma/POS entries | 135,338 |
| Distinct lemmas | 127,365 |
| Lemma-to-sense links | 185,181 |
| Synsets | 107,535 |
| Synset memberships | 185,133 |
| WNDB pointer records | 337,692 |
| Irregular exception mappings | 4,466 |
| Dangling relation targets | 0 |

## Lexical behavior probes

- `bank`: 18 distinct senses returned across noun and verb; no contextual sense selected.
- `dogs` → `dog`: suffix-rule candidate, validated against the lexicon.
- `went` → `go`: source irregular exception.
- `mice` → `mouse`: source irregular exception.
- Token offsets reconstruct the exact original probe string, including whitespace and punctuation.

These are functional probes against the imported lexical resource, not a held-out semantic accuracy benchmark.

## Unresolved source-count discrepancy

The OEWN 2026 repository reports 136,018 words, 107,535 synsets and 348,517 relations for the core edition. The import reproduces the synset count exactly, but its observed distinct lemma/POS count is 135,338 and its WNDB pointer count is 337,692. The count differences are not yet reconciled; they may reflect export/metric differences or importer omissions. Zero dangling relation targets establishes internal pointer integrity, not complete coverage. The database is therefore described as an imported WNDB lexical index, not a verified byte-for-byte reproduction of all publisher lexical records.

## Scope

LS-1 provides normalization, lemma candidate lookup, possible lexical POS, all available senses, sense-bound synonym sets, definitions/glosses, typed relation pointers and irregular morphology exceptions. It does not provide grammatical POS tagging, contextual word-sense disambiguation, sentence parsing, compositional semantics, coreference, factual verification or general semantic equivalence.

The database is an Actions artifact/local build output and is not committed to Git. The report is generated at `Phase_LS1/output/ls1_report.json`.
