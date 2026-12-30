# Phase status

Historical user-reported test results are labelled as such; they are not represented as independently retrieved Actions logs.

| Phase | Evidence previously inspected or reported | Current status |
|---|---|---|
| 0.3L | Decomposition JSON and report inspected; user reported tests passed. | Historical baseline; not yet migrated into this repository |
| 0.3M | Spatial model JSON and report inspected; user reported 12 tests passed. | Historical baseline; not yet migrated into this repository |
| 0.3N | Corrected implementation and two approximation regression tests. GitHub Actions run 3: 14/14 unittest tests passed; implementation execution succeeded; regenerated output committed and digest independently recomputed. | **Complete for the defined Phase 0.3N scope** |
| 0.3O | Deterministic visual-structure specification generated from the corrected Phase 0.3N model. GitHub Actions run 4: 17/17 unittest tests passed; implementation succeeded; generated JSON/report committed; run artifact uploaded. | **Complete for the defined Phase 0.3O scope** |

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

- GitHub Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52681802295 (run number 4); conclusion: success.
- Tests: 17 passed, 0 failed; Python standard-library unittest; no pytest.
- Implementation executed successfully against the committed Phase 0.3N refined model.
- Generated output commit: 36725af (Update generated outputs for Phase_0_3O).
- Input Phase 0.3N model SHA-256: ba0f76fe481fd1b3ce105ee045240a0fd513323632be30846d16c390b29bbd72.
- Visual specification SHA-256: 5823a5e21bf8a6c19d0e762ce81743180499597196faa8c201baa39b59e1e7aa.
- Output summary: 6 location primitives, 3 directed relation arrows, 6 measurement annotations, 8 qualifier marks, 1 incomplete-path callout, 4 context-reference callouts, 10 context-only sentences retained outside the graph, 25 review items preserved, and 3 weakly connected components.
- Coordinates are deterministic abstract canvas positions, not geographic coordinates. No natural-image pixels/features were processed; no image mapping, encoding, decoding, lossless recovery, compression ratio, or semantic accuracy was demonstrated.
- Actions artifact: Phase_0_3O-52681802295, artifact ID 18212044239, SHA-256 0a9d3b47f9dc9f321d077225ab209859d352ae7abb2b17c678d3e1036b63f989.
