# Lexical-Semantic Track — Current State and Evidence

**Last updated:** 31 December 2026  
**Status:** LS-1.2 through LS-1.6 and LS-EVAL-1 are implemented and validated on the consolidated branch. Their pull requests (#11–#16) remain open and unmerged; these additions are not yet part of `main`.

## Purpose and priority

The lexical-semantic (LS) track improves the system's ability to identify lexical candidates, use sentence context, preserve ambiguity, and represent evidence before further optimization of the downstream mathematical/PBM/natural-image carrier. It is distinct from the DWB text-compression project.

The current priority is lexical and semantic capability—not compression-first experiments. Phase 7.2 remains paused unless a future experiment directly supports lexical-semantic research.

## Phase sequence

| Phase | Contribution | Evidence and boundary |
|---|---|---|
| [LS-0](../Phase_LS0/README.md) | Audited the existing Phase 3 language-to-knowledge path with machine-only probes. | 12 probes; 2 exact matches and 10 residuals. Baseline characterization, not semantic accuracy. |
| [LS-1](../Phase_LS1/README.md) | Imported pinned Open English WordNet 2026 WNDB into SQLite; normalization, lemma candidates, POS/sense inventory, relations and irregular morphology. | 14 fixture tests; 107,535 synsets. Publisher-reported word and relation totals remain unreconciled with observed import counts. |
| [LS-1.1](../Phase_LS1_1/README.md) | Independently audited WNDB-to-SQLite import counts and added optional Phase 3 token-level lexical sidecar with exact offsets. | Full-resource import/audit and Phase 3 integration passed. Sidecar is diagnostic; it does not create or change claims. |
| [LS-1.2](../Phase_LS1_2/README.md) | Deterministic Lesk-style context/gloss/member overlap ranking with explicit abstention. | Seven fixture tests. Scores are overlap counts, not probabilities; no parsing or semantic accuracy claim. |
| [LS-1.3](../Phase_LS1_3/README.md) | Shallow grammatical-role hypotheses and role-weighted contextual overlap. | Seven fixture tests; role assignments are heuristic hypotheses, not a dependency parse or full compositional semantics. |
| [LS-1.4](../Phase_LS1_4/README.md) | Frozen 800-example OEWN-derived machine-labelled WSD benchmark. | 400 polysemous and 400 single-sense targets; labels inherit OEWN example-to-synset links. Intrinsic evaluation, not independent natural-language validation. |
| [LS-1.5](../Phase_LS1_5/README.md) | Candidate-contrastive scoring discounts terms shared by all candidate senses; repeated context terms are deduplicated. | On 400 polysemous examples: 35 selected, 18 correct, 17 incorrect; 51.43% selective accuracy at 8.75% coverage. |
| [LS-1.6](../Phase_LS1_6/README.md) | Adds discounted, candidate-discriminative terms from direct typed OEWN relation neighbours to LS-1.5. | On 400 polysemous examples: 34 selected, 20 correct, 14 incorrect; 58.82% selective accuracy at 8.50% coverage. Small descriptive difference; no paired significance test; low coverage persists. |
| [LS-EVAL-1](../Phase_LS_EVAL_1/README.md) | Reproducible source-aware benchmark construction, splitting, sampling, provenance/leakage audits and evaluation metrics; first external Wikipedia capture. | Frozen 2,897-example entity-disambiguation benchmark. It is not a WSD benchmark and has not yet been used to score a model. |

## Existing OEWN benchmark results

All four systems were evaluated on the same frozen 800-instance benchmark (SHA-256 `4fdfa28e1ef83a9ef26c08ae47c5165d26dbd73d2a2eced9c9e4cc6a2c0a1f24`). The 400 polysemous cases are the more informative subset for contextual disambiguation.

| System | Selected / 800 | Correct | Incorrect | Selective accuracy |
|---|---:|---:|---:|---:|
| LS-1.2 | 100 | 64 | 36 | 64.00% |
| LS-1.3 | 298 | 168 | 130 | 56.38% |
| LS-1.5 | 86 | 69 | 17 | 80.23% |
| LS-1.6 | 86 | 72 | 14 | 83.72% |

| System | Polysemous selected / 400 | Correct | Incorrect | Coverage | Selective accuracy |
|---|---:|---:|---:|---:|---:|
| LS-1.2 | 40 | 16 | 24 | 10.00% | 40.00% |
| LS-1.3 | 139 | 42 | 97 | 34.75% | 30.22% |
| LS-1.5 | 35 | 18 | 17 | 8.75% | 51.43% |
| LS-1.6 | 34 | 20 | 14 | 8.50% | 58.82% |

Interpretation:
- LS-1.3 increased coverage but reduced selective accuracy relative to LS-1.2 on the polysemous subset.
- LS-1.5 is substantially more conservative and had higher observed selective accuracy on this benchmark, but very low coverage.
- LS-1.6 made two more correct and three fewer incorrect polysemous selections than LS-1.5 while selecting one fewer case. Its Wilson interval overlaps LS-1.5's; no paired significance test was run.
- The overall figures include single-sense cases, where selection may be structurally forced by a one-candidate inventory. Do not interpret them as pure contextual WSD.
- LS-1.2–LS-1.6 share the same OEWN-derived benchmark. Repeated development on it makes the comparisons exploratory, not an untouched independent test.

Detailed methods and results are in each phase folder and [the evidence ledger](EVIDENCE-AND-RESULTS.md).

## LS-EVAL-1 external benchmark

The first frozen external source track is English Wikipedia article revisions and their internal-link destinations.

- 26 revision-pinned pages; 6,529 link mentions extracted.
- 965 non-prose/markup contexts filtered; 5,564 candidate records retained before sampling.
- Final sample: **2,897** examples; **447 ambiguous** candidate sets; **2,450 single-candidate** cases; **204 held-out** examples; **10 domains**.
- Document splits: 2,226 development, 467 validation, 204 held-out.
- Integrity audit: zero document split leaks, zero exact normalized contexts across splits, zero near-duplicate pairs at Jaccard ≥0.85, and zero duplicate target instances in the final sample.
- Benchmark SHA-256: `da499bd8d2211deae192e02c0045d72c16525da5a3a6c1145932177537ba76d2`.
- Source snapshot SHA-256: `b923e72aed856eeed60b3e5a6eac32402dc15b328d6c506b4c8227c9c7c0a075`.
- License and attribution: CC BY-SA 4.0; article revision IDs, revision URLs and attribution are retained.

**Task boundary:** Wikipedia internal links provide weak labels for entity disambiguation. They are editorial link destinations, not independently verified gold labels, and they are not WordNet sense IDs. No LS-1.2–LS-1.6 model has been evaluated on this benchmark. The registered Wikidata source track remains an unimplemented candidate. One external source is not enough to claim cross-source generalization.

The benchmark package is preserved as GitHub Actions artifact ID `18310418635` (artifact ZIP SHA-256 `f22b73eb1564893a6048066680c664f9f5a0c60bfd1ea6734f4182fb7ab239fe`; retention through 31 March 2027). Reuse the frozen artifact rather than recapturing current Wikipedia revisions when reproducing this exact benchmark.

## Automated validation

- LS-EVAL-1: GitHub Actions run [52919562889](https://github.com/wizekin/Knowledge-Compression/actions/runs/52919562889), compileall and 19/19 standard-library tests passed; capture, adapter, freeze and upload succeeded.
- Consolidated lexical integration: run [52919801897](https://github.com/wizekin/Knowledge-Compression/actions/runs/52919801897), 115 tests passed across Phase 3, LS-1.1–LS-1.6, LS-EVAL-1 and LS-1; pinned OEWN import/audit, historical WSD benchmark rebuild, all scorer evaluations and Phase 3 integration passed.
- No pytest, human annotation/adjudication, LLM labels, embeddings or neural extractors were used.

## Next gate

Do **not** start LS-1.7 by treating Wikipedia entity disambiguation as an external WSD replacement. First obtain and license an independent machine-labelled WSD-compatible corpus, build a provenance-preserving adapter, freeze source-separated development/validation/held-out partitions, check leakage against OEWN, and evaluate the existing systems without tuning on the held-out test. If no suitable corpus can be obtained, keep the limitation explicit and do not claim cross-source WSD generalization.

The downstream natural-image/PBM carrier remains a separate research objective. No LS phase has demonstrated natural-image semantic decoding, visual usefulness, or compression advantage.
