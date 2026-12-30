# LS-0 — Lexical-Semantic Baseline Audit

**Status:** implementation packet; generated baseline report is authoritative for the run.

## Purpose

Characterize the current system before adding lexical or semantic machinery. LS-0 is an audit and diagnostic harness, not a language-understanding implementation and not a semantic-accuracy benchmark.

## Repository evidence inspected

- `Phase_3/acquisition.py`: text acquisition compiles exact, case-sensitive, full-line regular expressions from declared literal prefixes/connectors/suffixes and declared entity aliases. A claim is emitted only for exactly one matching rule. Unmatched and multiply matched lines remain residuals.
- `Phase_3/structured_import.py`: structured records are mapped from explicitly declared JSON fields; it does not infer meanings or relations absent from the source mapping.
- `Phase_3/README.md`: explicitly describes the text adapter as bounded surface-pattern extraction, not general NLP.
- `Phase_1` canonical capsule and validator: typed entities, predicates, ordered roles, claims, qualifiers, polarity, modality, evidence and provenance are representable, but the schema does not itself interpret prose.

## Diagnostic design

The runner uses the existing Phase 3 acquisition function and its checked-in synthetic rule specification. Twelve small probes test:
- two exact configured positive controls;
- lexical variation (synonym, inflection, case, unregistered alias);
- syntactic variation (passive voice and role/word-order changes);
- compositional distinctions (negation and modality);
- reference resolution (pronoun);
- context-sensitive word meaning (two uses of *bank*).

The probes are diagnostic inputs, not externally sourced semantic gold labels. Their outcomes measure what the current exact-rule adapter emits; a residual is not treated as proof that two sentences are or are not semantically equivalent. No human participants, human annotation, human adjudication, LLM, embedding model, or neural extractor is used.

## Run

From repository root:

    python -m unittest discover -s Phase_LS0/tests -v
    python Phase_LS0/run_ls0.py

Python 3.12 standard library plus the existing Phase 3 and Phase 1 modules.

## Interpretation and limits

The expected baseline is two exact-rule matches and ten residuals. This is a conformance characterization of one synthetic fixture and one configured rule set, not a general language benchmark. The audit does not claim semantic correctness, broad lexical coverage, or factual understanding.

## Connection to the visual-carrier objective

The canonical capsule already provides typed records that could later be mapped to mathematical visual structures. LS-0 tests whether the upstream language-to-knowledge transformation can supply meaningful, distinguishable structures before any visual carrier is optimized. No image or PBM encoding is changed in this phase.
