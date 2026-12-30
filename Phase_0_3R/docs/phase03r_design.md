# Phase 0.3R — Pixel-only geometric line detection

## Objective
Detect candidate straight lines and line segments directly from the Phase 0.3P PBM raster. The detector receives only PBM bytes. It does not receive the Phase 0.3P sidecar, Phase 0.3O visual specification, or Phase 0.3N graph model.

## Method
1. Parse the PBM P4 raster and enumerate foreground pixel coordinates.
2. Accumulate votes in a standard Hough parameter space using 180 one-degree normal-angle bins.
3. Select high-vote peaks with deterministic non-maximum suppression.
4. Revisit the raster foreground pixels to collect points within 1.25 pixels of each candidate line.
5. Project supporting points onto the line and split segments at gaps greater than the configured threshold.
6. Emit endpoints, bounding boxes, lengths, supporting-pixel counts, orientations, and Hough votes.

## Inputs
- \`Phase_0_3P/output/phase03p_reference.pbm\`

No sidecar is required because the detector is intentionally pixel-only. The PBM hash is recorded in the output for provenance.

## Outputs
- \`output/phase03r_line_features.json\`: Hough candidates, supported segments, parameters, and hashes.
- \`output/phase03r_report.md\`: execution summary and research limits.

## Acceptance criteria
- Detect horizontal, vertical, and diagonal line fixtures with known geometry.
- Split separated collinear strokes into distinct segments when the gap exceeds the configured threshold.
- Reject malformed PBM input and invalid detector parameters.
- Return no candidates for an empty raster.
- Produce deterministic results for repeated execution.
- Keep the detector API independent of sidecar and semantic graph inputs.

## Natural-image connection
Straight edges, elongated boundaries, and repeated alignments occur in natural images. Hough voting is a classical geometric pattern detector that can later be tested on edge maps from photographs. This phase tests only a synthetic binary raster and does not establish natural-image accuracy.

## Limits
- Text strokes and aligned symbols can produce false line candidates.
- One-degree angular quantization and a fixed pixel tolerance limit precision.
- A detected line is a geometric hypothesis, not a semantic object or graph relation.
- No natural-image input, OCR, object recognition, graph reconstruction, text decoding, lossless recovery, or compression is implemented.
