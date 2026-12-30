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

Main Phase 1 is implemented as KC-KNOWLEDGE-CAPSULE 1.0.0. GitHub Actions run 56 passed 19/19 tests and the phase runner. Both frozen 0.3S.1 capsules migrated with all seven existing record collections and payloads preserved; the synthetic source-field contract passed 7/7 declared mappings. Main Phase 2 now adds versioned source identity, exact snapshot hashing and explicit field-level provenance links. GitHub Actions run 57 passed 14/14 tests and the runner on Python 3.12. The synthetic fixture verified one structured-record snapshot and six field links. Neither phase establishes fidelity to an external publisher source or the manually curated Phase 0 claims. Phase 0.3X's negative pattern/storage result and unmeasured visual usefulness remain binding.

Natural images and the Knowledge Forest remain conditional research directions. Phases 0.3P–R use a synthetic PBM image and do not demonstrate natural-image semantic decoding.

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

The current GitHub Actions workflow is a selected-phase runner triggered by a phase-manifest change or manual dispatch. It is not a repository-wide pull-request test workflow. See [the actual workflow contract and current gaps](docs/AUTOMATION.md).

## Research integrity

- Report source-to-capsule field preservation separately from capsule-to-bytes round-trips.
- Count the complete learned model, dictionary, schema, references, residuals, and headers.
- Compare equivalent information using declared XZ, Zstandard, and grammar baselines.
- Distinguish synthetic raster analysis from natural-image understanding.
- Preserve failed, negative, incomplete, and unmeasured results.
- Do not create another visual-analysis phase without a defined question and stop condition.

## License

Apache License 2.0. See [LICENSE](LICENSE).
