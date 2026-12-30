# Phase 0.3U — Mathematical Pattern and Path Representation Prototype

**Status:** planned; not implemented.  
**Dependencies:** 0.3S; visual fixtures from 0.3O/0.3P; optional diagnostics from 0.3Q/0.3R; 0.3T provenance where relevant.

## Objective

Test whether a small mathematical grammar can encode selected higher-level graph/visual structures more effectively than raw coordinates or direct bit mapping, while preserving exact decoding and accounting for shared definitions. This is not a natural-image semantic interpretation phase.

## Inputs

- 0.3S canonical schema candidate.
- 0.3O abstract visual specification.
- 0.3P synthetic PBM and sidecar.
- 0.3R pixel-derived Hough line candidates; 0.3Q may be used as diagnostic input.
- Frozen synthetic fixtures with independently known geometry.

## Scope

1. Select a narrow primitive set, such as points, line segments, directed edges, and simple paths.
2. Define a versioned grammar with explicit primitive types, coordinate space, units, orientation, endpoints, path order, and residual fields.
3. Compare absolute coordinates with deterministic delta, direction/length, and path-composition alternatives.
4. Keep source-model geometry separate from pixel-derived Hough hypotheses.
5. Preserve the 0.3R peak-cap/truncation state; do not assume the candidate list is exhaustive.
6. Implement encoder and independently testable decoder.
7. Test injectivity and exact recovery.
8. Count grammar definitions, versions, dictionaries, references, coordinates, qualifiers, and residuals.

## Deliverables

Grammar specification; deterministic encoder; independent decoder; frozen fixtures; round-trip and corruption tests; bit-cost report against direct coordinates and direct-PBM baseline.

## Acceptance criteria

All supported fixtures decode exactly; collisions are detected; unsupported geometry is residual data; malformed paths and unsupported versions fail closed; complete representation cost is reported; source-known geometry and pixel-derived hypotheses remain distinct.

## Out of scope

OCR, semantic object recognition, graph relation inference from the raster, natural photograph decoding, or pre-emptive claims of compactness.

## Required caution

The recorded 0.3R run hit its 80-peak limit. Any test requiring complete line inventory must either change and validate that detector contract or limit conclusions to the returned candidates.
