# Phase 0.3H — Context and Proposition Refinement

## Scope

Adds deterministic, source-traced refinements to Phase 0.3E records. Original predictions are preserved. Contextual references are candidates or explicit unresolved items; unsupported records remain unsupported.

## Summary

- Input sentences: 24
- Refined records: 12
- Original Phase 0.3E statuses: `{'CANDIDATE_MATCH': 14, 'UNSUPPORTED': 10}`
- Context-reference statuses: `{'UNRESOLVED_MISSING_PRIOR_CONTEXT': 1, 'RESOLVED_CONTEXTUAL_CANDIDATE': 1, 'CONTEXTUAL_EVENT_CANDIDATE_REQUIRES_REVIEW': 1, 'UNRESOLVED_ATTACHMENT': 1}`
- New source spans: 22 (22 exact; 0 not found)

## Context and proposition refinements

### D01
**Original status:** CANDIDATE_MATCH — TRANSPORTED_TO
- Context `They`: **UNRESOLVED_MISSING_PRIOR_CONTEXT**; candidate: not assigned (source sentence n/a).
  - The antecedent is not present in the 24-sentence corpus. Do not substitute a guessed entity.
- **CLAUSE_DECOMPOSITION**: `{"transport_destination": "Evonik’s Marl Chemical Park", "availability_statement": "hydrogen is available for industrial production processes", "pipeline_operators_text": "Nowega and OGE as well as SYNEQT", "subsidiary_statement": "SYNEQT is described as a subsidiary of Evonik"}`
  - Separates destination, downstream availability, named operators, subsidiary description and approximate distance. The transported subject remains unresolved.
- **QUALIFIER_PRESERVATION**: `{"distance": {"source_phrase": "around 120 kilometres", "operator": "APPROX"}}`
  - Retains the source qualifier as an operator; the numeric value is not treated as an exact equality.
### D04
**Original status:** CANDIDATE_MATCH — SCHEDULED_OPERATION_CAPACITY
- **QUALIFIER_PRESERVATION**: `{"time": {"source_phrase": "From 2027", "operator": "STARTING_FROM"}}`
  - Retains the source qualifier as an operator; the numeric value is not treated as an exact equality.
### D07
**Original status:** CANDIDATE_MATCH — BEGIN_STORAGE_ACTIVITY
- **QUALIFIER_PRESERVATION**: `{"time": {"source_phrase": "At the end of 2026", "operator": "END_OF_YEAR"}}`
  - Retains the source qualifier as an operator; the numeric value is not treated as an exact equality.
### D08
**Original status:** CANDIDATE_MATCH — SCHEDULED_START_OPERATIONS
- Context `The facility`: **RESOLVED_CONTEXTUAL_CANDIDATE**; candidate: first commercial cavern storage facility for hydrogen in Europe (source sentence D07).
  - Contextual candidate only; this is not independent semantic validation.
- **QUALIFIER_PRESERVATION**: `{"time": {"source_phrase": "mid-2027", "operator": "MID_YEAR"}}`
  - Retains the source qualifier as an operator; the numeric value is not treated as an exact equality.
### D09
**Original status:** CANDIDATE_MATCH — CONVERT_PIPELINE_BETWEEN
- **PURPOSE_ACTOR_SEPARATION**: `{"actors": "OGE and Nowega", "purpose": "connect additional industrial customers", "route": "Legden to Dorsten"}`
  - The purpose phrase is not part of the actor slot.
### D16
**Original status:** CANDIDATE_MATCH — BUILD_PIPELINE_FROM_TO
- **ROUTE_AND_PURPOSE_SEPARATION**: `{"actors": "OGE and Thyssengas", "pipeline_origin": "Dorsten", "pipeline_destination": "Hamborn", "connection_purpose": "connect the steelworks in Duisburg"}`
  - Keeps the pipeline endpoint Hamborn distinct from the industrial customer location Duisburg.
### D17
**Original status:** UNSUPPORTED — None
- Context `This`: **CONTEXTUAL_EVENT_CANDIDATE_REQUIRES_REVIEW**; candidate: build a new pipeline from Dorsten to Hamborn (source sentence D16).
  - Contextual candidate only; this is not independent semantic validation.
### D18
**Original status:** CANDIDATE_MATCH — CONNECTION_VIA_PIPELINES
- Context `which`: **UNRESOLVED_ATTACHMENT**; candidate: not assigned (source sentence n/a).
  - The relative clause attachment is not resolved by this deterministic phase.
### D20
**Original status:** CANDIDATE_MATCH — PRODUCTION_RATE
- **QUALIFIER_PRESERVATION**: `{"condition": {"source_phrase": "At full capacity", "operator": "CONDITION"}}`
  - Retains the source qualifier as an operator; the numeric value is not treated as an exact equality.
### D21
**Original status:** CANDIDATE_MATCH — ROUTE_COMPOSITION
- **QUALIFIER_PRESERVATION**: `{"total_route_distance": {"source_phrase": "more than 50 kilometers", "operator": "GT", "numeric_threshold": 50}}`
  - Retains the source qualifier as an operator; the numeric value is not treated as an exact equality.
- **ROUTE_COMPONENT_RELATION**: `{"converted_component_km": 41, "newly_constructed_component_km": 13, "component_sum_km": 54, "reported_total_operator": "GT", "reported_total_threshold_km": 50, "arithmetic_status": "54 km is consistent with a statement that the route is more than 50 km; equality is not asserted."}`
  - Arithmetic is a derived consistency check, not a replacement for the source statement.
### D22
**Original status:** CANDIDATE_MATCH — ANNUAL_TRANSPORT_LIMIT
- **QUALIFIER_PRESERVATION**: `{"annual_transport_quantity": {"source_phrase": "up to 50,000 tons of hydrogen per year", "operator": "LTE", "numeric_limit": 50000, "unit": "tons", "period": "year"}}`
  - Retains the source qualifier as an operator; the numeric value is not treated as an exact equality.
### D24
**Original status:** CANDIDATE_MATCH — EXISTING_ROUTE_CONVERSION
- **QUALIFIER_PRESERVATION**: `{"route_distance": {"source_phrase": "approximately 130-kilometre", "operator": "APPROX"}}`
  - Retains the source qualifier as an operator; the numeric value is not treated as an exact equality.

## Limitations

- All refinements are deterministic, corpus-specific rules, not general natural-language understanding.
- Contextual antecedents are labelled candidates and retain source-sentence traces; they are not independent human validation.
- The 24 sentences are development data, not a held-out evaluation set.
- No external source truth, factual accuracy, or completeness is verified.
- No text-to-natural-image encoding, image path semantics, or compression is demonstrated.

## Connection to natural-image representation

If later validated, refined propositions and their typed relations can supply candidate semantic nodes and edges. These may later be mapped to meaningful landmarks and paths in natural images; this phase only structures textual propositions and does not yet encode them into images.
