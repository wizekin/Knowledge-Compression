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

Main Phase 1 defines KC-KNOWLEDGE-CAPSULE 1.0.0; historical run 56 passed 19/19 tests before the added typed-role and adversarial cases. Main Phase 2 adds versioned source identity and field-level provenance; historical run 57 passed 14/14 tests. Main Phase 3 adds two deterministic acquisition tracks: explicit structured-JSON import and exact literal surface/relationship rules. GitHub Actions run 65 passed 29/29 tests and both runners. Its synthetic fixtures produced 6 structured-JSON and 4 text-derived claims, all structurally valid and source-linked. These results demonstrate bounded acquisition mechanics only—not external-source fidelity, general prose understanding, semantic truth, compression advantage or visual usefulness. Phase 0.3X's negative pattern/storage result and unmeasured visual usefulness remain binding. Main Phase 4 — Automatic Pattern Discovery — is complete for its bounded synthetic scope; historical run 69 passed 22/22 tests before the added corruption cases. The text track reused 1/1 held-out claims, but its complete codec was 1,338 B versus 557 B raw and 360 B XZ. The structured track reused 0/1 and cost 993 B versus 589 B raw and 388 B XZ; its byte-pair grammar baseline cost 1,403 B. No storage advantage was demonstrated; Main Phase 5 — Mathematical Visual Language and PBM Representation — is complete for a bounded carrier experiment; historical run 71 passed 11/11 tests before the independent-decoder checksum and canonical-JSON cases. The committed PBM fixtures are legacy grammar 1.0.0; the encoder now writes grammar 1.1.0 with an in-band SHA-256 integrity digest. Historical 1.0.0 sizes are not evidence for 1.1.0. Visual usefulness and natural-image semantics remain unmeasured.

Natural images and the Knowledge Forest remain conditional research directions. Phases 0.3P–R use a synthetic PBM image and do not demonstrate natural-image semantic decoding.

**Current priority is lexical-semantic capability, not text compression.** LS-0 audited the existing Phase 3 language-to-knowledge path; LS-1 now adds a versioned lexical foundation backed by Open English WordNet 2026. Its 14 fixture tests and full-resource import passed; the SQLite database contains 135,338 distinct lemma/POS entries, 107,535 synsets and 337,692 WNDB pointers. The synset count matches the publisher's core figure, but the lexical-entry and relation counts remain unreconciled; see [LS-1 results](Phase_LS1/RESULTS.md). The current text adapter recognizes exact configured surface patterns; it does not provide general morphology, POS tagging, synonym handling, word-sense disambiguation, coreference, compositional negation/modality, or paraphrase understanding. The canonical capsule can represent semantic distinctions, but that does not mean the acquisition system can infer them. LS-1.1 adds an optional token-level lexical sidecar to Phase 3, preserving all available lemma/POS candidates and senses with exact source offsets while leaving claim generation unchanged. Its WNDB audit checks the SQLite import against the original WNDB files; publisher-level word/relation count differences remain unresolved. LS-1.7 builds a machine-labelled benchmark from Wiktionary and Wikidata, but its current output is severely source-imbalanced (10,808 vs 112 pairs; only 6 Wikidata test pairs). LS-1.8 inspected the actual DANTE XML structure. LS-1.9 extracted 501,127 examples from the pinned DANTE snapshot, with project-generated structural sense IDs and preserved attribution. A production audit found 4,718 exact example strings reused across distinct sense contexts and 13,765 explicit template-like records. LS-1.10's completed production run produced 874,850 candidate pairs: DANTE 864,354, Simple English Wiktionary 10,402, and Wikidata 94. The three-source candidate correctly remained not frozen because Wikidata had only one held-out lemma and one pair per label. LS-1.11 now builds a primary benchmark only from sources independently meeting the unchanged gates, while retaining underqualified sources separately. LS-1.12 evaluates LS-1.2/1.3/1.5 on that benchmark's untouched test split; its production run succeeded on 83,894 pairs. LS-1.13's production run also succeeded, but the rare-sense proxy selected all test pairs and its polysemous-lemma slice was empty; per-source outputs are source-stratified zero-shot results, not supervised source-held-out transfer. No licensed semantic-domain labels are present. LS-1.14 now implements typed OEWN relation traversal and deterministic retrieval that preserves multiple seed senses; its production run succeeded with 107,535 synsets, 337,692 typed edges, zero dangling targets and 1,500/1,500 sampled pointer lookups matched. This is structural conformance, not independent semantic accuracy. See [LS-1.9](Phase_LS1_9/README.md), [LS-1.10](Phase_LS1_10/README.md), [LS-1.11](Phase_LS1_11/README.md), and [LS-1.12](Phase_LS1_12/README.md), [LS-1.13](Phase_LS1_13/README.md), and [LS-1.14](Phase_LS1_14/README.md). Phase 7.2 dictionary/compression work remains paused pending contextual lexical-semantic research.

The active technical path is deterministic and inspectable. Human annotation, manual adjudication/correction, LLMs, embeddings, and neural extractors are not part of the active plan. Machine-readable structured sources can support deterministic field-level checks; they do not establish general understanding of arbitrary prose.

## Documentation Hub

Start at the [Knowledge Compression Documentation Hub](documentation/README.md).

- [Review alignment](documentation/REVIEW-ALIGNMENT.md) — the Library review reconciled against actual code, evidence, and roadmap.
- [Authoritative roadmap](documentation/ROADMAP.md)
- [Architecture](documentation/ARCHITECTURE.md)
- [Phase index](documentation/PHASES/README.md)
- [Planned Phase 0 closure work](documentation/PHASES/PLANNED/README.md)
- [Research gates](documentation/RESEARCH-GATES.md)
- [Evidence and results](documentation/EVIDENCE-AND-RESULTS.md)

## Automation

The repository contains a repository-wide pull-request test workflow (`repository-tests.yml`) and an end-to-end Phase 0.3J–0.3N regeneration workflow (`phase03j-n.yml`), in addition to the selected-phase, LS, LS-1.6 (`ls1_6.yml`), LS-1.7 (`ls1_7.yml`), LS-1.8 (`ls1_8.yml`), LS-1.9 (`ls1_9.yml`), LS-1.10 (`ls1_10.yml`), LS-1.11 (`ls1_11.yml`), LS-1.12 (`ls1_12.yml`), LS-1.13 (`ls1_13.yml`), LS-1.14 (`ls1_14.yml`), LS-1.15 (`ls1_15.yml`), LS-1.16 (`ls1_16.yml`), LS-1.17 (`ls1_17.yml`), Phase 6, and Phase 7 workflows. LS-1.7 runs its source-import, label-provenance, split-integrity, overlap-filter, and freeze-gate unittests on pull requests; its live external-data acquisition is manual opt-in. LS-1.8 runs DANTE XML structural inspection on pushes to main. LS-1.9 runs extractor fixture tests on pull requests and full DANTE Git LFS extraction on pushes to main. LS-1.10 tests three-source normalization, duplicate filtering, source-stratified pair construction, and a fail-closed three-source freeze gate; its production candidate correctly remained unfrozen because Wikidata lacked held-out yield. LS-1.11 tests source-qualified primary benchmark construction and runs the full acquisition/rebuild/qualification pipeline on pushes to main. LS-1.12 evaluates the frozen primary test split after a successful LS-1.11 run; LS-1.13 consumes the LS-1.12 prediction artifact and frozen LS-1.11 benchmark for source-stratified and lexical stress reports; LS-1.14 builds and evaluates typed OEWN relation retrieval from the pinned lexical database; LS-1.15 integrates existing lexical predictions with typed OEWN graph diagnostics without changing predictions or gold labels; LS-1.16 evaluates single-occurrence contextual WSD on a pinned SemCor/OEWN snapshot using MFS and gloss-overlap Lesk baselines. The LS-1.6 workflow validates its benchmark infrastructure; the LS end-to-end workflow also runs the external-reference evaluation and uploads its report. The repository-wide runner compiles Python sources, validates phase manifests, and runs every discovered standard-library `unittest` suite in isolated processes. It uploads JSON and Markdown reports. Run it locally with `python scripts/run_repository_tests.py`. Live network research experiments remain separate. See [the actual workflow contract and test scope](docs/AUTOMATION.md). The `auto-enable-pr-automerge.yml` workflow automatically updates stale PR branches from `main`, dispatches fresh repository-wide tests for updated branches, and enables GitHub native **Squash Auto-merge**. It runs on PR activity, pushes to `main`, and a 15-minute schedule; it never bypasses branch protection or required checks and never executes PR code. No per-PR action or additional secret is required.

## Research integrity

- Report source-to-capsule field preservation separately from capsule-to-bytes round-trips.
- Count the complete learned model, dictionary, schema, references, residuals, and headers.
- Compare equivalent information using declared XZ, Zstandard, and grammar baselines.
- Distinguish synthetic raster analysis from natural-image understanding.
- Preserve failed, negative, incomplete, and unmeasured results.
- Do not create another visual-analysis phase without a defined question and stop condition.

## License

Apache License 2.0. See [LICENSE](LICENSE).


The active lexical-semantic sequence now includes LS-1.15, an integrated diagnostic that joins existing lexical predictions with typed OEWN graph connectivity. It does not alter predictions or claim independent semantic accuracy; see [LS-1.15](Phase_LS1_15/README.md).


LS-1.15 completed its integrated diagnostic and production evaluation. LS-1.16 now adds a separate single-occurrence contextual WSD reference evaluation on the pinned Global WordNet SemCor reannotation; it compares MFS and gloss-overlap Lesk, and does not claim broad semantic understanding. See [LS-1.16](Phase_LS1_16/README.md).
