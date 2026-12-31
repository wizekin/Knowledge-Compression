# LS-1.5 — Results

**Status:** completed; full-resource benchmark evaluation and Actions validation passed.

- GitHub Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52913033854
- Pull request: https://github.com/wizekin/Knowledge-Compression/pull/14
- Frozen dataset SHA-256: 4fdfa28e1ef83a9ef26c08ae47c5165d26dbd73d2a2eced9c9e4cc6a2c0a1f24
- Frozen instances: 800 (unchanged from LS-1.4)
- Artifact: LS-1-lexical-semantic-benchmark, ID 18308047286, 22,126,525 bytes; SHA-256 07ad346f215c6be3560f797870341b6c221a67e9bd4a9243597921654ddf94b4; retention through 2027-03-31.
- The evaluator now enforces the exact frozen dataset SHA-256 before running; an additional regression test rejects a different dataset digest.

## Overall results

| System | Selected | Coverage | Correct | Incorrect | Selective accuracy | All-instance accuracy |
|---|---:|---:|---:|---:|---:|---:|
| LS-1.2 | 100/800 | 12.50% | 64 | 36 | 64.00% | 8.00% |
| LS-1.3 | 298/800 | 37.25% | 168 | 130 | 56.38% | 21.00% |
| LS-1.5 | 86/800 | 10.75% | 69 | 17 | 80.23% | 8.63% |

The overall LS-1.5 selective accuracy includes 51 single-sense cases, where only one candidate exists. Those cases are not evidence of contextual disambiguation. The polysemous-only breakdown is the more relevant WSD comparison.

## Polysemous targets only

| System | Selected | Coverage | Correct | Incorrect | Selective accuracy | All-instance accuracy |
|---|---:|---:|---:|---:|---:|---:|
| LS-1.2 | 40/400 | 10.00% | 16 | 24 | 40.00% | 4.00% |
| LS-1.3 | 139/400 | 34.75% | 42 | 97 | 30.22% | 10.50% |
| LS-1.5 | 35/400 | 8.75% | 18 | 17 | 51.43% | 4.50% |

LS-1.5 makes fewer polysemous decisions than either baseline, but its selected decisions have higher observed accuracy: 18/35 (51.43%), compared with LS-1.2's 16/40 (40.00%) and LS-1.3's 42/139 (30.22%). Wilson 95% interval for LS-1.5 polysemous selective accuracy is approximately 35.57–67.01%; LS-1.2's is 26.35–55.40%. These intervals overlap; no paired significance test was run. This is a promising precision/coverage trade-off on this source-derived sample, not proof of general WSD improvement.

## Single-sense targets

LS-1.5 selected 51/400 (12.75%), all correct. Since each target has exactly one candidate in its POS-specific inventory, this result is structurally forced once a selection is made; it must not be interpreted as resolving polysemy.

## Part-of-speech breakdown

| POS | Selected | Coverage | Correct | Incorrect | Selective accuracy |
|---|---:|---:|---:|---:|---:|
| Adjective | 23/200 | 11.50% | 19 | 4 | 82.61% |
| Noun | 42/200 | 21.00% | 35 | 7 | 83.33% |
| Adverb | 3/200 | 1.50% | 2 | 1 | 66.67% |
| Verb | 18/200 | 9.00% | 13 | 5 | 72.22% |

Adverb coverage remains particularly weak. Predicate-role target cases were 38/327 selected (11.62%), with 26 correct and 12 incorrect. These are diagnostic strata based on LS-1.3's own role hypotheses, not independent grammatical labels.

## Interpretation

The contrastive rule suppresses candidate-shared context terms and prevents repeated context terms from increasing scores. On this benchmark it is much more selective than LS-1.3 and has better observed polysemous selective accuracy, but it covers only 8.75% of polysemous targets. It is not a replacement for broad contextual semantics; the result supports retaining it as a conservative candidate scorer/abstention policy for further testing.

No statistical significance test was performed. The benchmark is derived from OEWN examples and inherited synset attachments, not an independent natural-language corpus. No project human annotation or adjudication was performed. No broad semantic understanding, external corpus generalization, factual truth, compression benefit or visual-carrier usefulness is established.

## Validation

GitHub Actions run 52913033854 completed successfully:
- Phase 3: 29 tests
- LS-1.1: 18
- LS-1.2: 7
- LS-1.3: 7
- LS-1.4: 7
- LS-1.5: 8
- LS-1: 14
- **Total: 90 standard-library unittest tests passed. No pytest.**
- Pinned OEWN import, WNDB audit, frozen benchmark build, LS-1.2/LS-1.3 evaluation, LS-1.5 evaluation, Phase 3 sidecar integration and artifact upload all succeeded.
