# Phase 0.3N — Spatial Model Refinement

- Schema: `0.3N-1`
- Source corpus SHA-256: `86e19fbf7841d567e84548445bbe825bcb124dd40a5214ee1d50b0bb8c671583`
- Model SHA-256: `c15c2bbde9e997c476dba6300d0ecbd96d94f488148c3c14c1d2360d7fe5b182`

## Summary

| Measure | Count |
|---|---:|
| input measurements | 6 |
| single unit bindings | 1 |
| ambiguous unit bindings | 5 |
| qualifiers bound | 3 |
| qualifiers unresolved | 5 |
| location labels refined | 1 |
| location identity merges | 0 |
| derived checks | 1 |
| context references preserved | 4 |
| context only sentences | 10 |
| review items preserved | 25 |

## Measurement bindings

- **measurement:D01:distance**: 120 — BOUND_SINGLE_EXPLICIT_UNIT_CANDIDATE; SOURCE_NUMERIC_VALUE.
- **measurement:D21:total_route_distance**: 50 — AMBIGUOUS_UNIT_TO_MEASUREMENT_ASSOCIATION; LOWER_BOUND_THRESHOLD_REFERENCE.
- **measurement:D21:converted_distance**: 41 — AMBIGUOUS_UNIT_TO_MEASUREMENT_ASSOCIATION; SOURCE_NUMERIC_VALUE.
- **measurement:D21:newly_constructed_distance**: 13 — AMBIGUOUS_UNIT_TO_MEASUREMENT_ASSOCIATION; SOURCE_NUMERIC_VALUE.
- **measurement:D24:route_distance**: 130 — AMBIGUOUS_UNIT_TO_MEASUREMENT_ASSOCIATION; SOURCE_NUMERIC_VALUE.
- **measurement:D24:existing_pipeline_distance**: 115 — AMBIGUOUS_UNIT_TO_MEASUREMENT_ASSOCIATION; SOURCE_NUMERIC_VALUE.

## Qualifier bindings

- qualifier:D01:1:1: `APPROX` → measurement:D01:distance.
- qualifier:D04:0:2: `STARTING_FROM` → unresolved.
- qualifier:D07:0:3: `END_OF_YEAR` → unresolved.
- qualifier:D08:0:4: `MID_YEAR` → unresolved.
- qualifier:D20:0:5: `CONDITION` → unresolved.
- qualifier:D21:0:6: `GT` → measurement:D21:total_route_distance.
- qualifier:D22:0:7: `LTE` → unresolved.
- qualifier:D24:0:8: `APPROX` → measurement:D24:route_distance.

## Location label refinement

- location:0000: `Evonik’s Marl Chemical Park`; description retained separately: `where the hydrogen is available for industrial production processes`.

## Interpretation limits

- Unit normalization is lexical normalization, not measurement conversion.
- Multiple unit candidates are not assigned by list order.
- A qualifier binds to a measurement only through an exact component-path match.
- A GT threshold is not represented as an exact measured value.
- Derived arithmetic links remain derived and are not source assertions.
- Location descriptions are split only at the exact literal delimiter ' where '.
- Location identity is not merged by substring, similarity, or shared wording.
- No external geocoding or factual verification is performed.
- No image features, pixels, or natural-image mappings are generated.
- No compression or semantic accuracy claim is made.

## Natural-image connection

Phase 0.3N refines the graph's measurements and constraints while preserving uncertainty and provenance. These structured relationships are prerequisites for later experiments that may map abstract spatial structures onto natural-image patterns. No such mapping is performed in this phase.
