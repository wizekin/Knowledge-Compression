# Evidence and Results Ledger

This document summarizes results already present in the repository or the current phase-status record. It does not replace each phase's execution report.

## Initial capsule experiments

| Experiment | Recorded result | Interpretation |
|---|---|---|
| Phase 0 | 3 sources, 1 context, 37 concepts/entities, 21 predicates, 27 claims, 11 evidence records; 10 deterministic query checks; exact numeric/PBM and canonical round-trip | Partial pass for linked structure and carrier recovery |
| Phase 0 storage | Numeric 13,796 B; PBM 13,807 B including header; XZ-9 numeric 5,388 B; selected text baseline 4,244 B | Numeric representation was about 27% larger after compression |
| Phase 0.2 | 4 sources, 40 claims; 13 new claims; one overlap; prior 27 retained | Incremental structural integration |
| Phase 0.2 storage | Numeric XZ-9 7,360 B; text baseline 5,716 B | No compression advantage |

## Proposition, extraction, and graph work

| Phase | Observation | Interpretation |
|---|---|---|
| 0.3 | Qualifier-aware matcher 12/12 vs legacy 5/12 on manually structured pairs | Structural test, not general NLP |
| 0.3B | 15/15 sentence agreements and 114/114 slot agreements on same-author annotations | Development consistency only |
| 0.3C | 15/15 supplied development sentences matched by bounded rules | No generalization claim |
| 0.3D | 0/24 matched and 24/24 abstained with unchanged extractor | Negative coverage/generalization probe |
| 0.3E | 14 candidate matches, 10 abstentions on development data | Prototype, no accuracy claim |
| 0.3F | 24 records audited; 52 exact source spans verified | Structural/provenance, not semantic truth |
| 0.3G–0.3M | Structural refinement, graph, decomposition, spatial-model artefacts | Confidence/status varies; consult phase ledger |
| 0.3N | 14/14 CI tests; corrected spatial model and digest checked | Complete for declared scope |

## Synthetic visual branch

| Phase | Result | Limitation |
|---|---|---|
| 0.3O | 18/18 tests; 6 locations, 3 directed relations, 6 measurement callouts, 8 qualifier marks, 1 incomplete-path callout, 4 context references | Abstract canvas, not geography or natural-image analysis |
| 0.3P | 21/21 tests; 28 primitives rendered to 2608 × 3214 P4 | Synthetic raster, not photograph |
| 0.3Q | 19/19 tests; 29,529 foreground pixels, 18,027 runs, 595 8-connected components | Components are pixel regions, not semantic objects |
| 0.3R | 11/11 tests; 180 angle bins at 1°; 80 peaks selected; 79 yielded segments | Peak cap reached; candidate list truncated; glyph strokes contribute votes |

Phases 0.3Q and 0.3R analyse the same 0.3P raster along parallel branches. The 0.3R detector accepts PBM bytes and does not inspect the sidecar.

## Historical versus current evidence

- CI records are linked in [Phase status](../docs/PHASE_STATUS.md) where runs were inspected.
- Earlier results reported by the user are labelled as user-reported, not independently retrieved logs.
- A file in the repository does not prove its script ran.
- Passing tests do not establish that extracted claims are true.
- A matching digest proves identity of the hashed bytes, not source truth or source independence.

## Outstanding evidence gaps

- Phase 0 has not demonstrated a storage advantage.
- A complete versioned capsule schema and reproducible source snapshot registry remain planned.
- Full-cost pattern reuse has not been benchmarked.
- A mathematical path grammar has not been implemented or measured.
- The visual prototype has not been tested on a controlled natural-image corpus.
- No semantic decoding from natural photographs or end-to-end natural-image compression is demonstrated.

Update this ledger only from actual generated reports, verified tests, and run metadata. Do not turn a planned criterion into a result.

## Lexical-semantic track — LS-0 through LS-EVAL-1

The LS work is a distinct capability track. LS-1.2–LS-1.6 use the same frozen OEWN-derived 800-example benchmark; LS-EVAL-1 adds a separate Wikipedia entity-disambiguation benchmark. Do not combine their task scores.

### Frozen OEWN WSD benchmark — LS-1.4

- 800 examples: 400 polysemous and 400 single-sense targets, balanced across four POS categories.
- Dataset SHA-256: `4fdfa28e1ef83a9ef26c08ae47c5165d26dbd73d2a2eced9c9e4cc6a2c0a1f24`.
- Labels are inherited from OEWN's own example-to-synset attachments. Quoted examples are removed from candidate glosses before scoring to prevent direct example-text leakage.
- The source and labels still come from OEWN itself. This is intrinsic machine-labelled evaluation, not independent external WSD validation.

### System comparison on the same 800 instances

| System | Selected | Correct | Incorrect | Selective accuracy | All-instance accuracy |
|---|---:|---:|---:|---:|---:|
| LS-1.2 | 100 | 64 | 36 | 64.00% | 8.00% |
| LS-1.3 | 298 | 168 | 130 | 56.38% | 21.00% |
| LS-1.5 | 86 | 69 | 17 | 80.23% | 8.63% |
| LS-1.6 | 86 | 72 | 14 | 83.72% | 9.00% |

Overall scores include single-sense examples, where only one candidate may exist. They are not pure contextual WSD measures.

### Polysemous-only comparison

| System | Selected / 400 | Correct | Incorrect | Coverage | Selective accuracy | All-instance accuracy |
|---|---:|---:|---:|---:|---:|---:|
| LS-1.2 | 40 | 16 | 24 | 10.00% | 40.00% | 4.00% |
| LS-1.3 | 139 | 42 | 97 | 34.75% | 30.22% | 10.50% |
| LS-1.5 | 35 | 18 | 17 | 8.75% | 51.43% | 4.50% |
| LS-1.6 | 34 | 20 | 14 | 8.50% | 58.82% | 5.00% |

Interpretation:
- LS-1.3 trades selectivity for higher coverage; its polysemous selective accuracy is lower than LS-1.2's.
- LS-1.5 is conservative and has a higher observed selective accuracy on the selected polysemous cases, but selects fewer than 9% of them.
- LS-1.6 has two more correct and three fewer incorrect polysemous selections than LS-1.5, while selecting one fewer case. The Wilson intervals overlap and no paired significance test was run.
- LS-1.6 does not solve the low-coverage problem. These results do not prove general WSD improvement or source-independent generalization.

### LS-EVAL-1 — first external frozen benchmark

**Task:** English Wikipedia entity disambiguation from internal-link destinations. This is not WordNet WSD.

| Measure | Result |
|---|---:|
| Revision-pinned pages | 26 |
| Link mentions extracted | 6,529 |
| Non-prose/markup contexts filtered | 965 |
| Prose candidate records before sampling | 5,564 |
| Frozen examples | 2,897 |
| Ambiguous candidate sets | 447 |
| Single-candidate cases | 2,450 |
| Held-out examples | 204 |
| Domains | 10 |

Document splits: 2,226 development / 467 validation / 204 held-out. Integrity audit found zero document-split leaks, zero exact normalized contexts shared across splits, zero near-duplicate pairs at Jaccard ≥0.85, and zero duplicate target instances in the final sample.

- Source snapshot SHA-256: `b923e72aed856eeed60b3e5a6eac32402dc15b328d6c506b4c8227c9c7c0a075`.
- Benchmark SHA-256: `da499bd8d2211deae192e02c0045d72c16525da5a3a6c1145932177537ba76d2`.
- Source licence: CC BY-SA 4.0; revision IDs, URLs and attribution retained.
- GitHub Actions run 52919562889: compileall and 19/19 standard-library tests passed; capture, adapter, freeze and artifact upload succeeded.
- Artifact ID 18310418635; ZIP SHA-256 `f22b73eb1564893a6048066680c664f9f5a0c60bfd1ea6734f4182fb7ab239fe`; retention through 31 March 2027.

Labels inherit editorial Wikipedia internal-link choices. The benchmark is a bounded seed corpus, not representative of all English. No model prediction file has been evaluated on it, so no model accuracy or improvement is claimed. One external source does not establish cross-source generalization.

### Consolidated regression evidence

GitHub Actions run [52919801897](https://github.com/wizekin/Knowledge-Compression/actions/runs/52919801897) passed **115 standard-library tests** across Phase 3, LS-1.1–LS-1.6, LS-EVAL-1 and LS-1. It also completed pinned OEWN download/import/audit, frozen WSD benchmark rebuild, LS-1.2/1.3/1.5/1.6 evaluations and Phase 3 lexical/compositional sidecar integration.

No pytest, human annotation/adjudication, LLM labels, embeddings or neural extractors were used. These are machine-only results and provide no human usability evidence.

### Current evidence gate

An independent, licensed, machine-labelled WSD-compatible source is still required before LS-1.7. The Wikipedia entity-disambiguation benchmark cannot replace the OEWN WSD benchmark or be used to directly re-score LS-1.2–LS-1.6. Preserve the OEWN results as historical intrinsic evidence and do not claim general semantic understanding, natural-image semantic decoding, visual usefulness or compression advantage.

