# LS-1.1 — WNDB Coverage Audit and Phase 3 Lexical Integration

**Scope:** bounded lexical-resource integrity audit plus token-level lexical diagnostics integrated with Phase 3. This is not a sentence-semantic engine.

## What this phase does

1. Independently recounts records directly from the pinned OEWN 2026 WNDB archive and compares them with the SQLite database produced by LS-1.
2. Adds a Phase 3 lexical sidecar: each word token receives all lexicon-supported lemma/POS candidates and all available senses, with exact character and UTF-8 byte offsets.
3. Leaves the canonical capsule, claims, residual text, source snapshot and provenance unchanged. Lexical evidence is diagnostic and cannot create a claim.

## Coverage audit interpretation

The publisher reports 136,018 words, 107,535 synsets and 348,517 relations for OEWN 2026 core. LS-1's WNDB import recorded 135,338 distinct lemma/POS entries, 107,535 synsets and 337,692 pointer records. The audit independently recounts the actual WNDB index/data files and compares them with SQLite. A successful match verifies import integrity for those WNDB measures; it does **not** reconcile the publisher's cross-format totals. That discrepancy remains open.

The audit separately reports lemma/POS entries, lemma-sense links, raw word-member slots, distinct normalized synset-member rows, duplicate normalized slots, synset-level pointers and lexical pointers. SQLite stores one normalized `(synset_id, lemma)` membership per synset, so duplicate source slots are reported separately rather than misclassified as missing imports. These measures must not be conflated.

## Phase 3 integration

Run from repository root:

```bash
python Phase_3/run_phase3.py --lexicon-db Phase_LS1/output/lexicon.sqlite
```

This writes `Phase_3/output/lexical_analysis.json`. The sidecar contains token-level candidate lemmas, POS categories, sense IDs and definitions. It is not part of the canonical capsule.

LS-1.1's lexical candidate layer itself does not assign grammatical POS, choose a contextual sense, infer entity identity, expand declared aliases, parse sentence structure, compose word meanings or emit/modify knowledge claims. Later optional LS-1.2 and LS-1.3 diagnostics add lexical-overlap sense ranking and shallow role hypotheses, respectively; they remain separate sidecar annotations and do not modify canonical claims.

## Evaluation boundary

Tests use deterministic fixtures and a fake lexical lookup object for adapter behavior. The GitHub workflow additionally imports the full pinned OEWN resource and runs the real integration. These are machine tests, not human usability evidence or a held-out semantic accuracy benchmark.

## Visual-carrier connection

Lexical normalization and sense-specific alternatives create more distinguishable upstream units for future typed knowledge structures. Preserving token source offsets and sense ambiguity is necessary if those units are later mapped to mathematical visual symbols. This phase does not encode images or PBM, decode natural photographs, or demonstrate visual usefulness.
