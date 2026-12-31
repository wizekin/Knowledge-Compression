# Main Phase 3 — Deterministic Knowledge Acquisition

**Status:** bounded implementation; the selected GitHub Actions run records the authoritative test result.

## Purpose

Turn bounded source material into Phase 1 canonical Knowledge Capsule records while preserving exact source references and independently verifiable snapshots. Phase 3 is the acquisition step between Phase 2 provenance and Phase 4 pattern discovery.

## Two bounded acquisition tracks

### A. Structured JSON import

A strict importer maps a normalized JSON source containing entities, predicate definitions and relation records into the canonical capsule. Entity IDs, predicate IDs, ordered roles and relation arguments are taken only from declared fields. Qualifier values retain JSON types, including the distinctions between false, zero and explicit null. Missing polarity/modality are represented as unknown. Unknown or missing relation fields, unresolved IDs and role-set mismatches fail closed.

Each imported relation is linked to its exact JSON Pointer in the source snapshot. The verifier checks source bytes, row hashes, ordered role bindings, entity references, typed qualifiers, epistemic states and claim/evidence/excerpt cross-links. The importer does not infer entities, predicates or facts.

### B. Literal surface/relationship extraction

A UTF-8 text adapter handles one candidate statement per line with an explicit, versioned rule specification. Each rule declares exact literal text before, between and after two entity slots; allowed entity IDs and exact surface aliases; predicate ID; ordered roles; polarity; and modality.

Matching is case-sensitive and exact. It does not use fuzzy matching, stemming, embeddings, an LLM or statistical NLP. A line becomes a claim only when exactly one rule matches. No match is retained as an unmatched residual; multiple matches are retained as ambiguous residuals and produce no claim. Alias collisions and invalid role definitions fail closed.

This is a bounded surface-pattern extractor, not general natural-language understanding. It extracts only relationships explicitly declared in the rule file. It does not infer transitive relations, entity identity, missing qualifiers, or truth.

## Canonical output

Both tracks produce a Phase 1 KC-KNOWLEDGE-CAPSULE 1.0.0:
- SOURCE records with declared identity and exact snapshot digest;
- ENTITY records from explicit registries;
- PREDICATE records with ordered roles;
- CLAIM records with ordered typed entity references;
- EXCERPT and EVIDENCE records linked to each acquired claim;
- CONTEXT membership;
- empty PATTERN and VISUAL_BINDING collections.

Evidence stance is mentions: matched source data is linked to a claim but is not represented as independent proof of truth.

## Source provenance

Structured JSON imports use exact JSON Pointer locators to source relation rows. Text extraction uses UTF-8 byte-range locators (end-exclusive) into the exact source snapshot. Both verifiers check snapshot bytes, scoped hashes and claim/evidence/excerpt links. Text locators also check line boundaries and line numbers.

A snapshot is the exact supplied fixture data. This does not mean it is a complete publisher document or an authenticated external source.

## Run

From repository root:

    python -m unittest discover -s Phase_3/tests -v
    python Phase_3/run_phase3.py
    # Optional lexical sidecar (requires the LS-1 SQLite database):
    python Phase_3/run_phase3.py --lexicon-db Phase_LS1/output/lexicon.sqlite

Python 3.12 standard library only. With the optional database, Phase 3 writes `output/lexical_analysis.json`: token-level candidate lemmas, POS categories, all available senses and exact source offsets. It also adds LS-1.2 contextual lexical-overlap ranking and LS-1.3 shallow grammatical-role hypotheses with role-weighted gloss/member overlap. Both are diagnostic heuristics; their scores are not probabilities, and neither is a general parser or compositional semantic model. The sidecar does not modify claims, residuals, capsules or provenance; see [LS-1.1](../Phase_LS1_1/README.md), [LS-1.2](../Phase_LS1_2/README.md) and [LS-1.3](../Phase_LS1_3/README.md).

## Connection to the visual-carrier objective

Both acquisition tracks supply source-traceable, typed entities and ordered relationships as candidate information units for a future mathematical visual grammar. Exact source references allow later symbols to remain traceable to originating text or structured fields. This phase does not design symbols, encode pixels, decode natural photographs, or demonstrate compression or visual usefulness.

## Limitations

- Both conformance fixtures are synthetic and intentionally small.
- Structured import requires a normalized, explicitly mapped JSON representation.
- Text extraction supports one candidate statement per line and explicit literal two-slot rules only. Optional LS-1 diagnostics annotate tokens and propose limited local grammatical roles; they do not provide general sentence parsing or semantic interpretation.
- No external publisher content, general prose understanding, semantic correctness, source truth, compression advantage, or visual usefulness is established.
