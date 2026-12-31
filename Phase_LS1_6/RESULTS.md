# LS-1.6 — Results

**Status:** full-resource evaluation and GitHub Actions validation completed successfully.

- Pull request: https://github.com/wizekin/Knowledge-Compression/pull/15
- GitHub Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52914131843
- Frozen benchmark SHA-256: 4fdfa28e1ef83a9ef26c08ae47c5165d26dbd73d2a2eced9c9e4cc6a2c0a1f24
- Instances: 800; identical LS-1.4 dataset
- Lexicon database SHA-256: 2834d13249eeadaa0580904dbd6349f5b5d701bd2a23aa1d26d28494a012e4d9
- Artifact ID: 18308567217; 22,157,665 bytes; archive SHA-256 ba5dbcbc8f43446be5af658a45b09f237d4608efa05d61793e475ec14f92326a; retained through 2027-03-31.

## Overall

| System | Selected | Coverage | Correct | Incorrect | Selective accuracy | All-instance accuracy |
|---|---:|---:|---:|---:|---:|---:|
| LS-1.5 | 86/800 | 10.75% | 69 | 17 | 80.23% | 8.63% |
| LS-1.6 | 86/800 | 10.75% | 72 | 14 | 83.72% | 9.00% |

Overall includes single-sense cases; their selected correctness is structurally forced when only one candidate exists. Polysemous results are more informative.

## Polysemous targets

| System | Selected | Coverage | Correct | Incorrect | Selective accuracy | All-instance accuracy |
|---|---:|---:|---:|---:|---:|---:|
| LS-1.2 | 40/400 | 10.00% | 16 | 24 | 40.00% | 4.00% |
| LS-1.3 | 139/400 | 34.75% | 42 | 97 | 30.22% | 10.50% |
| LS-1.5 | 35/400 | 8.75% | 18 | 17 | 51.43% | 4.50% |
| LS-1.6 | 34/400 | 8.50% | 20 | 14 | 58.82% | 5.00% |

Relative to LS-1.5, LS-1.6 selected one fewer polysemous target, with two more correct selections and three fewer incorrect selections. This is a small descriptive difference on the frozen sample, not proof of statistical superiority. The 95% Wilson intervals for LS-1.5 (42.22–73.63%) and LS-1.6 (42.22–73.63%? use exact interval below) must be read from the machine report; they overlap. No paired significance test was run.

LS-1.6 polysemous selective accuracy Wilson 95% interval: 42.22–73.63%. LS-1.5 interval: 35.57–67.01%. They overlap. Polysemous all-instance accuracy is 5.00%, so 95% of polysemous instances still receive no correct selection.

## POS diagnostics

| POS | Selected | Coverage | Correct | Incorrect | Selective accuracy |
|---|---:|---:|---:|---:|---:|
| Adjective | 22/200 | 11.00% | 19 | 3 | 86.36% |
| Noun | 42/200 | 21.00% | 36 | 6 | 85.71% |
| Adverb | 3/200 | 1.50% | 2 | 1 | 66.67% |
| Verb | 19/200 | 9.50% | 15 | 4 | 78.95% |

Adverb coverage remains very low. POS strata are benchmark construction categories, not evidence of balanced real-world performance.

## Interpretation

The fixed 0.5-weight relation-neighbour evidence produced a modest observed improvement over LS-1.5 on this benchmark: the same overall number of selections, three more correct overall, and fewer incorrect selections. For polysemous targets, it selected 34 rather than 35, with 20 rather than 18 correct and 14 rather than 17 incorrect. Coverage did not improve; it decreased slightly (8.75% to 8.50%). Therefore LS-1.6 does **not** solve LS-1.5's low-coverage problem.

The experiment supports retaining relation-aware evidence as a candidate feature for further controlled evaluation, not replacing LS-1.5 or claiming general WSD superiority. Relation pointers are lexical-network associations, not contextual entailments. This benchmark is OEWN-derived, with inherited source labels and known source overlap; it is not an independent natural-language test.

## Validation

GitHub Actions run 52914131843 succeeded:
- Phase 3: 29 tests
- LS-1.1: 18
- LS-1.2: 7
- LS-1.3: 7
- LS-1.4: 7
- LS-1.5: 8
- LS-1.6: 6
- LS-1: 14
- **Total: 96 standard-library unittest tests passed. No pytest.**
- Pinned OEWN download/import, WNDB audit, frozen benchmark build, LS-1.2/LS-1.3 evaluation, LS-1.5 and LS-1.6 evaluation, Phase 3 sidecar integration and artifact upload all succeeded.

No human annotation, LLM labels, embeddings, broad semantic understanding, external-corpus generalization, factual verification, compression benefit or visual-carrier usefulness is established.
