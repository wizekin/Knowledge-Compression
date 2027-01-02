# LS-1.14 — Typed semantic connections and deterministic retrieval

## Research question

Can the existing OEWN lexical resource be exposed as a navigable, typed semantic network that retrieves sense-specific connections reproducibly, without collapsing ambiguous lemmas or treating every graph path as semantic entailment?

## Implemented capability

- Resolves an exact normalized lemma and optional lexical POS to all recorded synset senses.
- Preserves each sense as a separate seed node; does not choose a sense without context.
- Traverses OEWN's recorded typed pointers with a maximum depth of three.
- Supports filtering by relation type (for example, hypernym, hyponym, meronym, antonym, entailment, cause, or domain pointers).
- Returns target synset ID, POS, member lemmas, gloss, and the complete typed path.
- Uses deterministic ordering, cycle prevention, and explicit result limits.
- Builds a source-pinned report of relation counts, graph integrity, database hash, and deterministic exact-pointer retrieval conformance.

The implementation does not infer relations absent from OEWN. Multi-hop paths are returned as navigation evidence, not automatically interpreted as transitive entailments.

## Retrieval interface

Build the production report:

```bash
python Phase_LS1/run_ls1.py
python Phase_LS1_14/build_semantic_network.py \
  --database Phase_LS1/output/lexicon.sqlite \
  --output-dir Phase_LS1_14/output
```

Query all recorded senses of a lemma and retrieve direct hypernym/hyponym connections:

```bash
python Phase_LS1_14/build_semantic_network.py \
  --database Phase_LS1/output/lexicon.sqlite \
  --lemma bank --pos noun \
  --relation hypernym --relation hyponym \
  --depth 2 --limit 50
```

The production runner combines the pinned OEWN build and report generation:

```bash
python Phase_LS1_14/run_ls114.py --output-dir Phase_LS1_14/output
```

## Production result

The main-branch production run (Actions run 53276398411; artifact `LS-1.14-semantic-network-evaluation`, ID 18457276629) completed successfully. It rebuilt the pinned Open English WordNet 2026 core and reported:

- 107,535 synsets;
- 185,181 lemma-to-sense links;
- 185,133 synset memberships;
- 337,692 typed relation edges across 24 relation types;
- zero dangling relation targets;
- 1,500 of 1,500 deterministic sampled pointer-retrieval probes matched exactly (100% structural conformance).

The OEWN source archive SHA-256 is `8a53511788bc8c93192bb4abb27a9a0bc257cebe09bfece2a1f6b364d350fb20`; the built database SHA-256 is `2834d13249eeadaa0580904dbd6349f5b5d701bd2a23aa1d26d28494a012e4d9`.

## Evaluation boundary

The production conformance probe deterministically samples recorded OEWN pointer edges and checks whether the retrieval interface returns the exact target for the requested source synset and relation. It measures structural retrieval conformance within the same resource, not independent semantic accuracy, factual truth, or contextual word-sense disambiguation.

No new gold semantic labels are created. The source is Open English WordNet 2026 under CC BY 4.0 with underlying Princeton WordNet licensing; its release digest and the built database digest are recorded. No LLM-generated labels, human annotation, adjudication, or human study is used.

## Natural-image carrier connection

Typed semantic edges and their paths provide candidate structures that could later be represented as mathematical paths in the nature-image carrier. The relation type and source/target sense IDs must remain recoverable; a path should not visually merge distinct senses or imply an unsupported relation. LS-1.14 does not encode or decode forest images and does not claim a visual storage advantage.

## Limitations

- OEWN's relation inventory is curated and incomplete relative to real language use.
- WordNet pointer relations are synset-level resource assertions, not context-sensitive claims.
- A lemma with multiple senses returns multiple independent seed senses.
- A multi-hop path does not by itself prove transitive entailment or factual validity.
- Structural retrieval conformance is not an independent semantic benchmark.
