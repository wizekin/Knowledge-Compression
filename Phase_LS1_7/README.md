# LS-1.7 — Primary Machine-Derived Lexical Benchmark

## Research question

Can lexical-sense methods be evaluated on a reproducible benchmark whose binary labels are generated mechanically from explicit sense identifiers in two separately maintained, openly licensed lexical sources?

This phase creates a **machine-derived** Word-in-Context benchmark. It does not claim that the underlying lexicographic content was itself created without humans. The distinction is that no human pair annotation, adjudication, or participant study is performed: labels are generated deterministically from source sense IDs.

## Sources and independence

1. **Wikidata Lexemes** — structured lexeme/sense records and usage examples, CC0. Source family: Wikidata Lexicographical Data. The acquisition query is pinned in `acquire_wikidata.py`; the raw SPARQL result is hashed.
2. **Simple English Wiktionary via Wiktextract** — machine-readable extraction of the Simple English Wiktionary dump. The source content retains Wiktionary's CC BY-SA 4.0 and GFDL licensing; the extractor is a separate transformation, not a new source of lexical facts. Source family: Simple English Wiktionary.

These are separate publishing/curation systems, but shared lexical material and upstream copying are possible. The benchmark builder detects exact and near-duplicate example overlap across sources. It does **not** equate distinct publishers with proof of independent underlying evidence. Any detected cross-source overlap is reported and excluded from the primary cross-source independence claim.

## Label construction

Each normalized example has an explicit source sense identifier. For each lemma and POS, the builder forms:
- positive pair: two distinct examples carrying the same source sense ID;
- negative pair: two examples carrying different source sense IDs.

No gloss-similarity model or LLM generates labels. Pairs are generated within a source only. A lemma is assigned wholly to one split using a fixed SHA-256 seed, preventing the same lemma from appearing in train, validation, and test. Pair selection is deterministic and capped per lemma/sense to prevent prolific entries dominating the benchmark.

## Split policy

- 80% train, 10% validation, 10% test by deterministic lemma hash.
- Test membership is assigned before pair generation and never shuffled or sampled.
- The builder requires both source families to contribute usable examples and requires non-empty train/validation/test splits.
- All output rows retain source, sense-derived label provenance, POS, lemma, and evidence IDs.

## Limitations and acceptance gates

This phase must not be declared complete until a live acquisition run produces a frozen benchmark from both sources and verifies:
1. license/source snapshots and SHA-256 hashes;
2. at least two contributing source families;
3. zero cross-split lemma leakage;
4. exact and high-overlap cross-source sentence leakage audit;
5. per-source and per-POS counts, label balance, and split counts;
6. all benchmark rows trace to two source example records and explicit sense IDs.

The current methods' OEWN dependence is a potential source of lexical-inventory familiarity. Report Wikidata and Wiktionary results separately; do not hide that asymmetry in a pooled score. This benchmark measures machine-derived sense-example discrimination, not broad compositional semantics or general language understanding.

## Run locally

```bash
python -m unittest discover -s Phase_LS1_7/tests -v
python Phase_LS1_7/normalize_sources.py --wiktionary input.jsonl --wikidata-tsv input.tsv --output examples.jsonl
python Phase_LS1_7/build_machine_benchmark.py --input examples.jsonl --registry Phase_LS1_7/source_registry.json --provenance examples.jsonl.provenance.json --output benchmark.jsonl --manifest manifest.json
python Phase_LS1_7/freeze_machine_benchmark.py --benchmark benchmark.jsonl --manifest manifest.json --registry Phase_LS1_7/source_registry.json --output frozen_manifest.json
```

All tests use Python's standard-library `unittest`; pytest is not used.
