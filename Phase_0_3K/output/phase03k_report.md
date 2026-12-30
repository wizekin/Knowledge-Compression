# Phase 0.3K — Candidate Graph Validation

**Result:** STRUCTURAL_VALIDATION_PASS

## Counts

| Measure | Count |
|---|---:|
| Nodes | 125 |
| Edges | 177 |
| Errors | 0 |
| Warnings | 0 |
| Informational notices | 1 |

## Node types

- `candidate_proposition`: 14
- `context_reference`: 4
- `derived_consistency_check`: 1
- `qualifier_constraint`: 8
- `source_sentence`: 24
- `source_text_span`: 74

## Edge types

- `CANDIDATE_CONTEXT_ANTECEDENT`: 2
- `CHECKS_NUMERIC_COMPATIBILITY`: 1
- `CONTAINS_CONTEXT_REFERENCE`: 4
- `CONTAINS_EXACT_SPAN`: 74
- `EXTRACTED_FROM_SENTENCE`: 14
- `QUALIFIES_PROPOSITION`: 8
- `REFINEMENT_TEXT_ANCHOR`: 22
- `TEXT_ANCHOR_FOR_SLOT`: 52

## Errors

None.

## Warnings

None.

## Information

- **CONTEXT_CANDIDATE_RETAINED** — Candidate antecedent remains explicitly unconfirmed.

## Limitations

- Structural consistency does not prove semantic correctness.
- Exact source anchoring does not prove correct interpretation.
- Context candidates are not independently resolved.
- No external source verification is performed.
- No natural-image pattern mapping or compression is performed.

## Connection to natural-image representation

This phase tests whether the text-side graph is a reliable structured input for a later experiment that may map semantic relationships to landmarks and paths in natural-image patterns. It does not perform that mapping.
