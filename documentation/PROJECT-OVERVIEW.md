# Knowledge Compression — Project Overview

## Purpose

Knowledge Compression investigates whether source-grounded information can be transformed into linked, reusable, mathematical and visual knowledge structures, then reconstructed and processed by a shared, independently implemented decoder.

The project is broader than shortening a text file. A semantic knowledge record may preserve represented propositions and their relationships without preserving the original paragraph byte-for-byte. That distinction must remain explicit in every result.

The long-term question is whether a symbolic representation can preserve knowledge distinctions, reuse recurring structures, and support a useful visual carrier or navigation scheme—possibly with a measurable storage advantage over fair conventional alternatives.

Natural images are part of the original motivation, not a proven requirement. A photograph has no inherent claim meaning. A shared binding is required to map visual features to registered concepts, and the cost of that binding must be counted.

## Four independent objectives

| Objective | Success means | Does not prove it |
|---|---|---|
| Knowledge fidelity | Concepts/entities, typed roles, claims, qualifiers, contexts, and evidence survive transformation | Valid JSON or a plausible diagram |
| Learning efficiency | Reuse reduces future correction/review effort without increasing incorrect interpretations | Counting repeated phrases |
| Visual usefulness | A visual representation improves a defined retrieval, comparison, recognition, or navigation task | Generating a PBM or preview |
| Storage efficiency | Complete representation is smaller than an equivalent baseline after shared resources and metadata are counted | A small payload that excludes dictionaries and decoder resources |

A pass in one dimension cannot compensate for a failure in another.

## Reconstruction targets

1. **Exact source-text recovery:** original bytes, encoding, spelling, capitalization, whitespace, punctuation, and layout. Claim only after byte-for-byte comparison.
2. **Semantic knowledge reconstruction:** all represented claims, roles, qualifiers, contexts, sources, and evidence. Original sentence wording need not be recoverable.
3. **PBM carrier recovery:** serialized bytes extracted from PBM P4 and decoded into the canonical object. This does not prove a natural photograph contains semantic knowledge.
4. **Human-readable visualization:** a separate graph or symbolic view. It is not the payload unless the format says so and an independent decoder proves recovery.

## Core commitments

- Canonical objects take priority over their labels and visual positions.
- Concept/entity identity is independent of the written label.
- Predicate roles are ordered and typed.
- Claims are separate from evidence; contradictory claims remain separate.
- Negation, uncertainty, modality, scope, dates, units, and numeric qualifiers are explicit.
- Unknown or ambiguous input stays unresolved rather than receiving an invented meaning.
- A pattern is promoted only after fidelity checks and full-cost measurement.
- Mathematical uniqueness and reversibility do not guarantee compactness.

## System boundaries

Knowledge Compression owns its data model, rules, tests, reports, and decoder. USG-Workbench and ORE-Neurocomputational are experimental research sources, not trusted runtime dependencies. Their ideas may be adapted only after independent implementation and validation.

DWB and literal-text compression experiments are separate projects. Their codecs and dictionaries must not silently become part of this system.

## Present evidence and limits

The repository has demonstrated source-linked capsule records, deterministic query checks, exact numeric/PBM bitstream round-trips, incremental source integration, bounded proposition and structural experiments, a synthetic visual specification/raster, pixel-only occupancy/component analysis, and pixel-only Hough line candidates on that synthetic raster.

It has **not** demonstrated general understanding of arbitrary prose, semantic object recognition from photographs, natural-image decoding, lossless recovery of knowledge from natural photographs, or a compression advantage. The Phase 0 and 0.2 XZ-compressed numeric representations were larger than the corresponding compressed text baselines.

### Current lexical-semantic work

The active priority is the LS track, which improves lexical and contextual interpretation before downstream carrier optimization. LS-1 supplies a pinned OEWN lexical index; LS-1.1 audits the WNDB import and adds a diagnostic Phase 3 token sidecar; LS-1.2/LS-1.3 add contextual overlap and shallow role hypotheses; LS-1.4 freezes an 800-example OEWN-derived WSD benchmark; LS-1.5/LS-1.6 investigate candidate-contrastive and relation-aware evidence. On the 400 polysemous cases, LS-1.6 selected 34 (20 correct, 14 incorrect), giving 58.82% selective accuracy at 8.50% coverage. This is a small descriptive result on an intrinsic, repeatedly reused benchmark, not proof of general WSD.

LS-EVAL-1 adds reproducible source-aware evaluation machinery and a frozen 2,897-example Wikipedia entity-disambiguation benchmark across 10 domains. Its labels are inherited from editorial internal links; it is **not** a WSD benchmark and no model has yet been evaluated on it. An independent licensed WSD-compatible corpus remains necessary before LS-1.7 or cross-source WSD claims.

The LS-1.2–LS-EVAL-1 folders and updates are on consolidated branch `phase-ls-eval-foundation`; PRs #11–#16 remain open and unmerged. They are not yet on `main`. See the [lexical-semantic track overview](LEXICAL-SEMANTIC-TRACK.md).

See the [roadmap](ROADMAP.md), [phase index](PHASES/README.md), and [evidence ledger](EVIDENCE-AND-RESULTS.md).
