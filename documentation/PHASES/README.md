# Phase Index

This page indexes implemented, historical and planned phases. The [authoritative roadmap](../ROADMAP.md) defines dependency order; the [phase status ledger](../../docs/PHASE_STATUS.md) records evidence and grades; [the lexical-semantic track overview](../LEXICAL-SEMANTIC-TRACK.md) consolidates the latest LS methods and results.

## Status legend

- **Complete for bounded scope:** the declared experiment ran and its checks passed; the broader project objective may remain open.
- **Partial / historical:** useful artifacts exist, but the main objective remains open or evidence is incomplete.
- **Planned:** documentation only; implementation/results are not implied.
- **Conditional:** proceed only when earlier controlled evidence justifies it.

## Active lexical-semantic track

The lexical-semantic track is the current research priority. The phase folders below are present on the consolidated branch `phase-ls-eval-foundation`; PRs #11–#16 are open and unmerged, so LS-1.2 onward is not yet present on `main`.

| Phase | Scope | Verified status | Entry |
|---|---|---|---|
| LS-0 | Machine-only audit of existing Phase 3 language-to-knowledge behavior | Complete bounded baseline: 12 probes, 2 exact matches, 10 residuals; not semantic accuracy | [README](../../Phase_LS0/README.md) · [manifest](../../Phase_LS0/phase.json) |
| LS-1 | OEWN 2026 lexical foundation: normalization, lemma candidates, POS/senses, relations, morphology candidates | 14 fixture tests; full pinned WNDB import succeeded. Publisher word/relation count discrepancies remain unresolved. | [README](../../Phase_LS1/README.md) · [results](../../Phase_LS1/RESULTS.md) · [sources](../../Phase_LS1/SOURCES.md) |
| LS-1.1 | Independent WNDB-to-SQLite audit and Phase 3 token-level lexical sidecar | Full-resource audit and integration passed; sidecar is diagnostic and does not create claims. | [README](../../Phase_LS1_1/README.md) · [audit](../../Phase_LS1_1/audit_wndb.py) |
| LS-1.2 | Lesk-style context/gloss/member overlap ranking with abstention | 7 fixture tests; full-resource benchmark comparison in LS-1.4; no general accuracy claim. | [README](../../Phase_LS1_2/README.md) · [scorer](../../Phase_LS1_2/contextual_wsd.py) |
| LS-1.3 | Shallow grammatical-role hypotheses and role-weighted lexical context | 7 fixture tests; heuristic roles only, not a dependency parser or full compositional semantics. | [README](../../Phase_LS1_3/README.md) · [scorer](../../Phase_LS1_3/compositional_context.py) |
| LS-1.4 | Frozen licensed machine-labelled OEWN WSD benchmark | 800 cases: 400 polysemous and 400 single-sense; intrinsic source-derived labels, not independent external validation. | [README](../../Phase_LS1_4/README.md) · [results](../../Phase_LS1_4/RESULTS.md) |
| LS-1.5 | Candidate-contrastive lexical evidence | 90-test integration run; 35/400 polysemous selections, 18 correct (51.43% selective accuracy; 8.75% coverage). | [README](../../Phase_LS1_5/README.md) · [results](../../Phase_LS1_5/RESULTS.md) |
| LS-1.6 | Discounted candidate-discriminative evidence from direct typed relation neighbours | 96-test integration run; 34/400 polysemous selections, 20 correct (58.82%; 8.50% coverage). Descriptive only; no paired significance test. | [README](../../Phase_LS1_6/README.md) · [results](../../Phase_LS1_6/RESULTS.md) |
| LS-EVAL-1 | Reproducible diversified benchmark foundation and Wikipedia revision-link adapter | 19 tests; frozen 2,897-example, 10-domain entity-disambiguation benchmark. Not a WSD benchmark; no model score yet. | [README](../../Phase_LS_EVAL_1/README.md) · [results](../../Phase_LS_EVAL_1/RESULTS.md) · [track overview](../LEXICAL-SEMANTIC-TRACK.md) |

### Current LS results at a glance

All LS-1.2/1.3/1.5/1.6 scores use the same frozen 800-case OEWN benchmark. On its 400 polysemous cases:

| System | Selected | Correct | Incorrect | Coverage | Selective accuracy |
|---|---:|---:|---:|---:|---:|
| LS-1.2 | 40 | 16 | 24 | 10.00% | 40.00% |
| LS-1.3 | 139 | 42 | 97 | 34.75% | 30.22% |
| LS-1.5 | 35 | 18 | 17 | 8.75% | 51.43% |
| LS-1.6 | 34 | 20 | 14 | 8.50% | 58.82% |

The observed LS-1.6 difference from LS-1.5 is small, confidence intervals overlap, and no paired significance test was run. Coverage remains low. The OEWN benchmark is source-intrinsic and repeatedly reused; it is not an untouched external test. Wikipedia's new LS-EVAL-1 benchmark is a separate entity-disambiguation task and cannot directly re-score these WSD systems.

**Next gate:** obtain an independent licensed machine-labelled WSD-compatible source before LS-1.7 or any claim of cross-source WSD generalization. Keep Phase 7.2 compression-first work paused.

## Implemented and historical main phases

Main Phases 0–7 remain distinct from the LS-1.x lexical-semantic subtrack. The LS phases do not renumber or replace the main phases.

| Phase | Scope | Verified status | Entry |
|---|---|---|---|
| 0 | Source-linked capsule, numeric serialization, PBM bitstream and fixed queries | Exact round-trip; numeric stream larger than compressed-text baseline; manual curation | [README](../../Phase_0/README_PHASE0.md) · [report](../../Phase_0/Phase%200%20Execution%20Report.md) |
| 0.2 | Incremental fourth-source integration | Structural integration only; no storage advantage | [README](../../Phase_0_2/README.md) |
| 0.3–0.3F | Proposition identity, extraction and structural/provenance checks | Bounded synthetic/development experiments; not general NLP accuracy | [Phase 0.3](../../Phase_0_3/README.md) · [0.3F](../../Phase_0_3F/) |
| 0.3G–0.3M | Audit, referent/qualifier refinement, graph, decomposition and spatial model | Historical artifacts; evidence grades vary; see phase folders and ledger | [0.3G](../../Phase_0_3G/) · [0.3M](../../Phase_0_3M/) |
| 0.3N–0.3R | Spatial correction, abstract visual specification, synthetic PBM, pixel statistics and Hough candidates | Bounded CI-checked visual diagnostic branch; synthetic raster only; Hough cap accounting limitation remains | [0.3N](../../Phase_0_3N/) · [0.3O](../../Phase_0_3O/) · [0.3P](../../Phase_0_3P/) · [0.3Q](../../Phase_0_3Q/) · [0.3R](../../Phase_0_3R/) |
| 0.3S | Canonical capsule schema and early conformance parser | 29/29 tests; conservative migration; structural validity only | [README](../../Phase_0_3S/README.md) |
| 0.3T | Excerpt snapshots, byte locators, evidence spans and canonical-record hashes | 19/19 tests; complete only for available excerpt bundles, not full publisher documents | [README](../../Phase_0_3T/README.md) |
| 0.3V-K | Structural knowledge-pattern reuse benchmark | 10/10 tests; 0/13 held-out claims reused a pattern; complete codec larger than raw/XZ/Zstandard/Re-Pair | [README](../../Phase_0_3V_K/README.md) |
| 0.3W | Independent Python decoder and cross-representation conformance | 26/26 tests; frozen canonical/provenance/pattern/geometry/PBM checks; not cross-language or pixel-to-vector semantic decoding | [README](../../Phase_0_3W/README.md) |
| 0.3X | Integrated Phase 0 decision | Phase 0 closed for bounded scope; source fidelity not established, no storage win, visual usefulness unmeasured | [README](../../Phase_0_3X/README.md) |
| 1 | Canonical Knowledge Capsule architecture | KC-KNOWLEDGE-CAPSULE 1.0.0; 19/19 tests; synthetic source-field contract only | [README](../../Phase_1/README.md) |
| 2 | Source identity and field-level provenance | KC-SOURCE-PROVENANCE 1.0.0; 14/14 tests; one synthetic structured snapshot | [README](../../Phase_2/README.md) |
| 3 | Deterministic knowledge acquisition | 29/29 tests; structured JSON and literal surface-rule paths; synthetic fixtures only | [README](../../Phase_3/README.md) |
| 4 | Automatic pattern discovery | 22/22 tests; exact reconstruction; no complete-cost advantage on tested synthetic fixtures | [README](../../Phase_4/README.md) |
| 5 | Mathematical visual language and PBM carrier | 11/11 tests; independent exact decoding of two synthetic capsules; PBM larger than JSON/XZ; no visual-usefulness result | [README](../../Phase_5/README.md) |
| 6 | Automated retrieval and visual navigation | Partial; machine-only structured retrieval tests; natural-photo semantic arm not established; see current Phase 6 reports | [README](../../Phase_6/README.md) |
| 7 / 7.1 | Numerical codecs and held-out Wikidata identifier experiment | Exact triple reconstruction; best numeric codec did not beat bzip2-9 on held-out identifiers; 7.2 remains paused | [README](../../Phase_7/README.md) · [7.1 results](../../Phase_7/RESULTS_7_1.md) |

## Planned and conditional work

- [Planned E001 and 0.3S–0.3X notes](PLANNED/README.md) preserve the original closure design and historical rationale. Completed 0.3S–0.3X results are recorded above; the planned page is not a second status authority.
- LS-1.7 is not authorised until an independent WSD-compatible dataset and source-separated evaluation protocol are available.
- Phase 7.2 compression work remains paused unless it directly supports lexical-semantic research.
- Natural-image semantic encoding/decoding and visual usefulness remain unmeasured research goals, not completed capabilities.

## Inspecting a phase

For every phase, inspect its README/design, source, tests, frozen inputs, generated outputs and execution report. A folder, manifest, test pass or Actions artifact alone does not establish semantic correctness, external generalization, compression advantage or visual usefulness.
