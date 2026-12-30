# Phase status

Historical user-reported test results are labelled as such; they are not represented as independently retrieved Actions logs.

| Phase | Evidence previously inspected or reported | Current status |
|---|---|---|
| 0.3L | Decomposition JSON and report inspected; user reported tests passed. | Historical baseline; not yet migrated into this repository |
| 0.3M | Spatial model JSON and report inspected; user reported 12 tests passed. | Historical baseline; not yet migrated into this repository |
| 0.3N | Corrected implementation and two approximation regression tests. GitHub Actions run 3: 14/14 unittest tests passed; implementation execution succeeded; regenerated output committed and digest independently recomputed. | **Complete for the defined Phase 0.3N scope** |
| 0.3O | Deterministic visual-structure specification generated from the corrected Phase 0.3N model. GitHub Actions run 5: 18/18 unittest tests passed; implementation succeeded; generated JSON/report committed; run artifact uploaded. | **Complete for the defined Phase 0.3O scope** |

## Phase 0.3N outstanding issue

The prior output incorrectly marked approximate measurements D01 (~120 km) and D24 (~130 km) as exact. The corrected output assigns both the role `APPROXIMATE_SOURCE_VALUE`, sets `exact_value_asserted: false`, and records the matching approximation qualifier IDs. Regression tests cover both cases. The `GT` threshold for D21 remains a lower-bound reference with `exact_value_asserted: false`.

D21 (>50 km) is represented as a lower-bound threshold reference, not an exact assertion.

## Completion rule

A phase becomes complete only after its phase-specific tests pass, its actual execution succeeds, output integrity and provenance are checked, and review items are honestly documented.


## Phase 0.3N automated execution record

- GitHub Actions run: `52680331308` (run number 3), conclusion `success`.
- Tests: 14 passed, 0 failed; standard-library `unittest` only.
- Phase implementation: executed successfully using the committed Phase 0.3L and 0.3M JSON inputs.
- Regenerated output commit: `aa11bb6693c0da6530a0524455ad98f8fad72b19`.
- Refined model SHA-256: `ba0f76fe481fd1b3ce105ee045240a0fd513323632be30846d16c390b29bbd72`; recomputation from canonical JSON matched.
- Summary retained: 6 measurements, 1 single explicit unit binding, 5 ambiguous unit bindings, 3 qualifiers bound, 5 unresolved, 1 location label refined, 0 identity merges, 1 derived check, 4 context references, 10 context-only sentences, 25 review items.
- Scope limit: this is structural refinement and provenance preservation. It does not demonstrate natural-image feature mapping, image encoding, compression, factual verification, or semantic accuracy.


## Phase 0.3O execution record

- GitHub Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52681997508 (run number 5); conclusion: success.
- Tests: 18 passed, 0 failed; Python standard-library unittest; no pytest.
- Implementation executed successfully against the committed Phase 0.3N refined model.
- Generated output commit: 512d936 (Update generated outputs for Phase_0_3O).
- Input Phase 0.3N model SHA-256: ba0f76fe481fd1b3ce105ee045240a0fd513323632be30846d16c390b29bbd72.
- Visual specification SHA-256: dd1dda5d457b9ee1cfca70e4ad630d41bb5b925d37b021b6c71fd6b00acca0ae.
- Output summary: 6 location primitives, 3 directed relation arrows, 6 measurement annotations, 8 qualifier marks, 1 incomplete-path callout, 4 context-reference callouts, 10 context-only sentences retained outside the graph, 25 review items preserved, and 3 weakly connected components.
- The complete Phase 0.3N input JSON is embedded unchanged as source_model_snapshot; its model digest matches input_spatial_model_sha256, allowing exact recovery of the full upstream input.
- Coordinates are deterministic abstract canvas positions, not geographic coordinates. No natural-image pixels/features were processed; no image mapping, encoding, decoding, lossless recovery, compression ratio, or semantic accuracy was demonstrated.
- Actions artifact: Phase_0_3O-52681997508, artifact ID 18211529655, SHA-256 3fceaa77a3207a3093dce72a8aa3789e32da41de9f934b9f3dd2cc1fd6ffdd39.
