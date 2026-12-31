# Phase Index

This page is the navigation index for implemented, historical, and planned phases. The [authoritative roadmap](../ROADMAP.md) defines intended order; the [phase status ledger](../../docs/PHASE_STATUS.md) records actual evidence and its grade.

## Status legend

- **Complete for bounded scope:** the declared experiment ran and recorded checks; the larger project objective may remain open.
- **Partial / historical:** useful artifacts exist but the main objective remains open or evidence is incomplete.
- **Planned:** documentation only; no implementation or result is implied.
- **Conditional:** proceed only when earlier controlled evidence justifies it.

## Active lexical-semantic track

| Phase | Scope | Recorded status | Entry |
|---|---|---|---|
| LS-0 | Baseline audit of the existing language-to-knowledge path | Complete for bounded baseline characterization; 12 probes, 2 exact matches and 10 residuals; not semantic accuracy | [README](../../Phase_LS0/README.md) · [manifest](../../Phase_LS0/phase.json) |
| LS-1 | Versioned lexical foundation from Open English WordNet 2026; normalization, morphology candidates, POS inventory, senses and lexical relations | Complete for verified WNDB lexical-index scope (14/14 tests); publisher lexical-entry/relation count discrepancy remains open | [README](../../Phase_LS1/README.md) · [source attribution](../../Phase_LS1/SOURCES.md) · [manifest](../../Phase_LS1/phase.json) |
| LS-1.1 | WNDB source-to-SQLite integrity audit and Phase 3 token-level lexical diagnostics | Actions validated (run 52908198693); WNDB-to-SQLite counts match. Publisher cross-format discrepancy remains open. | [README](../../Phase_LS1_1/README.md) · [audit](../../Phase_LS1_1/audit_wndb.py) · [manifest](../../Phase_LS1_1/phase.json) |
| LS-1.2 | Context-sensitive word-sense ranking with traceable overlap evidence and abstention | Actions validated (run 52908198693; 7/7 tests). Lexical-overlap baseline only; no accuracy claim. | [README](../../Phase_LS1_2/README.md) · [implementation](../../Phase_LS1_2/contextual_wsd.py) · [manifest](../../Phase_LS1_2/phase.json) |
| LS-1.3 | Shallow grammatical-role hypotheses and role-weighted compositional context | Actions validated (run 52908198693; 7/7 tests and full-resource integration). Heuristic role analysis, not a dependency parser or compositional semantic model. | [README](../../Phase_LS1_3/README.md) · [implementation](../../Phase_LS1_3/compositional_context.py) · [manifest](../../Phase_LS1_3/phase.json) |

The lexical-semantic track is now the active priority. Compression-first Phase 7.2 work is paused until the system's ability to interpret and structure meaning has been improved and evaluated.

## Implemented and historical phases

Main Phases 1–5 are complete for their bounded declared scopes. Main Phase 5 is a reversible PBM carrier prototype only. Main Phase 6 has a machine-only retrieval benchmark and a hierarchical quadtree forest extension; CI verification for the extension and a real-photo run remain outstanding.

| Phase | Scope | Recorded status | Entry |
|---|---|---|---|
| 0 | Source-linked capsule, numeric serialization, PBM bitstream, fixed queries | Partial pass; exact carrier/canonical round-trip, but compressed numeric stream larger than committed compressed-text baseline | [README](../../Phase_0/README_PHASE0.md) · [report](../../Phase_0/Phase%200%20Execution%20Report.md) |
| 0.2 | Incremental fourth-source integration | Pass for structural integration only; no storage advantage | [README](../../Phase_0_2/README.md) |
| 0.3 | Qualifier-aware proposition identity | Complete for 12 manually structured pairs; not an NLP test | [README](../../Phase_0_3/README.md) |
| 0.3B | Same-author sentence/slot agreement fixture | Development consistency only; not independent accuracy | [README](../../Phase_0_3B/README.md) |
| 0.3C | Bounded deterministic extraction | Complete for supplied development forms only | [README](../../Phase_0_3C/README.md) |
| 0.3D | Negative coverage/generalization probe | 0/24 matches, 24/24 abstentions; not an accuracy score | [README](../../Phase_0_3D/README.md) |
| 0.3E | Experimental surface-frame matcher | 14 candidate matches, 10 abstentions on development corpus; constant-mapping qualifier defect identified; not a learned pattern system | [README](../../Phase_0_3E/README.md) |
| 0.3F | Structural/provenance audit | 52 source spans checked; not semantic truth | [README](../../Phase_0_3F/README.md) |
| 0.3G | Structural audit extension | Historical artifact; CI/test status not recorded here | [folder](../../Phase_0_3G/) |
| 0.3H | Referent, slot, and qualifier refinement | Historical user-reported tests | [folder](../../Phase_0_3H/) |
| 0.3I | Expanded structural audit | Historical user-reported tests | [folder](../../Phase_0_3I/) |
| 0.3J | Candidate proposition graph | Historical graph artifact; not semantic validation | [folder](../../Phase_0_3J/) |
| 0.3K | Graph structural validation | Historical user-reported structural validation | [folder](../../Phase_0_3K/) |
| 0.3L | Proposition decomposition | Historical user-reported tests; artifacts retained | [folder](../../Phase_0_3L/) |
| 0.3M | Spatial model | Historical user-reported tests; artifacts retained | [folder](../../Phase_0_3M/) |
| 0.3N | Corrected spatial refinement | 14/14 CI tests; regenerated output and digest checked | [folder](../../Phase_0_3N/) |
| 0.3O | Abstract visual specification | 18/18 CI tests; 6 locations, 3 relations, 6 measurements, 8 qualifiers, other callouts | [design](../../Phase_0_3O/docs/phase03o_design.md) · [report](../../Phase_0_3O/output/phase03o_report.md) |
| 0.3P | Synthetic PBM P4 reference rendering | 21/21 CI tests; 28 primitives rendered | [design](../../Phase_0_3P/docs/phase03p_design.md) · [report](../../Phase_0_3P/output/phase03p_report.md) |
| 0.3Q | Pixel-only statistics and multi-scale occupancy | 19/19 CI tests; 595 connected components | [design](../../Phase_0_3Q/docs/phase03q_design.md) · [report](../../Phase_0_3Q/output/phase03q_report.md) |
| 0.3R | Pixel-only Hough line candidates | 11/11 CI tests; configured cap selected 80 peaks; omitted-candidate count is not yet calculated | [design](../../Phase_0_3R/docs/phase03r_design.md) · [report](../../Phase_0_3R/output/phase03r_report.md) |
| 0.3S | Canonical capsule schema and early conformance parser | 29/29 CI tests passed; migration runner passed | [README](../../Phase_0_3S/README.md) · [manifest](../../Phase_0_3S/phase.json) |
| 0.3T | Source excerpt snapshots, byte locators, evidence spans and canonical-record hashes | 19/19 CI tests passed; both frozen capsules verified; no full publisher-document bytes claimed | [README](../../Phase_0_3T/README.md) · [manifest](../../Phase_0_3T/phase.json) · [report](../../Phase_0_3T/output/phase03t_report.json) |
| 0.3V-K | Structural knowledge-pattern reuse benchmark | 10/10 CI tests; exact recovery; 0/13 held-out claims reused a learned pattern; complete codec 15,015 B, larger than raw/XZ/Zstandard/Re-Pair | [README](../../Phase_0_3V_K/README.md) · [report](../../Phase_0_3V_K/output/phase03vk_report.json) |
| 0.3W | Independent decoder and cross-representation conformance | 26/26 CI tests; 274 canonical-record hashes, 7 snapshots, 29 locators, 36 evidence spans, 13 pattern records, 28 geometry primitives and PBM P4/sidecar verified; Python-only independent implementation | [README](../../Phase_0_3W/README.md) · [manifest](../../Phase_0_3W/phase.json) · [report](../../Phase_0_3W/output/phase03w_report.json) |
| 0.3X | Integrated Phase 0 decision | Reproduced upstream phases; schema/provenance/decoder gates pass; source fidelity not established; 0/13 pattern reuse; no storage win; visual usefulness unmeasured | [README](../../Phase_0_3X/README.md) · [manifest](../../Phase_0_3X/phase.json) · [decision](../../Phase_0_3X/output/phase03x_decision.json) |
| 1 | Architecture and canonical knowledge model | KC-KNOWLEDGE-CAPSULE 1.0.0; conservative 0.3S.1 migrations; 19/19 CI tests; 7/7 declared synthetic source-field mappings; external source fidelity not established | [README](../../Phase_1/README.md) · [manifest](../../Phase_1/phase.json) · [report](../../Phase_1/output/phase1_report.json) |
| 2 | Source identity and field-level provenance | `KC-SOURCE-PROVENANCE` 1.0.0; GitHub Actions run 57 passed 14/14 tests; one synthetic snapshot and six field links verified; no external-source fidelity claim | [README](../../Phase_2/README.md) · [manifest](../../Phase_2/phase.json) · [verifier](../../Phase_2/provenance.py) · [report](../../Phase_2/output/phase2_report.json) |
| 3 | Deterministic knowledge acquisition | GitHub Actions run 65 passed 29/29 tests; structured JSON: 3 entities/1 predicate/2 relations; literal text: 4 exact claims, 1 residual; both outputs structurally valid and provenance-verified; synthetic fixtures only | [README](../../Phase_3/README.md) · [manifest](../../Phase_3/phase.json) · [structured importer](../../Phase_3/structured_import.py) · [text rules](../../Phase_3/acquisition.py) · [report](../../Phase_3/output/phase3_report.json) |
| 4 | Automatic pattern discovery and reusable knowledge structures | Run 69: 22/22 tests; exact reconstruction passed. Text track: 1/1 held-out reuse, but 1,338 B codec vs 557 B raw/360 B XZ. Structured track: 0/1 reuse, 911 B vs 589 B raw/388 B XZ. Proposed PATTERN records only; synthetic scope | [README](../../Phase_4/README.md) · [manifest](../../Phase_4/phase.json) · [learner](../../Phase_4/pattern_discovery.py) · [report](../../Phase_4/output/phase4_report.json) |
| 5 | Mathematical visual language and PBM carrier | Run 71: 11/11 tests; independent decoder exactly reconstructed both synthetic capsules. Text: PBM 7,849 B vs JSON 6,688 B/XZ 1,716 B. Structured: 4,702 B vs 3,663 B/1,236 B. Reversible carrier only; no visual-usefulness or natural-image result | [README](../../Phase_5/README.md) · [manifest](../../Phase_5/phase.json) · [encoder](../../Phase_5/visual_language.py) · [independent decoder](../../Phase_5/independent_decoder.py) · [report](../../Phase_5/output/phase5_report.json) |
| 6 | Automated Knowledge Retrieval and Visual Navigation | Partial implementation: CI run 10 passed 6/6 tests and runner; 6 synthetic claims/12 structured queries; four non-image controls each 12/12 correct; natural-photo arm not run; quadtree extension CI run 21 passed 7/7; on six synthetic claims the forest was costlier than flat layouts (1,464 vs 900 B; 6 vs 3.17 navigation operations/query); natural-image arm still unrun | [README](../../Phase_6/README.md) · [manifest](../../Phase_6/phase.json) · [benchmark](../../Phase_6/retrieval_benchmark.py) |

For the evidence provenance of every row, see [Phase status](../../docs/PHASE_STATUS.md).

## Visual diagnostic branch: O–R

```mermaid
flowchart TD
  N["0.3N: spatial model"] --> O["0.3O: visual specification"]
  O --> P["0.3P: synthetic PBM"]
  P --> Q["0.3Q: pixel statistics"]
  P --> R["0.3R: Hough candidates"]
```

Q and R are sibling analyses of P. R does not use Q's report; it reads the P PBM directly. The existing R cap flag only indicates that selected count reached its configured maximum. The detector must count omitted unsuppressed candidates before claiming that truncation actually occurred.


## Main Phases 1–4

Main Phase 1 defines the canonical capsule; Phase 2 adds source identity/provenance; Phase 3 adds bounded deterministic acquisition; Phase 4 discovers recurring claim skeletons with explicit held-out tests and residual fallback. Phase 4 found one held-out recurrence in the text fixture but no storage win. Its structured fixture had no learned pattern. All patterns remain proposed. See the [Phase 4 report](../../Phase_4/output/phase4_report.json).

## Phase 0 closure and Main Phase 1

The active sequence is [0.3S–0.3X](PLANNED/README.md). E001 is an optional, independent text-pattern experiment, not a prerequisite.
1. 0.3S: minimal canonical schema and early conformance parser (29/29 CI tests passed).
2. 0.3T: excerpt snapshots and locator provenance (19/19 CI tests passed).
3. 0.3V-K: knowledge-pattern reuse benchmark (10/10 tests; exact recovery, but 0/13 held-out reuse and no compression advantage).
4. 0.3U-G: optional geometry/path experiment; conditional and not required for W.
5. 0.3W: independent Python decoder and cross-representation conformance (26/26 tests; complete for frozen inputs).
6. 0.3X: integrated Phase 0 decision — complete. Main Phase 1 is now complete for its declared architecture and conformance scope; Main Phase 2 is next.

## Inspecting a phase

For every implemented phase, inspect its design/README, manifest when present, tests, generated outputs, and run report. Do not infer success from a folder existing. User-reported outcomes and repository artifacts without CI records remain labelled as such.


| LS-1.5 | Candidate-contrastive lexical evidence | Separate scorer suppresses terms shared by all candidate senses, deduplicates repeated context terms and retains LS-1.3 roles as diagnostics only; frozen LS-1.4 evaluation pending CI | [README](../../Phase_LS1_5/README.md) · [scorer](../../Phase_LS1_5/contrastive_wsd.py) · [evaluator](../../Phase_LS1_5/evaluate_ls15.py) · [tests](../../Phase_LS1_5/tests/test_contrastive_wsd.py) |

| LS-1.5 | Candidate-contrastive lexical evidence | CI run 52913033854: 90/90 standard-library tests; 800 unchanged frozen cases. Polysemous: 35 selected, 18 correct (51.43% selective accuracy; 8.75% coverage); conservative policy, not general WSD proof | [README](../../Phase_LS1_5/README.md) · [results](../../Phase_LS1_5/RESULTS.md) · [scorer](../../Phase_LS1_5/contrastive_wsd.py) · [evaluator](../../Phase_LS1_5/evaluate_ls15.py) |


| LS-1.6 | Relation-aware lexical evidence | Adds discounted, candidate-contrastive terms from typed OEWN semantic-relation neighbours to LS-1.5; fixed thresholds and frozen LS-1.4 digest; CI evaluation pending | [README](../../Phase_LS1_6/README.md) · [scorer](../../Phase_LS1_6/relation_aware_wsd.py) · [evaluator](../../Phase_LS1_6/evaluate_ls16.py) · [tests](../../Phase_LS1_6/tests/test_relation_aware_wsd.py) |


### LS-1.6 result — 31 December 2026

LS-1.6 added fixed 0.5-weight candidate-contrastive evidence from directly linked typed OEWN semantic-relation neighbourhoods, preserving LS-1.5 thresholds and frozen benchmark. GitHub Actions run 52914131843 passed 96 standard-library unittest tests and completed pinned import/audit, frozen benchmark generation, LS-1.2/LS-1.3 and LS-1.5/LS-1.6 evaluations, Phase 3 integration and artifact upload. On 800 instances LS-1.6 selected 86 (10.75%), 72 correct and 14 incorrect (83.72% selective accuracy). On 400 polysemous instances it selected 34 (8.50%), 20 correct and 14 incorrect (58.82% selective accuracy; 5.00% all-instance accuracy). Compared with LS-1.5's 35/400, 18 correct and 17 incorrect (51.43%), LS-1.6 has a small descriptive gain but slightly lower coverage; intervals overlap and no paired significance test was run. This does not solve low coverage or prove general WSD. See [LS-1.6 results](../Phase_LS1_6/RESULTS.md).


## Evaluation-foundation gate before LS-1.7

LS-EVAL-1 implements reproducible source-aware benchmark construction: document-level seeded development/validation/held-out splits, stratified sampling, source/domain/ambiguity/length reporting, exact and near-duplicate checks, optional prior-dataset overlap checks, leave-one-source-out fold plans, Wilson intervals, a deterministic random-candidate baseline and paired exact McNemar comparison. It includes a Wikipedia revision capture adapter whose weak internal-link labels support entity disambiguation, not WordNet WSD. The Wikipedia entity-disambiguation track has now been captured and frozen (2,897 examples, 447 ambiguous cases, 204 held-out examples and 10 domains); the existing 800-case OEWN benchmark remains historical intrinsic WSD evidence. An independent WSD-compatible dataset is still required before LS-1.2–LS-1.6 can be compared across sources or LS-1.7 can begin. See [LS-EVAL-1](../Phase_LS_EVAL_1/README.md).
