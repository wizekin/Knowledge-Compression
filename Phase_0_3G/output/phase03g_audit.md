# Phase 0.3G — Artifact and Evidence-Trace Audit

## Scope

This audit checks the actual Phase 0.3E JSON artifacts: input/prediction correspondence, IDs, run-summary consistency, source-text offsets, evidence-to-slot links, and heuristic review flags.

It does **not** establish semantic correctness, factual truth, completeness, or generalization.

## Counts

- Source sentences: 24
- Candidate predictions: 14
- Unsupported sentences: 10
- Evidence spans: 52
- Slots without direct source spans: 0
- Issues: 16 ({'WARNING': 4, 'INFO': 12})

## Integrity

- `prediction_ids_match_source_ids`: **True**
- `unsupported_ids_match_status_in_predictions`: **True**
- `all_inputs_have_prediction_records`: **True**
- `input_hash_matches_phase03e_build`: **True**
- `run_summary_matches_artifacts`: **True**

## Issues

- **WARNING — POTENTIAL_REFERENCE_DEPENDENCY** — D01: Sentence contains pronouns or demonstratives that may require context; this audit does not resolve their referents.
  - Details: `{"terms": ["They"]}`
- **INFO — POTENTIAL_COMPOUND_OR_QUALIFIED_SENTENCE** — D01: Sentence may contain coordinated clauses or qualifiers; inspect whether one extracted frame captures all proposition units.
- **INFO — QUANTITY_OR_TIME_QUALIFIER_PRESENT** — D01: A bound, approximation, or deadline qualifier occurs in the source; verify that the proposition preserves it.
- **INFO — POTENTIAL_COMPOUND_OR_QUALIFIED_SENTENCE** — D09: Sentence may contain coordinated clauses or qualifiers; inspect whether one extracted frame captures all proposition units.
- **INFO — POTENTIAL_COMPOUND_OR_QUALIFIED_SENTENCE** — D16: Sentence may contain coordinated clauses or qualifiers; inspect whether one extracted frame captures all proposition units.
- **WARNING — POTENTIAL_REFERENCE_DEPENDENCY** — D18: Sentence contains pronouns or demonstratives that may require context; this audit does not resolve their referents.
  - Details: `{"terms": ["which"]}`
- **INFO — POTENTIAL_COMPOUND_OR_QUALIFIED_SENTENCE** — D18: Sentence may contain coordinated clauses or qualifiers; inspect whether one extracted frame captures all proposition units.
- **WARNING — POTENTIAL_REFERENCE_DEPENDENCY** — D21: Sentence contains pronouns or demonstratives that may require context; this audit does not resolve their referents.
  - Details: `{"terms": ["which"]}`
- **INFO — POTENTIAL_COMPOUND_OR_QUALIFIED_SENTENCE** — D21: Sentence may contain coordinated clauses or qualifiers; inspect whether one extracted frame captures all proposition units.
- **INFO — QUANTITY_OR_TIME_QUALIFIER_PRESENT** — D21: A bound, approximation, or deadline qualifier occurs in the source; verify that the proposition preserves it.
- **INFO — ROUTE_COMPONENTS_EXCEED_LOWER_BOUND** — D21: Component sum exceeds the stated lower bound; this is not inherently contradictory.
  - Details: `{"component_sum": 54.0, "lower_bound": 50}`
- **INFO — POTENTIAL_COMPOUND_OR_QUALIFIED_SENTENCE** — D22: Sentence may contain coordinated clauses or qualifiers; inspect whether one extracted frame captures all proposition units.
- **INFO — QUANTITY_OR_TIME_QUALIFIER_PRESENT** — D22: A bound, approximation, or deadline qualifier occurs in the source; verify that the proposition preserves it.
- **WARNING — POTENTIAL_REFERENCE_DEPENDENCY** — D24: Sentence contains pronouns or demonstratives that may require context; this audit does not resolve their referents.
  - Details: `{"terms": ["which"]}`
- **INFO — POTENTIAL_COMPOUND_OR_QUALIFIED_SENTENCE** — D24: Sentence may contain coordinated clauses or qualifiers; inspect whether one extracted frame captures all proposition units.
- **INFO — QUANTITY_OR_TIME_QUALIFIER_PRESENT** — D24: A bound, approximation, or deadline qualifier occurs in the source; verify that the proposition preserves it.

## Interpretation limits

- A correct source span proves only that the recorded text occurs at the stated offsets; it does not prove that the slot is semantically correct.
- A slot without a span may be a rule-supplied constant or inference; this audit flags it but cannot decide whether it is justified.
- Heuristic pronoun, qualifier, and compound-sentence alerts are review prompts, not NLP resolution.
- The audit cannot discover missing propositions or omitted slots without a trusted reference annotation.
- The audit does not verify external source truth, factual accuracy, or independent generalization.
- The 24-sentence corpus is development data because Phase 0.3E rules were designed after inspection; no held-out accuracy claim is possible.

## Connection to the main Knowledge Compression idea

If later validated, proposition slots and relations may form candidate semantic graph nodes/edges that could be explored as landmarks for mathematical paths in natural images. This phase does not encode text into images or demonstrate image compression.
