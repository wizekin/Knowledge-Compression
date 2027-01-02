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
| LS-1 | Versioned lexical foundation from Open English WordNet 2026; normalization, morphology candidates, POS inventory, senses and lexical relations | Complete for verified WNDB lexical-index and stable synset-alias scope (15/15 CI tests); publisher lexical-entry/relation count discrepancy remains open | [README](../../Phase_LS1/README.md) · [source attribution](../../Phase_LS1/SOURCES.md) · [manifest](../../Phase_LS1/phase.json) |
| LS-1.1 | WNDB source-to-SQLite integrity audit and Phase 3 token-level lexical diagnostics | Actions validated (run 52908198693); WNDB-to-SQLite counts match. Publisher cross-format discrepancy remains open. | [README](../../Phase_LS1_1/README.md) · [audit](../../Phase_LS1_1/audit_wndb.py) · [manifest](../../Phase_LS1_1/phase.json) |
| LS-1.2 | Context-sensitive word-sense ranking with traceable overlap evidence and abstention | Actions validated (run 52908198693; 8/8 tests). Lexical-overlap baseline only; no accuracy claim. | [README](../../Phase_LS1_2/README.md) · [implementation](../../Phase_LS1_2/contextual_wsd.py) · [manifest](../../Phase_LS1_2/phase.json) |
| LS-1.3 | Shallow grammatical-role hypotheses and role-weighted compositional context | Actions validated (run 52908198693; 8/8 tests and full-resource integration). Heuristic role analysis, not a dependency parser or compositional semantic model. | [README](../../Phase_LS1_3/README.md) · [implementation](../../Phase_LS1_3/compositional_context.py) · [manifest](../../Phase_LS1_3/phase.json) |
| LS-1.4 | Frozen lexical-semantic evaluation of role-weighted scoring against most-frequent-sense | Negative result: LS-1.3 168/298 vs MFS 202/298 on the same selected instances; do not claim improvement | [README](../../Phase_LS1_4/README.md) · [results](../../Phase_LS1_4/RESULTS.md) · [manifest](../../Phase_LS1_4/phase.json) |
| LS-1.5 | Candidate-contrastive lexical scoring with abstention | Selective accuracy improved only at low coverage; polysemous coverage 8.75%, selective accuracy 51.43%; paired significance not established | [README](../../Phase_LS1_5/README.md) · [results](../../Phase_LS1_5/RESULTS.md) · [manifest](../../Phase_LS1_5/phase.json) |
| LS-1.6 | Independent external-reference evaluation using WiC and MCL-WiC | Secondary human-curated reference benchmarks only; methods underperformed majority baseline; primary machine-derived benchmark remains pending | [README](../../Phase_LS1_6/README.md) · [results](../../Phase_LS1_6/EXTERNAL_REFERENCE_RESULTS.md) · [manifest](../../Phase_LS1_6/phase.json) |
| LS-1.7 | Primary machine-derived benchmark from Wikidata Lexemes and Simple English Wiktionary | Live pipeline completed; 10,920 pairs, but source balance is severely skewed (Wiktionary 10,808; Wikidata 112; only 6 Wikidata test pairs). Not adequate for a balanced independent-source evaluation. | [README](../../Phase_LS1_7/README.md) · [status](../../docs/PHASE_STATUS.md) · [manifest](../../Phase_LS1_7/phase.json) |
| LS-1.8 | Qualify an independent licensed lexical source (DANTE) and inspect its real XML schema before extraction | Structural inspector and fixture tests implemented; live DANTE Git LFS acquisition and XML inspection completed. Sense-example extraction was deferred to LS-1.9. | [README](../../Phase_LS1_8/README.md) · [inspector](../../Phase_LS1_8/inspect_dante_xml.py) |
| LS-1.9 | Map DANTE sense hierarchy and extract structurally linked examples | Extractor implemented and 5/5 fixture tests passed. Full pinned DANTE extraction produced 501,127 examples; production audit found 4,718 exact strings reused across distinct sense contexts and 13,765 template-like records. Structural IDs are project-generated, not upstream IDs. | [README](../../Phase_LS1_9/README.md) · [extractor](../../Phase_LS1_9/extract_dante_examples.py) · [manifest](../../Phase_LS1_9/phase.json) |
| LS-1.10 | Integrate DANTE, Wikidata Lexemes, and Simple English Wiktionary into a source-stratified candidate | Production Actions run 53147688956 completed. 874,850 candidate pairs; DANTE and Wiktionary met the held-out gates, Wikidata did not (94 pairs, one test lemma). Three-source candidate correctly remains not frozen. | [README](../../Phase_LS1_10/README.md) · [builder](../../Phase_LS1_10/build_three_source_benchmark.py) · [manifest](../../Phase_LS1_10/phase.json) |
| LS-1.11 | Freeze a primary benchmark from independently qualifying sources while preserving underqualified source candidates separately | Production run 53154059966 succeeded; frozen primary has 874,756 DANTE + Wiktionary pairs. Wikidata's 94 pairs remain supplementary. Primary SHA-256 independently verified. | [README](../../Phase_LS1_11/README.md) · [qualifier](../../Phase_LS1_11/qualify_sources.py) · [manifest](../../Phase_LS1_11/phase.json) |
| LS-1.12 | Evaluate LS-1.2/1.3/1.5 on the untouched LS-1.11 primary test split with source-aware metrics and validation-only baselines | Production run 53253088789 succeeded; 83,894 held-out pairs; artifact 18447234357. Coverage remains low for LS-1.2/1.5 and moderate for LS-1.3; see production report before interpreting selective scores. | [README](../../Phase_LS1_12/README.md) · [evaluator](../../Phase_LS1_12/evaluate_primary.py) · [manifest](../../Phase_LS1_12/phase.json) |
| LS-1.13 | Source-stratified zero-shot and lexical-overlap stress evaluation using frozen LS-1.12 predictions | Production run 53275923162 succeeded; 83,894 test pairs. Rare-sense proxy selected all pairs; polysemous-lemma slice was empty; semantic-domain labels unavailable. Do not claim true source-held-out training or adversarial semantic understanding. | [README](../../Phase_LS1_13/README.md) · [evaluator](../../Phase_LS1_13/build_generalization_report.py) · [manifest](../../Phase_LS1_13/phase.json) |
| LS-1.14 | Typed OEWN semantic-relation network and deterministic one-to-three-hop retrieval, preserving ambiguous seed senses | Production run 53276398411 succeeded: 107,535 synsets, 337,692 typed relation edges, zero dangling targets, and 1,500/1,500 sampled pointer lookups matched. Structural conformance only, not independent semantic accuracy. | [README](../../Phase_LS1_14/README.md) · [implementation](../../Phase_LS1_14/build_semantic_network.py) · [manifest](../../Phase_LS1_14/phase.json) |
| LS-1.15 | Integrated diagnostics joining LS-1.12 lexical predictions with LS-1.14 typed OEWN graph connectivity on the unchanged LS-1.11 test set | Production run 53278276989 succeeded after direct-script import repair; artifact 18457976103. Diagnostic only; graph features do not alter predictions or gold labels. | [README](../../Phase_LS1_15/README.md) · [evaluator](../../Phase_LS1_15/evaluate_integrated.py) · [manifest](../../Phase_LS1_15/phase.json) |

| LS-1.16 | Context-sensitive single-occurrence WSD using pinned SemCor/OEWN annotations; MFS and gloss-overlap Lesk baselines | Corrected production run 53295429595 succeeded (artifact 18465302242): 21,489/26,311 held-out annotations evaluated (81.67% coverage); MFS 64.78%, gloss-Lesk 52.34%. Audit separates 203 unmapped-alias annotations from database-absent IDs (0); 16 global-ID/lemma-POS mismatches are separately reported. Exact paired p is preserved as a rational (log10 p = -350.1764). One-source Brown-domain deterministic-baseline evaluation only. | [README](../../Phase_LS1_16/README.md) · [evaluator](../../Phase_LS1_16/evaluate_semcor.py) · [manifest](../../Phase_LS1_16/phase.json) |
| LS-1.17 | Deterministic grammatical-role and predicate–argument structure hypotheses from pinned SemCor Penn POS layers | First production output inspected (37,176 sentences; 778,773 tokens); v1.1.0 adds guards for prepositions mis-tagged as verbs, have/do and be-progressive auxiliaries, and nominal copular complements. Corrected fixture and production reruns pending. Roles remain heuristic candidates, not gold labels or measured accuracy. | [README](../../Phase_LS1_17/README.md) · [extractor](../../Phase_LS1_17/argument_structure.py) · [manifest](../../Phase_LS1_17/phase.json) |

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
| 0.3N | Corrected spatial refinement | 17/17 current unittest cases; regenerated output and digest checked by the J–N pipeline | [folder](../../Phase_0_3N/) |
| 0.3O | Abstract visual specification | 18/18 CI tests; 6 locations, 3 relations, 6 measurements, 8 qualifiers, other callouts | [design](../../Phase_0_3O/docs/phase03o_design.md) · [report](../../Phase_0_3O/output/phase03o_report.md) |
| 0.3P | Synthetic PBM P4 reference rendering | 21/21 CI tests; 28 primitives rendered | [design](../../Phase_0_3P/docs/phase03p_design.md) · [report](../../Phase_0_3P/output/phase03p_report.md) |
| 0.3Q | Pixel-only statistics and multi-scale occupancy | 19/19 CI tests; 595 connected components | [design](../../Phase_0_3Q/docs/phase03q_design.md) · [report](../../Phase_0_3Q/output/phase03q_report.md) |
| 0.3R | Pixel-only Hough line candidates | 11/11 CI tests; configured cap selected 80 peaks; omitted-candidate count is not yet calculated | [design](../../Phase_0_3R/docs/phase03r_design.md) · [report](../../Phase_0_3R/output/phase03r_report.md) |
| 0.3S | Canonical capsule schema and early conformance parser | 29/29 CI tests passed; migration runner passed | [README](../../Phase_0_3S/README.md) · [manifest](../../Phase_0_3S/phase.json) |
| 0.3T | Source excerpt snapshots, byte locators, evidence spans and canonical-record hashes | 19/19 CI tests passed; both frozen capsules verified; no full publisher-document bytes claimed | [README](../../Phase_0_3T/README.md) · [manifest](../../Phase_0_3T/phase.json) · [report](../../Phase_0_3T/output/phase03t_report.json) |
| 0.3V-K | Structural knowledge-pattern reuse benchmark | 10/10 CI tests; exact recovery; 0/13 held-out claims reused a learned pattern; complete codec 15,015 B, larger than raw/XZ/Zstandard/Re-Pair | [README](../../Phase_0_3V_K/README.md) · [report](../../Phase_0_3V_K/output/phase03vk_report.json) |
| 0.3W | Independent decoder and cross-representation conformance | 26/26 CI tests; 274 canonical-record hashes, 7 snapshots, 29 locators, 36 evidence spans, 13 pattern records, 28 geometry primitives and PBM P4/sidecar verified; Python-only independent implementation | [README](../../Phase_0_3W/README.md) · [manifest](../../Phase_0_3W/phase.json) · [report](../../Phase_0_3W/output/phase03w_report.json) |
| 0.3X | Integrated Phase 0 decision | Reproduced upstream phases; schema/provenance/decoder gates pass; source fidelity not established; 0/13 pattern reuse; no storage win; visual usefulness unmeasured | [README](../../Phase_0_3X/README.md) · [manifest](../../Phase_0_3X/phase.json) · [decision](../../Phase_0_3X/output/phase03x_decision.json) |
| 1 | Architecture and canonical knowledge model | KC-KNOWLEDGE-CAPSULE 1.0.0; conservative 0.3S.1 migrations with explicit inferred role_types; 30/30 current unittest cases; 7/7 declared synthetic source-field mappings; external source fidelity not established | [README](../../Phase_1/README.md) · [manifest](../../Phase_1/phase.json) · [report](../../Phase_1/output/phase1_report.json) |
| 2 | Source identity and field-level provenance | `KC-SOURCE-PROVENANCE` 1.0.0; GitHub Actions run 57 passed 14/14 tests; one synthetic snapshot and six field links verified; no external-source fidelity claim | [README](../../Phase_2/README.md) · [manifest](../../Phase_2/phase.json) · [verifier](../../Phase_2/provenance.py) · [report](../../Phase_2/output/phase2_report.json) |
| 3 | Deterministic knowledge acquisition | GitHub Actions run 65 passed 29/29 tests; structured JSON: 3 entities/1 predicate/2 relations; literal text: 4 exact claims, 1 residual; both outputs structurally valid and provenance-verified; synthetic fixtures only | [README](../../Phase_3/README.md) · [manifest](../../Phase_3/phase.json) · [structured importer](../../Phase_3/structured_import.py) · [text rules](../../Phase_3/acquisition.py) · [report](../../Phase_3/output/phase3_report.json) |
| 4 | Automatic pattern discovery and reusable knowledge structures | 26/26 current unittest cases; exact reconstruction passed. Text track: 1/1 held-out reuse, but 1,338 B codec vs 557 B raw/360 B XZ. Structured track: 0/1 reuse, 911 B vs 589 B raw/388 B XZ. Proposed PATTERN records only; synthetic scope | [README](../../Phase_4/README.md) · [manifest](../../Phase_4/phase.json) · [learner](../../Phase_4/pattern_discovery.py) · [report](../../Phase_4/output/phase4_report.json) |
| 5 | Mathematical visual language and PBM carrier | 15/15 current unittest cases; encoder writes grammar 1.1.0 with an in-band SHA-256 digest; independent decoder exactly reconstructed both synthetic capsules. Text: PBM 7,849 B vs JSON 6,688 B/XZ 1,716 B. Structured: 4,702 B vs 3,663 B/1,236 B. Reversible carrier only; no visual-usefulness or natural-image result | [README](../../Phase_5/README.md) · [manifest](../../Phase_5/phase.json) · [encoder](../../Phase_5/visual_language.py) · [independent decoder](../../Phase_5/independent_decoder.py) · [report](../../Phase_5/output/phase5_report.json) |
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


| LS-1.4 | Contrastive lexical evidence | Implemented; frozen evaluation and phase tests recorded | [README](../../Phase_LS1_4/README.md) |
| LS-1.5 | Candidate-contrastive lexical evidence | CI run 52913033854: 90/90 standard-library tests; 800 unchanged frozen cases. Polysemous: 35 selected, 18 correct (51.43% selective accuracy; 8.75% coverage); conservative policy, not general WSD proof | [README](../../Phase_LS1_5/README.md) · [results](../../Phase_LS1_5/RESULTS.md) · [scorer](../../Phase_LS1_5/contrastive_wsd.py) · [evaluator](../../Phase_LS1_5/evaluate_ls15.py) |
| LS-1.6 | Independent lexical-semantic benchmark and generalization | WiC/MCL-WiC secondary external-reference benchmark: 17,466 pairs; 2,400 held-out tests; LS-1.2/1.3/1.5 all below 50% majority baseline. Machine-labelled primary benchmark remains pending. | [README](../../Phase_LS1_6/README.md) · [results](../../Phase_LS1_6/EXTERNAL_REFERENCE_RESULTS.md) · [source registry](../../Phase_LS1_6/source_registry.json) |

| 7 | Experimental integer/frame carrier | Experimental; 15/15 current unittest cases cover frame decoding and metadata validation; no compression claim | [README](../../Phase_7/README.md) |


