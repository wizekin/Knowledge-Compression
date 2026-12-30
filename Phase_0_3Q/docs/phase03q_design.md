# Phase 0.3Q — Pixel-only structural analysis

## Objective
Analyse the actual PBM P4 pixel stream produced by Phase 0.3P. The pixel analyser does not receive the Phase 0.3O visual specification or the Phase 0.3P sidecar. The driver validates the sidecar and input hashes before calling the analyser; the sidecar is not passed to the feature extraction function.

## Inputs
- \`Phase_0_3P/output/phase03p_reference.pbm\`
- \`Phase_0_3P/output/phase03p_sidecar.json\`

The driver verifies the P4 header, dimensions, exact raster hash, sidecar canonical hash, embedded Phase 0.3O specification hash, and embedded Phase 0.3N model hash.

## Pixel-derived features
1. Foreground/background pixel counts and foreground fraction.
2. Horizontal foreground runs.
3. 8-connected components using row-run union-find, with component area, bounding box, width, height, and run count.
4. Horizontal and vertical foreground projection arrays.
5. Occupancy summaries at 1×1, 2×2, 4×4, and 8×8 source-pixel scales.
6. A compact factor-8 occupancy PBM map.

No semantic labels, node coordinates, edge coordinates, text labels, or primitive identities are read by the pixel analyser.

## Outputs
- \`output/phase03q_pixel_features.json\`: pixel-derived measurements, projection arrays, component summaries, occupancy statistics, and integrity hashes.
- \`output/phase03q_occupancy_map.pbm\`: binary downsampled occupancy map.
- \`output/phase03q_report.md\`: execution summary and research limits.

## Acceptance criteria
- Strictly parse PBM P4 and reject malformed dimensions, incorrect payload size, or non-zero row-padding bits.
- Reject mismatched input raster/sidecar hashes and invalid embedded source digests.
- Analyse raster pixels without passing the sidecar to the analyser.
- Verify pixel totals, row/column projections, 8-connectivity, and scale occupancy with small deterministic fixtures.
- Produce deterministic, hash-bound output files.
- Preserve all component and projection measurements without interpreting components as semantic objects.

## Natural-image connection
This is the first phase that measures visual structure directly from raster pixels rather than reading a scene specification. Foreground segmentation, connected components, projections, and multiscale occupancy are candidate low-level operations for later natural-image experiments. The present input remains synthetic, so no natural-image recognition or generalization is claimed.

## Limits
- Connected components can merge touching glyphs, lines, and symbols.
- A connected component is not assumed to equal a semantic primitive.
- Occupancy is a deterministic spatial summary, not a learned representation.
- No OCR, graph reconstruction, text decoding, lossless recovery, or compression is implemented.
