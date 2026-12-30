# Phase 0.3M — Spatial Relationship Model

- Schema: `0.3M-1`
- Source corpus SHA-256: `86e19fbf7841d567e84548445bbe825bcb124dd40a5214ee1d50b0bb8c671583`
- Input decomposition SHA-256: `48acc5c05c032ca2f82e8e30b489baf7fe97f0e04b43a41cdd872d9f47c07291`
- Model SHA-256: `81a59e01dd729552c37f20f0d0218b25cdfabbc086fd4cf93abe3411a580b245`

## Summary

| Measure | Count |
|---|---:|
| input propositions | 14 |
| location nodes | 6 |
| directed edges | 3 |
| incomplete relationships | 1 |
| distance measurements | 6 |
| qualifier constraints | 8 |
| context references | 4 |
| derived checks | 1 |
| context only sentences | 10 |
| weakly connected components | 3 |

## Directed relationships

- D09: `Legden` → `Dorsten` (CONVERTING_PIPELINE)
- D10: `SYNEQT’s Marl Chemical Park` → `the refinery in Gelsenkirchen-Scholven` (PIPELINE_COMPLETED)
- D16: `Dorsten` → `Hamborn` (WILL_BUILD_PIPELINE)

## Incomplete relationships

- D01: INCOMPLETE_PATH; no edge created.

## Distance measurements

- D01 / distance: 120; unit status: ONE_EXPLICIT_UNIT_CANDIDATE; endpoint status: NOT_BOUND_TO_ROUTE.
- D21 / total_route_distance: 50; unit status: UNIT_ASSOCIATION_AMBIGUOUS; endpoint status: NOT_BOUND_TO_ROUTE.
- D21 / converted_distance: 41; unit status: UNIT_ASSOCIATION_AMBIGUOUS; endpoint status: NOT_BOUND_TO_ROUTE.
- D21 / newly_constructed_distance: 13; unit status: UNIT_ASSOCIATION_AMBIGUOUS; endpoint status: NOT_BOUND_TO_ROUTE.
- D24 / route_distance: 130; unit status: UNIT_ASSOCIATION_AMBIGUOUS; endpoint status: NOT_BOUND_TO_ROUTE.
- D24 / existing_pipeline_distance: 115; unit status: UNIT_ASSOCIATION_AMBIGUOUS; endpoint status: NOT_BOUND_TO_ROUTE.

## Topology

- Weakly connected components: 3
- This is graph connectivity, not a verified physical network.

## Interpretation limits

- Location identity uses exact string equality only.
- No geocoding, coordinates, bearings, or geographic distances are generated.
- A directed edge requires exactly one explicit origin and destination.
- Incomplete or ambiguous endpoint records do not create edges.
- Measurements remain separate from edges unless endpoint binding is explicit.
- Multiple possible units are retained as ambiguous, not paired by order.
- Qualifiers and evidence links are preserved as provenance.
- Graph connectivity does not prove a physical pipeline connection.
- No natural-image feature detection or image encoding is performed.
- No compression ratio or semantic accuracy score is claimed.

## Natural-image connection

This phase creates a coordinate-free mathematical graph of explicit spatial relations, plus separate measurement and constraint records. A later phase can investigate whether natural-image structures can represent these graph elements. No image mapping is established here.
