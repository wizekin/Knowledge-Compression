# Phase 0.3O — Visual Structure Specification

- Schema: 0.3O-1
- Input Phase 0.3N model SHA-256: ba0f76fe481fd1b3ce105ee045240a0fd513323632be30846d16c390b29bbd72
- Specification SHA-256: 5823a5e21bf8a6c19d0e762ce81743180499597196faa8c201baa39b59e1e7aa
- Coordinate space: ABSTRACT_CANVAS_PIXELS_NOT_GEOGRAPHIC_COORDINATES

## Summary

| Primitive group | Count |
|---|---:|
| locations | 6 |
| directed relations | 3 |
| measurements | 6 |
| qualifier constraints | 8 |
| incomplete relationships | 1 |
| context references | 4 |
| context only sentences not promoted | 10 |
| review items preserved | 25 |
| weak components | 3 |

## Measurement representation

- measurement:D01:distance: ~120 km (APPROXIMATE_SOURCE_VALUE; exact asserted: False).
- measurement:D21:converted_distance: 41 [unit association ambiguous] (SOURCE_NUMERIC_VALUE; exact asserted: True).
- measurement:D21:newly_constructed_distance: 13 [unit association ambiguous] (SOURCE_NUMERIC_VALUE; exact asserted: True).
- measurement:D21:total_route_distance: >50 [unit association ambiguous] (LOWER_BOUND_THRESHOLD_REFERENCE; exact asserted: False).
- measurement:D24:existing_pipeline_distance: 115 [unit association ambiguous] (SOURCE_NUMERIC_VALUE; exact asserted: True).
- measurement:D24:route_distance: ~130 [unit association ambiguous] (APPROXIMATE_SOURCE_VALUE; exact asserted: False).

## Qualifier representation

- qualifier:D01:1:1: ~ — BOUND_EXACT_PATH.
- qualifier:D04:0:2: FROM — UNRESOLVED_NO_UNIQUE_MEASUREMENT.
- qualifier:D07:0:3: YEAR_END — UNRESOLVED_NO_UNIQUE_MEASUREMENT.
- qualifier:D08:0:4: MID_YEAR — UNRESOLVED_NO_UNIQUE_MEASUREMENT.
- qualifier:D20:0:5: IF — UNRESOLVED_NO_UNIQUE_MEASUREMENT.
- qualifier:D21:0:6: > — BOUND_EXACT_PATH.
- qualifier:D22:0:7: ≤ — UNRESOLVED_NO_UNIQUE_MEASUREMENT.
- qualifier:D24:0:8: ~ — BOUND_EXACT_PATH.

## Interpretation limits

- Canvas coordinates are abstract layout coordinates, not geographic coordinates.
- Node placement is topology-driven and does not assert real-world distance, bearing, or scale.
- Arrow direction and relation labels preserve source structure; they do not verify infrastructure facts.
- Measurements are annotations and are not attached to routes without explicit source binding.
- Ambiguous units remain ambiguous; no assignment is inferred from order or common wording.
- Approximate values and lower-bound thresholds retain distinct marks.
- Incomplete relationships remain incomplete; context-only sentences are not promoted to graph facts.
- This is a structured scene specification, not an image, raster, photograph, or compressed bitstream.
- No natural-image feature detection, image correspondence, decoding, lossless recovery, compression ratio, or semantic accuracy is demonstrated.

## Natural-image connection

Phase 0.3O defines a deterministic abstract visual grammar for the refined spatial structures. This traceable reference representation can support a later experiment rendering it and comparing its patterns with natural-image content. This phase itself performs no image mapping or encoding.
