# Knowledge Compression

**Knowledge Compression** is research into source-grounded knowledge structures, automatically discovered reusable patterns, and exact decoding. **A storage advantage has not yet been demonstrated.** The existing Phase 0 numeric formats are larger than their recorded compressed-text baselines; the later shared-registry figures in the Library review remain an unverified hypothesis.

## What the project tests

1. **Knowledge-field fidelity:** can selected fields from a machine-readable source be represented in a canonical Knowledge Capsule without silently losing distinctions?
2. **Exact decoding:** can an independent decoder reconstruct the original text bytes or canonical object exactly?
3. **Automatic pattern reuse:** can patterns be discovered from data and reused on held-out inputs?
4. **Storage efficiency:** does the complete representation beat XZ, Zstandard, and applicable grammar-compressor baselines after model and dictionary costs?
5. **Visual usefulness:** does a mathematical/visual representation improve a separate, defined task?

These are separate outcomes. A successful round-trip is not semantic understanding, and a repeated pattern is not automatically a storage saving.

## Current position

Main Phase 1 defines KC-KNOWLEDGE-CAPSULE 1.0.0; run 56 passed 19/19 tests. Main Phase 2 adds versioned source identity and field-level provenance; run 57 passed 14/14 tests. Main Phase 3 adds two deterministic acquisition tracks: explicit structured-JSON import and exact literal surface/relationship rules. GitHub Actions run 65 passed 29/29 tests and both runners. Its synthetic fixtures produced 6 structured-JSON and 4 text-derived claims, all structurally valid and source-linked. These results demonstrate bounded acquisition mechanics only—not external-source fidelity, general prose understanding, semantic truth, compression advantage or visual usefulness. Phase 0.3X's negative pattern/storage result and unmeasured visual usefulness remain binding. Main Phase 4 — Automatic Pattern Discovery — is complete for its bounded synthetic scope; run 69 passed 22/22 tests. The text track reused 1/1 held-out claims, but its complete codec was 1,338 B versus 557 B raw and 360 B XZ. The structured track reused 0/1 and cost 911 B versus 589 B raw and 388 B XZ. No storage advantage was demonstrated; Main Phase 5 — Mathematical Visual Language and PBM Representation — is complete for a bounded carrier experiment; run 71 passed 11/11 tests. Both synthetic capsules decoded exactly from PBM P4, but PBM cost 7,849 B vs 6,688 B canonical JSON / 1,716 B XZ (text), and 4,702 B vs 3,663 B / 1,236 B (structured). Visual usefulness and natural-image semantics remain unmeasured.

Natural images and the Knowledge Forest remain conditional research directions. Phases 0.3P–R use a synthetic PBM image and do not demonstrate natural-image semantic decoding.

**Current priority is lexical-semantic capability, not text compression.** LS-0 audited the existing Phase 3 language-to-knowledge path; LS-1 now adds a versioned lexical foundation backed by Open English WordNet 2026. Its 14 fixture tests and full-resource import passed; the SQLite database contains 135,338 distinct lemma/POS entries, 107,535 synsets and 337,692 WNDB pointers. The synset count matches the publisher's core figure, but the lexical-entry and relation counts remain unreconciled; see [LS-1 results](Phase_LS1/RESULTS.md). The Phase 3 text acquisition adapter itself recognizes exact configured surface patterns; it does not provide general morphology, POS tagging, coreference, compositional negation/modality, or paraphrase understanding. The separate LS sidecar adds lexical candidates, contextual sense ranking and shallow role hypotheses, but does not turn Phase 3 into a general language-understanding system. The canonical capsule can represent semantic distinctions, but that does not mean the acquisition system can infer them. LS-1.1 adds an optional token-level lexical sidecar to Phase 3, preserving all available lemma/POS candidates and senses with exact source offsets while leaving claim generation unchanged. Its WNDB audit checks the SQLite import against the original WNDB files; publisher-level word/relation count differences remain unresolved. See [LS-1.1](Phase_LS1_1/README.md). LS-1.2–LS-1.6 add contextual lexical-overlap ranking, shallow role hypotheses, an 800-case OEWN-derived WSD benchmark, candidate-contrastive scoring and discounted relation-aware evidence. On the 400 polysemous benchmark cases, LS-1.6 selected 34 (8.50% coverage), 20 correct and 14 incorrect (58.82% selective accuracy); the small difference from LS-1.5 is descriptive, with overlapping intervals and no paired significance test. LS-EVAL-1 adds reproducible source-aware evaluation machinery and a frozen 2,897-example Wikipedia entity-disambiguation benchmark across 10 domains. It is not a WordNet WSD replacement and no model has yet been scored on it. See the [lexical-semantic track overview](documentation/LEXICAL-SEMANTIC-TRACK.md), [phase index](documentation/PHASES/README.md), and [LS-EVAL-1 results](Phase_LS_EVAL_1/RESULTS.md). Phase 7.2 dictionary/compression work remains paused pending contextual lexical-semantic research.

The active technical path is deterministic and inspectable. Human annotation, manual adjudication/correction, LLMs, embeddings, and neural extractors are not part of the active plan. Machine-readable structured sources can support deterministic field-level checks; they do not establish general understanding of arbitrary prose.

## Current branch and merge status

The LS-1.2, LS-1.3, LS-1.4, LS-1.5, LS-1.6 and LS-EVAL-1 phase folders and their documentation are present on the consolidated `phase-ls-eval-foundation` branch. Stacked pull requests #11–#16 remain open and unmerged; do not treat these additions as already present on `main`.

## Documentation Hub

Start at the [Knowledge Compression Documentation Hub](documentation/README.md).

- [Review alignment](documentation/REVIEW-ALIGNMENT.md) — the Library review reconciled against actual code, evidence, and roadmap.
- [Authoritative roadmap](documentation/ROADMAP.md)
- [Current lexical-semantic track and benchmark results](documentation/LEXICAL-SEMANTIC-TRACK.md)
- [Architecture](documentation/ARCHITECTURE.md)
- [Phase index](documentation/PHASES/README.md)
- [Planned Phase 0 closure work](documentation/PHASES/PLANNED/README.md)
- [Research gates](documentation/RESEARCH-GATES.md)
- [Evidence and results](documentation/EVIDENCE-AND-RESULTS.md)

## Automation

The generic GitHub Actions phase runner remains manifest-selected and is not repository-wide CI. Dedicated LS workflows now validate LS-0, LS-1 and the integrated LS-1.1–LS-EVAL-1 track on their configured pull-request/push triggers; the Wikipedia capture is manual and frozen-artifact based. See [the workflow inventory and current gaps](docs/AUTOMATION.md).

## Research integrity

- Report source-to-capsule field preservation separately from capsule-to-bytes round-trips.
- Count the complete learned model, dictionary, schema, references, residuals, and headers.
- Compare equivalent information using declared XZ, Zstandard, and grammar baselines.
- Distinguish synthetic raster analysis from natural-image understanding.
- Preserve failed, negative, incomplete, and unmeasured results.
- Do not create another visual-analysis phase without a defined question and stop condition.

## License

Apache License 2.0. See [LICENSE](LICENSE).
