# Phase status

Historical user-reported test results are labelled as such; they are not represented as independently retrieved Actions logs.

| Phase | Evidence previously inspected or reported | Current status |
|---|---|---|
| 0.3L | Decomposition JSON and report inspected; user reported tests passed. | Historical baseline; not yet migrated into this repository |
| 0.3M | Spatial model JSON and report inspected; user reported 12 tests passed. | Historical baseline; not yet migrated into this repository |
| 0.3N | Corrected implementation and two approximation regression tests. GitHub Actions run 3: 14/14 unittest tests passed; implementation execution succeeded; regenerated output committed and digest independently recomputed. | **Complete for the defined Phase 0.3N scope** |
| 0.3O | Deterministic visual-structure specification generated from the corrected Phase 0.3N model. GitHub Actions run 5: 18/18 unittest tests passed; implementation succeeded; generated JSON/report committed; run artifact uploaded. | **Complete for the defined Phase 0.3O scope** |
| 0.3P | Deterministic synthetic PBM P4 rendering of the Phase 0.3O scene. GitHub Actions run 7: 21/21 unittest tests passed; implementation succeeded; 28 primitives rendered; PBM and provenance sidecar committed; run artifact uploaded. | **Complete for the defined Phase 0.3P scope** |
| 0.3Q | Pixel-only PBM analysis: foreground statistics, horizontal runs, 8-connected components, projections, multiscale occupancy and downsampled occupancy PBM. GitHub Actions run 9: 19/19 unittest tests passed; execution succeeded; outputs committed and artifact uploaded. | **Complete for the defined Phase 0.3Q scope** |
| 0.3R | Pixel-only Hough line detection: 180 one-degree angle bins, deterministic peak suppression, pixel-supported segments, endpoints/orientations and input hash. GitHub Actions run 11: 11/11 unittest tests passed; execution succeeded; outputs committed and artifact uploaded. Hough peak cap reached (80 peaks; 79 yielded segments), so candidate set is truncated. | **Complete for the defined Phase 0.3R scope** |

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


## Phase 0.3P execution record

- GitHub Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52683025907 (run number 7); conclusion: success.
- Tests: 21 passed, 0 failed; Python standard-library unittest; no pytest.
- Implementation: deterministic raster rendering completed successfully from the verified Phase 0.3O visual specification.
- Output commit: `e9cbd12` (`Update generated outputs for Phase_0_3P`); the run-7 generated PBM and sidecar hashes match the prior run because the bitmap font correction affected an unused glyph, so the raster bytes did not change.
- PBM: P4, 2608 × 3214 pixels, 326 bytes per row, SHA-256 `6757a460716153b5c0f25a74609f97838b2158bc92695421aaa4eb1dc2dbee51`.
- Sidecar SHA-256: `b20d14dfefd8788e4ad0f74b9e691b326982b0037cc7b3020fc10d5aeb4b4ac1`; complete Phase 0.3O input specification is embedded unchanged and hash-linked.
- Rendered primitives: 28 (6 location markers, 3 directed relations, 6 measurements, 8 qualifiers, 1 incomplete relationship, 4 context references).
- Unsupported raster glyphs: curly apostrophe and `≤` rendered as question marks; original Unicode strings remain unchanged in the sidecar snapshot.
- Actions artifact: `Phase_0_3P-52683025907`, artifact ID `18212007845`, SHA-256 `434e05d1ea8cd583bf0ba11c2913038397aae540ec88f9541ca9b42bfb79d0b1`.
- Scope limit: this is a synthetic raster of an abstract scene, not a natural image. The PBM alone is not a lossless source-text/graph encoding; exact source specification is retained in the JSON sidecar. No natural-image detection, matching, decoding, compression, or semantic accuracy is demonstrated.


## Phase 0.3Q execution record

- GitHub Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52683720206 (run number 9); conclusion: success.
- Tests: 19 passed, 0 failed; Python standard-library unittest; no pytest.
- Pixel-only analyser executed successfully. The feature extraction function accepts only PBM bytes; the sidecar is used by the driver for provenance/dimension validation and is not passed to the analyser.
- Input PBM SHA-256: `6757a460716153b5c0f25a74609f97838b2158bc92695421aaa4eb1dc2dbee51` (Phase 0.3P output).
- Raster dimensions: 2608 × 3214; 8,382,112 pixels; 29,529 foreground pixels (0.352286%); 18,027 horizontal runs; 595 8-connected components; largest component 3,011 pixels.
- Multi-scale occupied cells: factor 1: 29,529; factor 2: 15,061; factor 4: 6,953; factor 8: 2,641. Factor-8 occupancy map: 326 × 402 pixels; PBM SHA-256 `d3a49b7bdbc2da96b5c323c09456a82cc10ff9b3f4b0417e75a164dc6d71ef07`.
- Feature report SHA-256: `285aae066aaadcb7e7c871b5c6ed92ef811e2d99eb1673f7966964efbbaf813d`.
- Output commit: `d8293b4` (`Update generated outputs for Phase_0_3Q`). Actions artifact: `Phase_0_3Q-52683720206`, artifact ID `18213875057`, ZIP SHA-256 `64275ff61c1158f408d0b7ddda367e187765e6cb1c6acd74b09bc97708612d06`.
- Scope limit: the source raster is synthetic. Components are connected pixel regions, not semantic objects; the analysis does not identify nodes/edges or read labels. No natural-image performance, OCR, graph reconstruction, decoding, lossless recovery, or compression is demonstrated.


## Phase 0.3R execution record

- GitHub Actions run: https://github.com/wizekin/Knowledge-Compression/actions/runs/52685768098 (run number 11); conclusion: success.
- Tests: 11 passed, 0 failed; Python standard-library unittest; no pytest.
- Pixel-only Hough detector executed successfully using the Phase 0.3P PBM. Its detector function accepts PBM bytes and does not accept or inspect a sidecar, visual specification, or graph model.
- Input PBM SHA-256: `6757a460716153b5c0f25a74609f97838b2158bc92695421aaa4eb1dc2dbee51`; dimensions 2608 × 3214; foreground pixels 29,529.
- Hough settings: 180 normal-angle bins at 1-degree resolution; minimum vote threshold 26; up to 80 peaks; 1.25-pixel point-to-line support tolerance; maximum segment projection gap 5 pixels; minimum segment length 16 pixels.
- Observed: 80 Hough peaks selected, 79 peaks produced one or more accepted line segments. The peak limit was reached (`peak_limit_reached: true`), so this is a capped candidate list, not an exhaustive line inventory. The strongest detected candidate is vertical at x=1332, with 3,011 supporting foreground pixels and a 3,011-pixel segment. Other strong candidates are horizontal alignments; text strokes and glyphs contribute votes.
- Feature report SHA-256: `c6c9a74447b2e0340deb5b8466f2ca5f46e15925bbaebd40a1e4a49e66fd9f54`.
- Output commit: `d1ec415580b1b98efc40a3dcda38e454f0d18edf` (`Update generated outputs for Phase_0_3R`). Actions artifact: `Phase_0_3R-52685768098`, artifact ID `18213373772`.
- Scope limit: source is the synthetic Phase 0.3P raster, not a natural photograph. Detected lines are geometric hypotheses, not semantic objects or graph relations. No natural-image generalization, OCR, graph reconstruction, decoding, lossless recovery, or compression is demonstrated.
