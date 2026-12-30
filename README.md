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

Phase 0.3X has closed the Phase 0 decision gate; its final CI run passed 12/12 tests, re-ran 84 upstream tests, and rechecked the ten fixed queries on both legacy capsules (20/20). The schema, available excerpt provenance and bounded independent Python decoder gates passed; knowledge-field fidelity remains unestablished, held-out pattern reuse was 0/13, the complete pattern codec lost to every measured baseline, and visual usefulness remains unmeasured. Main Phase 1 may proceed only as knowledge-architecture specification with explicit fidelity contracts. Compression and natural-image claims remain on hold. 0.3U-G and E001 remain optional.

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
