# Phase 0.3P — Deterministic PBM Reference Renderer

## Objective
Render the Phase 0.3O abstract visual specification into a deterministic one-bit PBM P4 raster. This is the first actual raster rendering of the visual grammar, but it is a synthetic reference image—not a natural photograph.

## Inputs
- \`Phase_0_3O/output/phase03o_visual_spec.json\`
- Schema \`0.3O-1\`
- A valid canonical SHA-256 digest.
- The complete embedded Phase 0.3N source snapshot must match its declared model digest.

## Outputs
- \`output/phase03p_reference.pbm\`: binary PBM P4, one bit per pixel.
- \`output/phase03p_sidecar.json\`: exact input visual-spec snapshot, source hashes, raster hash, dimensions, primitive registry, font substitution record, and limitations.
- \`output/phase03p_report.md\`: human-readable execution report.

## Rendering
- Fixed 5×7 bitmap glyph table; uppercase display text.
- Unsupported Unicode glyphs are replaced by a question mark in the raster, counted in the sidecar, and preserved unchanged in the embedded source specification.
- Draw graph edges and arrowheads, location markers, measurement callouts, qualifier marks, incomplete-path callouts, and context-reference callouts.
- PBM P4 polarity: 0 = white, 1 = black. Rows are byte-aligned; unused trailing bits are zero.
- No third-party libraries or platform fonts are used.

## Integrity and acceptance criteria
1. Validate Phase 0.3O schema, specification digest, coordinate-space declaration, and embedded Phase 0.3N snapshot/digest.
2. Produce deterministic PBM bytes from identical input.
3. Check P4 magic, dimensions, row stride, and payload length.
4. Record the SHA-256 of the exact PBM bytes.
5. Preserve the complete input visual specification unchanged in the sidecar.
6. Register every rendered primitive by source primitive ID.
7. Explicitly report unsupported font glyph substitutions.
8. State that the raster is not a lossless encoding of text or the knowledge graph.

## Connection to the natural-image objective
The output is a controlled synthetic one-bit reference image derived from a known abstract visual grammar. It can be used to test image-pattern detection and localization methods under known ground truth before testing on natural images. It does not place information into a natural photograph, recognize patterns in natural images, or demonstrate compression or decoding.

## Important boundary
The PBM by itself cannot recover the original input specification. Exact provenance is carried by the JSON sidecar. This phase is a rendering/preparation step, not a lossless codec.
