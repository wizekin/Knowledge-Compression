# Knowledge Compression

Research software for investigating whether structures and patterns in natural images can serve as carriers or representations for text and knowledge.

## Documentation Hub

The [Knowledge Compression Documentation Hub](documentation/README.md) is the central navigation point for the project. It includes the [latest revised roadmap](documentation/ROADMAP.md), [architecture](documentation/ARCHITECTURE.md), [phase index](documentation/PHASES/README.md), [planned phases after Phase 0.3R](documentation/PHASES/PLANNED/README.md), [research gates](documentation/RESEARCH-GATES.md), [development workflow](documentation/DEVELOPMENT-WORKFLOW.md), and [evidence ledger](documentation/EVIDENCE-AND-RESULTS.md).

## Research boundary

Current stages establish text-derived propositions, evidence links, graph structure, spatial relationships, a synthetic one-bit PBM reference rendering (Phase 0.3P), pixel-only structural analysis of that raster (Phase 0.3Q), and pixel-only Hough line detection (Phase 0.3R). These are preparatory representations. The synthetic PBM is not a natural photograph and does **not** demonstrate natural-image feature detection, image-based encoding, lossless recovery from natural images, or compression.

A binary raster such as PBM is only a direct binary carrier; it is not, by itself, semantic image representation.

The foundational experiments (Phases 0 and 0.2) built source-linked knowledge capsules and demonstrated exact numeric/PBM bitstream round-trips. Their measured XZ results were larger than the comparable plain-language baselines, so they did not demonstrate a compression advantage. Phases 0.3–0.3F examine qualifier-aware matching, bounded sentence extraction, coverage limits, and automated structural/provenance auditing. Same-author annotations and development-set matches are not presented as independent accuracy.

## Automated phase workflow

Phases with a `phase.json` manifest run independently through GitHub Actions. The workflow supports both `phases/<ID>/` and root-level `Phase_<ID>/` folders. The original Phases 0 and 0.2 are retained as historical, manually reproducible baselines and are not currently wired into this manifest-driven workflow. The workflow runs only that phase's unit tests and its declared implementation command. It records logs, outputs, hashes, and run metadata as an Actions artifact.

See [Automation](docs/AUTOMATION.md), [Phase status](docs/PHASE_STATUS.md), and the [Documentation Hub](documentation/README.md).

## Research integrity

- Report only outputs actually produced by the implementation.
- Distinguish structural validation from semantic correctness.
- Preserve source provenance and input/output hashes.
- Do not claim image mapping or compression until directly demonstrated.
- Do not advance to the next phase until the current phase has been inspected and accepted.

## License

Apache License 2.0. See [LICENSE](LICENSE).
