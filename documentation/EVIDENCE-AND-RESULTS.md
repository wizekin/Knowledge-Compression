# Evidence and Results Ledger

This document summarizes results already present in the repository or the current phase-status record. It does not replace each phase's execution report.

## Initial capsule experiments

| Experiment | Recorded result | Interpretation |
|---|---|---|
| Phase 0 | 3 sources, 1 context, 37 concepts/entities, 21 predicates, 27 claims, 11 evidence records; 10 deterministic query checks; exact numeric/PBM and canonical round-trip | Partial pass for linked structure and carrier recovery |
| Phase 0 storage | Numeric 13,796 B; PBM 13,807 B including header; XZ-9 numeric 5,388 B; selected text baseline 4,244 B | Numeric representation was about 5.8% larger in the equivalent-field XZ comparison |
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
- A versioned Knowledge Capsule schema is implemented in Phase 1; source snapshot registries are bounded to captured-excerpt provenance and do not constitute full publisher-document archives.
- Full-cost pattern reuse has been benchmarked in Phase 4 and Phase 0.3V-K; tested codecs did not demonstrate a storage advantage over raw/XZ baselines.
- A mathematical path grammar has not been implemented or measured.
- The visual prototype has not been tested on a controlled natural-image corpus.
- No semantic decoding from natural photographs or end-to-end natural-image compression is demonstrated.

Update this ledger only from actual generated reports, verified tests, and run metadata. Do not turn a planned criterion into a result.


## LS-1.16 — corrected contextual word-sense evaluation

Production Actions run 53295429595 succeeded; artifact 18465302242 (SHA-256 `de8a77ca91fce7174f5f4ac790fc9528cfdf591a01c1f373aeb19a921629ed95`). On 21,489 eligible ambiguous held-out SemCor occurrences, MFS scored 64.78% (13,920 correct) and gloss-overlap Lesk 52.34% (11,247 correct); coverage was 81.67% of 26,311 test annotations. The document split was 174,904 train, 28,356 reserved validation, and 26,311 test annotations. The corrected alignment audit reports 26,108 annotations with all aliases mapped, 203 with an unmapped alias, zero confirmed database-absent IDs, and 16 global-ID/lemma-POS mismatches. The paired exact McNemar result is retained as a rational; log10 p = -350.1763862348762 and floating-point underflow is explicitly flagged. This is a single-source Brown-domain baseline comparison, not broad semantic understanding or cross-domain generalization.
