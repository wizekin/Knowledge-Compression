# Phase status

Historical user-reported test results are labelled as such; they are not represented as independently retrieved Actions logs.

| Phase | Evidence previously inspected or reported | Current status |
|---|---|---|
| 0.3L | Decomposition JSON and report inspected; user reported tests passed. | Historical baseline; not yet migrated into this repository |
| 0.3M | Spatial model JSON and report inspected; user reported 12 tests passed. | Historical baseline; not yet migrated into this repository |
| 0.3N | Refined model and report retrieved and inspected. Approximation handling corrected in source; regression tests added for D01 and D24. | **Awaiting automated test and execution run** |
| 0.3O | Not yet implemented. | Not started |

## Phase 0.3N outstanding issue

The previously generated N output labels approximate measurements D01 (~120 km) and D24 (~130 km) with `exact_value_asserted: true`, despite preserving an APPROX qualifier. The implementation now assigns these measurements the role `APPROXIMATE_SOURCE_VALUE`, sets `exact_value_asserted: false`, and records their approximation qualifier IDs. Regression tests were added for both cases. The old committed output remains historical until the automated run regenerates it and the result is inspected.

D21 (>50 km) is represented as a lower-bound threshold reference, not an exact assertion.

## Completion rule

A phase becomes complete only after its phase-specific tests pass, its actual execution succeeds, output integrity and provenance are checked, and review items are honestly documented.
