# LS-1 — Execution results

**Status:** complete for the implemented OEWN 2026 WNDB lexical-index and stable synset-ID alias scope; publisher-count reconciliation remains open.

## Execution evidence

- Historical WNDB-only build: GitHub Actions run 52880368568 completed successfully.
- Current fixture suite: **15 passed, 0 failed** in the LS-1 lexical-foundation workflow (run 53286261544, fixture-test step succeeded).
- Full-resource alias validation: PR integration run [53285947549](https://github.com/wizekin/Knowledge-Compression/actions/runs/53285947549) completed successfully; artifact ID `18460504989`.
- WNDB source SHA-256: `8a53511788bc8c93192bb4abb27a9a0bc257cebe09bfece2a1f6b364d350fb20`.
- Matching OEWN YAML source SHA-256: `3b235f5ab39737a4cd9d6decf70369744ebaea66a674db823cc904cdaacf469a`.
- SQLite size: 83,042,304 bytes; SHA-256: `43af28d173ca974c4a7c5bee79e68a8bc3d103b48fbb6ddac91ab5e56e84ddf6`.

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
| Stable OEWN synset-ID aliases | 107,454 |
| YAML lexical senses without a WNDB sense-key mapping | 0 |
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

The database includes a `synset_aliases` table that bridges stable `oewn-...` IDs to WNDB storage keys using official YAML sense keys and `index.sense`; it does not infer the WNDB offset from the numeric suffix. The database is an Actions artifact/local build output and is not committed to Git. The report is generated at `Phase_LS1/output/ls1_report.json`.
