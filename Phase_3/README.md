# Main Phase 3 — Deterministic Knowledge Acquisition

**Status:** bounded implementation; the selected GitHub Actions run records the authoritative test result.

## Purpose

Turn bounded source text into Phase 1 canonical Knowledge Capsule records while preserving exact source spans and a separately verifiable source snapshot. Phase 3 is the acquisition step between Phase 2 provenance and Phase 4 pattern discovery.

## Supported acquisition method

The adapter handles UTF-8 text with one candidate statement per line and an explicit, versioned rule specification. Each rule declares exact literal text before, between and after two entity slots; the allowed entity IDs and exact surface aliases for each slot; a predicate ID; ordered role names; polarity; and modality.

The matcher is case-sensitive and exact. It does not use fuzzy matching, stemming, embeddings, an LLM, statistical NLP or inferred entities. A line becomes a claim only when exactly one rule matches. No match is retained as an unmatched residual; multiple matches are retained as ambiguous residuals and produce no claim. Alias collisions and invalid role definitions fail closed.

This is a bounded surface-pattern extractor, not general natural-language understanding. It extracts only relationships explicitly declared in the rule file. It does not infer transitive relations, entity identity, missing qualifiers, or truth.

## Canonical output

The acquisition creates a Phase 1 KC-KNOWLEDGE-CAPSULE 1.0.0:
- SOURCE with declared identity and exact snapshot digest;
- ENTITY records from the explicit entity registry (no entity invention);
- PREDICATE records with ordered roles;
- CLAIM records with ordered typed entity references and rule-declared polarity/modality;
- EXCERPT and EVIDENCE records linked to each acquired claim;
- CONTEXT membership;
- empty PATTERN and VISUAL_BINDING collections.

Evidence stance is mentions: the matched text is linked to the claim but is not represented as independent proof of truth.

## Source provenance

KC-TEXT-SOURCE-PROVENANCE 1.0.0 stores the exact supplied UTF-8 source bytes and SHA-256 scope. Every acquired claim, evidence record and excerpt has a byte-range locator (end-exclusive) into the snapshot, plus an excerpt hash. The verifier checks snapshot bytes, UTF-8 decoding, excerpt contents, hashes, line numbers and capsule cross-links.

The snapshot is the exact supplied fixture text. This does not mean it is a complete publisher document or an authenticated external source.

## Run

From repository root:

    python -m unittest discover -s Phase_3/tests -v
    python Phase_3/run_phase3.py

Python 3.12 standard library only.

## Connection to the visual-carrier objective

Phase 3 supplies source-traceable, typed entities and ordered relationships as candidate information units for a future mathematical visual grammar. Exact byte spans allow later symbols to remain traceable to their originating text. This phase does not design symbols, encode pixels, decode natural photographs, or demonstrate compression or visual usefulness.

## Limitations

- The conformance fixture is synthetic and intentionally small.
- Supported text form is one candidate statement per line.
- Only explicit literal two-slot rules are supported.
- Matching is exact and case-sensitive.
- No external publisher content, general prose extraction, semantic correctness, source truth, compression advantage, or visual usefulness is established.
