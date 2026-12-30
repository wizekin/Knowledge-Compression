# Phase 0.3I — Automated Semantic-Consistency Audit

## Result

- Audit result: **STRUCTURAL_CONSISTENCY_PASS_WITH_REVIEW_ITEMS**
- Source sentences: 24
- Phase 0.3H records: 24
- Checks: 157
- Errors: 0 | Warnings: 3 | Informational: 7

Severity counts are counts of individual audit checks, not accuracy or correctness scores.

## Checks by sentence

### GLOBAL — 4 checks, 0 errors, 0 warnings
- **PASS / PASS — FROZEN_SOURCE_HASH**: Phase 0.3E source corpus matches the frozen SHA-256 recorded by Phase 0.3H.
  - Details: `{"sha256": "86e19fbf7841d567e84548445bbe825bcb124dd40a5214ee1d50b0bb8c671583"}`
- **PASS / PASS — H_REPORT_VERSION**: Input report identifies itself as Phase 0.3H.
- **PASS / PASS — RECORD_COVERAGE**: Phase 0.3H contains exactly one record for every source sentence ID.
  - Details: `{"h_records": 24, "source_records": 24}`
- **PASS / PASS — H_SUMMARY_RECONCILIATION**: Phase 0.3H summary counts match the records and context references actually present.
  - Details: `{"declared": {"context_reference_status_counts": {"CONTEXTUAL_EVENT_CANDIDATE_REQUIRES_REVIEW": 1, "RESOLVED_CONTEXTUAL_CANDIDATE": 1, "UNRESOLVED_ATTACHMENT": 1, "UNRESOLVED_MISSING_PRIOR_CONTEXT": 1}, "new_evidence_spans": 22, "new_evidence_spans_exact": 22, "new_evidence_spans_not_found": 0, "refined_sentence_count": 12}, "recomputed": {"context_reference_status_counts": {"CONTEXTUAL_EVENT_CANDIDATE_REQUIRES_REVIEW": 1, "RESOLVED_CONTEXTUAL_CANDIDATE": 1, "UNRESOLVED_ATTACHMENT": 1, "UNRESOLVED_MISSING_PRIOR_CONTEXT": 1}, "new_evidence_spans": 22, "new_evidence_spans_exact": 22, "new_evidence_spans_not_found": 0, "refined_sentence_count": 12}}`

### D01 — 13 checks, 0 errors, 1 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "CANDIDATE_MATCH"}`
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 6, "actual_spans": 6}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 210, "refinement_type": "CLAUSE_DECOMPOSITION", "slot": "destination", "start": 183}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 278, "refinement_type": "CLAUSE_DECOMPOSITION", "slot": "availability_clause", "start": 211}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 154, "refinement_type": "CLAUSE_DECOMPOSITION", "slot": "pipeline_operators", "start": 122}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 178, "refinement_type": "CLAUSE_DECOMPOSITION", "slot": "subsidiary_relation", "start": 156}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 78, "refinement_type": "CLAUSE_DECOMPOSITION", "slot": "approximate_distance", "start": 57}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 78, "refinement_type": "QUALIFIER_PRESERVATION", "slot": "distance", "start": 57}`
- **PASS / PASS — QUALIFIER_OPERATOR_MATCH**: Declared qualifier operator matches the explicit source wording.
  - Details: `{"operator": "APPROX", "path": "distance", "phrase": "around 120 kilometres"}`
- **WARNING / REVIEW — CONTEXT_UNRESOLVED**: Context reference is explicitly unresolved; no antecedent is invented.
  - Details: `{"reference": "They", "status": "UNRESOLVED_MISSING_PRIOR_CONTEXT"}`
- **INFO / INFO — CLAUSE_BOUNDARY_REVIEW_RETAINED**: Phase 0.3H clause-boundary review prompt is retained; this audit does not resolve it.
  - Details: `{"code": "CLAUSE_BOUNDARY_REVIEW"}`

### D02 — 5 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "UNSUPPORTED"}`
- **PASS / PASS — UNSUPPORTED_NOT_PROMOTED**: Unsupported status remains unchanged; refinements are not treated as an extraction.
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 0, "actual_spans": 0}`

### D03 — 5 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "UNSUPPORTED"}`
- **PASS / PASS — UNSUPPORTED_NOT_PROMOTED**: Unsupported status remains unchanged; refinements are not treated as an extraction.
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 0, "actual_spans": 0}`

### D04 — 6 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "CANDIDATE_MATCH"}`
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 1, "actual_spans": 1}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 9, "refinement_type": "QUALIFIER_PRESERVATION", "slot": "time", "start": 0}`
- **PASS / PASS — QUALIFIER_OPERATOR_MATCH**: Declared qualifier operator matches the explicit source wording.
  - Details: `{"operator": "STARTING_FROM", "path": "time", "phrase": "From 2027"}`

### D05 — 5 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "UNSUPPORTED"}`
- **PASS / PASS — UNSUPPORTED_NOT_PROMOTED**: Unsupported status remains unchanged; refinements are not treated as an extraction.
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 0, "actual_spans": 0}`

### D06 — 5 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "UNSUPPORTED"}`
- **PASS / PASS — UNSUPPORTED_NOT_PROMOTED**: Unsupported status remains unchanged; refinements are not treated as an extraction.
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 0, "actual_spans": 0}`

### D07 — 6 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "CANDIDATE_MATCH"}`
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 1, "actual_spans": 1}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 18, "refinement_type": "QUALIFIER_PRESERVATION", "slot": "time", "start": 0}`
- **PASS / PASS — QUALIFIER_OPERATOR_MATCH**: Declared qualifier operator matches the explicit source wording.
  - Details: `{"operator": "END_OF_YEAR", "path": "time", "phrase": "At the end of 2026"}`

### D08 — 9 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "CANDIDATE_MATCH"}`
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 1, "actual_spans": 1}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 57, "refinement_type": "QUALIFIER_PRESERVATION", "slot": "time", "start": 49}`
- **PASS / PASS — QUALIFIER_OPERATOR_MATCH**: Declared qualifier operator matches the explicit source wording.
  - Details: `{"operator": "MID_YEAR", "path": "time", "phrase": "mid-2027"}`
- **PASS / PASS — CONTEXT_ANTECEDENT_SPAN**: Context candidate has an exact antecedent evidence span.
  - Details: `{"antecedent_id": "D07"}`
- **PASS / PASS — CONTEXT_CANDIDATE_EVIDENCE_MATCH**: Candidate antecedent text matches its cited antecedent evidence.
  - Details: `{"antecedent_id": "D07"}`
- **PASS / PASS — CONTEXT_SOURCE_LOCATOR**: Context candidate and antecedent share the same source and locator.
  - Details: `{"antecedent_id": "D07"}`

### D09 — 8 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "CANDIDATE_MATCH"}`
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 3, "actual_spans": 3}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 58, "refinement_type": "PURPOSE_ACTOR_SEPARATION", "slot": "actors", "start": 44}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 42, "refinement_type": "PURPOSE_ACTOR_SEPARATION", "slot": "purpose", "start": 0}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 126, "refinement_type": "PURPOSE_ACTOR_SEPARATION", "slot": "route", "start": 100}`
- **INFO / INFO — CLAUSE_BOUNDARY_REVIEW_RETAINED**: Phase 0.3H clause-boundary review prompt is retained; this audit does not resolve it.
  - Details: `{"code": "CLAUSE_BOUNDARY_REVIEW"}`

### D10 — 4 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "CANDIDATE_MATCH"}`
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 0, "actual_spans": 0}`

### D11 — 5 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "UNSUPPORTED"}`
- **PASS / PASS — UNSUPPORTED_NOT_PROMOTED**: Unsupported status remains unchanged; refinements are not treated as an extraction.
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 0, "actual_spans": 0}`

### D12 — 5 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "UNSUPPORTED"}`
- **PASS / PASS — UNSUPPORTED_NOT_PROMOTED**: Unsupported status remains unchanged; refinements are not treated as an extraction.
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 0, "actual_spans": 0}`

### D13 — 5 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "UNSUPPORTED"}`
- **PASS / PASS — UNSUPPORTED_NOT_PROMOTED**: Unsupported status remains unchanged; refinements are not treated as an extraction.
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 0, "actual_spans": 0}`

### D14 — 5 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "UNSUPPORTED"}`
- **PASS / PASS — UNSUPPORTED_NOT_PROMOTED**: Unsupported status remains unchanged; refinements are not treated as an extraction.
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 0, "actual_spans": 0}`

### D15 — 5 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "UNSUPPORTED"}`
- **PASS / PASS — UNSUPPORTED_NOT_PROMOTED**: Unsupported status remains unchanged; refinements are not treated as an extraction.
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 0, "actual_spans": 0}`

### D16 — 9 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "CANDIDATE_MATCH"}`
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 4, "actual_spans": 4}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 18, "refinement_type": "ROUTE_AND_PURPOSE_SEPARATION", "slot": "actors", "start": 0}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 57, "refinement_type": "ROUTE_AND_PURPOSE_SEPARATION", "slot": "origin", "start": 45}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 68, "refinement_type": "ROUTE_AND_PURPOSE_SEPARATION", "slot": "destination", "start": 58}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 106, "refinement_type": "ROUTE_AND_PURPOSE_SEPARATION", "slot": "purpose", "start": 69}`
- **INFO / INFO — CLAUSE_BOUNDARY_REVIEW_RETAINED**: Phase 0.3H clause-boundary review prompt is retained; this audit does not resolve it.
  - Details: `{"code": "CLAUSE_BOUNDARY_REVIEW"}`

### D17 — 9 checks, 0 errors, 1 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "UNSUPPORTED"}`
- **PASS / PASS — UNSUPPORTED_NOT_PROMOTED**: Unsupported status remains unchanged; refinements are not treated as an extraction.
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 0, "actual_spans": 0}`
- **PASS / PASS — CONTEXT_ANTECEDENT_SPAN**: Context candidate has an exact antecedent evidence span.
  - Details: `{"antecedent_id": "D16"}`
- **PASS / PASS — CONTEXT_CANDIDATE_EVIDENCE_MATCH**: Candidate antecedent text matches its cited antecedent evidence.
  - Details: `{"antecedent_id": "D16"}`
- **PASS / PASS — CONTEXT_SOURCE_LOCATOR**: Context candidate and antecedent share the same source and locator.
  - Details: `{"antecedent_id": "D16"}`
- **WARNING / REVIEW — CONTEXT_EVENT_UNCERTAINTY**: Event-deictic antecedent remains a candidate requiring review, not a resolved fact.
  - Details: `{"antecedent_id": "D16"}`

### D18 — 6 checks, 0 errors, 1 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "CANDIDATE_MATCH"}`
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 0, "actual_spans": 0}`
- **WARNING / REVIEW — CONTEXT_UNRESOLVED**: Context reference is explicitly unresolved; no antecedent is invented.
  - Details: `{"reference": "which", "status": "UNRESOLVED_ATTACHMENT"}`
- **INFO / INFO — CLAUSE_BOUNDARY_REVIEW_RETAINED**: Phase 0.3H clause-boundary review prompt is retained; this audit does not resolve it.
  - Details: `{"code": "CLAUSE_BOUNDARY_REVIEW"}`

### D19 — 4 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "CANDIDATE_MATCH"}`
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 0, "actual_spans": 0}`

### D20 — 6 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "CANDIDATE_MATCH"}`
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 1, "actual_spans": 1}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 16, "refinement_type": "QUALIFIER_PRESERVATION", "slot": "condition", "start": 0}`
- **PASS / PASS — QUALIFIER_OPERATOR_MATCH**: Declared qualifier operator matches the explicit source wording.
  - Details: `{"operator": "CONDITION", "path": "condition", "phrase": "At full capacity"}`

### D21 — 10 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "CANDIDATE_MATCH"}`
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 3, "actual_spans": 3}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 49, "refinement_type": "QUALIFIER_PRESERVATION", "slot": "total_route_distance", "start": 26}`
- **PASS / PASS — QUALIFIER_OPERATOR_MATCH**: Declared qualifier operator matches the explicit source wording.
  - Details: `{"operator": "GT", "path": "total_route_distance", "phrase": "more than 50 kilometers"}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 88, "refinement_type": "ROUTE_COMPONENT_RELATION", "slot": "converted_pipeline_distance", "start": 75}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 177, "refinement_type": "ROUTE_COMPONENT_RELATION", "slot": "newly_constructed_distance", "start": 164}`
- **PASS / PASS — ROUTE_LOWER_BOUND_COMPATIBILITY**: Component sum is compatible with the reported strict lower bound; it does not establish the exact total.
  - Details: `{"component_sum_km": 54, "reported_operator": "GT", "threshold_km": 50}`
- **INFO / INFO — CLAUSE_BOUNDARY_REVIEW_RETAINED**: Phase 0.3H clause-boundary review prompt is retained; this audit does not resolve it.
  - Details: `{"code": "CLAUSE_BOUNDARY_REVIEW"}`

### D22 — 7 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "CANDIDATE_MATCH"}`
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 1, "actual_spans": 1}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 74, "refinement_type": "QUALIFIER_PRESERVATION", "slot": "annual_transport_quantity", "start": 36}`
- **PASS / PASS — QUALIFIER_OPERATOR_MATCH**: Declared qualifier operator matches the explicit source wording.
  - Details: `{"operator": "LTE", "path": "annual_transport_quantity", "phrase": "up to 50,000 tons of hydrogen per year"}`
- **INFO / INFO — CLAUSE_BOUNDARY_REVIEW_RETAINED**: Phase 0.3H clause-boundary review prompt is retained; this audit does not resolve it.
  - Details: `{"code": "CLAUSE_BOUNDARY_REVIEW"}`

### D23 — 4 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "CANDIDATE_MATCH"}`
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 0, "actual_spans": 0}`

### D24 — 7 checks, 0 errors, 0 warnings
- **PASS / PASS — SOURCE_SENTENCE_IDENTITY**: Phase 0.3H sentence text matches the frozen source record.
- **PASS / PASS — ORIGINAL_PREDICTION_PRESERVED**: Embedded Phase 0.3E prediction matches the original prediction artifact.
- **PASS / PASS — ORIGINAL_STATUS_PRESERVED**: Original extraction status is preserved.
  - Details: `{"status": "CANDIDATE_MATCH"}`
- **PASS / PASS — ROW_TRACE_COUNTER_RECONCILIATION**: Per-sentence Phase 0.3H trace counters match the evidence spans in that record.
  - Details: `{"actual_exact": 1, "actual_spans": 1}`
- **PASS / PASS — REFINEMENT_EVIDENCE_SPAN**: Refinement evidence is an exact source substring at the recorded offsets.
  - Details: `{"end": 34, "refinement_type": "QUALIFIER_PRESERVATION", "slot": "route_distance", "start": 7}`
- **PASS / PASS — QUALIFIER_OPERATOR_MATCH**: Declared qualifier operator matches the explicit source wording.
  - Details: `{"operator": "APPROX", "path": "route_distance", "phrase": "approximately 130-kilometre"}`
- **INFO / INFO — CLAUSE_BOUNDARY_REVIEW_RETAINED**: Phase 0.3H clause-boundary review prompt is retained; this audit does not resolve it.
  - Details: `{"code": "CLAUSE_BOUNDARY_REVIEW"}`

## Interpretation limits

- This is a deterministic consistency audit, not a general natural-language understanding system.
- A PASS means only that a specified structural or rule-based invariant passed.
- Exact source spans establish textual anchoring, not that a field has the correct meaning.
- Qualifier checks cover only the explicit operator vocabulary listed in the implementation.
- Context candidates are checked for traceability and provenance, not independently resolved semantically.
- No external source truth, factual accuracy, completeness, or independent validation is established.
- The 24 sentences are development data and are not a held-out generalization test.
- No natural-image encoding, semantic image path discovery, or compression is demonstrated.

## Connection to natural-image representation

A consistency-audited proposition graph could later provide candidate node and edge constraints for assigning semantic landmarks and paths in natural images. Phase 0.3I audits text-side relations and qualifiers only; it does not map them into image structures.
