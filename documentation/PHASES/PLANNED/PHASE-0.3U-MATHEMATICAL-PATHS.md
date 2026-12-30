# Phase 0.3U-G — Conditional Mathematical Geometry and Path Prototype

**Status:** optional planned experiment; not implemented.  
**Not a dependency of the knowledge-pattern benchmark 0.3V-K.**

## Objective

Only if a concrete geometry question remains after the knowledge-pattern experiment, test whether a small mathematical grammar can encode source-known graph geometry more efficiently than raw coordinates while remaining exactly decodable.

## Inputs

- Phase 0.3S canonical schema and, if relevant, 0.3T provenance.
- Source-known geometry from the Phase 0.3O visual specification.
- Phase 0.3P synthetic PBM only as an optional raster carrier fixture.
- Phase 0.3R Hough output only as explicitly labelled pixel-derived hypotheses/residuals.

## Scope

1. Define a narrow versioned grammar for selected points, line segments, directed edges, and paths.
2. State coordinate space, units, integer grid, endpoint order, direction, and path sequence explicitly.
3. Compare absolute integer coordinates, delta/path encodings, and direct-PBM baseline.
4. Keep source-known geometry separate from pixel-derived line detections.
5. Correct 0.3R omitted-peak accounting before any test relies on candidate completeness.
6. Do not use the current rounded two-decimal Hough endpoints as lossless codec inputs. Preserve exact integer support coordinates or encode a residual that permits exact reconstruction.
7. Implement an independently testable decoder and collision/corruption cases.
8. Count grammar, dictionaries, version, references, residuals, and all shared resources.

## Acceptance criteria

- Every supported source-known fixture decodes exactly.
- Distinct structures do not collide.
- Unsupported geometry remains explicit residual data.
- Full cost is compared with direct coordinates and appropriate grammar baselines.
- Pixel-derived hypotheses retain their provenance and are never silently promoted to semantic relations.

## Out of scope

Natural-photo decoding, OCR, semantic object recognition, claims of general visual understanding, and further open-ended CV feature phases.

## Decision rule

If a named geometry task or exact-cost advantage cannot be stated before implementation, do not create or activate this phase. 0.3U-G must not delay 0.3V-K.
