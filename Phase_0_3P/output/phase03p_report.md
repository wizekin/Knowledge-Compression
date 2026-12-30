# Phase 0.3P — Synthetic PBM Reference Rendering

- Format: PBM P4 (one-bit binary portable bitmap)
- Dimensions: 2608 × 3214 pixels
- Row stride: 326 bytes
- PBM SHA-256: 6757a460716153b5c0f25a74609f97838b2158bc92695421aaa4eb1dc2dbee51
- Input Phase 0.3O SHA-256: dd1dda5d457b9ee1cfca70e4ad630d41bb5b925d37b021b6c71fd6b00acca0ae
- Sidecar SHA-256: b20d14dfefd8788e4ad0f74b9e691b326982b0037cc7b3020fc10d5aeb4b4ac1
- Rendered primitives: 28

## Provenance
- The complete Phase 0.3O specification is retained unchanged in the JSON sidecar.
- Original Unicode text is retained in the sidecar; unsupported glyphs are displayed as question marks.
- The raster is a visual reference, not a lossless encoding of the original text or graph.

## Natural-image connection

A controlled one-bit synthetic visual reference is now available for testing later image-pattern detection methods before attempting natural images. This phase does not encode information into a natural image.

## Limits

- This is a synthetic raster of an abstract graph and callouts, not a natural photograph.
- The PBM is not a lossless encoding of source text or the knowledge graph.
- The PBM bytes alone do not contain the JSON sidecar or provenance snapshot.
- The sidecar retains the complete Phase 0.3O specification and is hash-bound to the PBM.
- Unsupported Unicode glyphs are replaced in the raster; exact strings remain in the source snapshot.
- No natural-image feature detection, matching, decoding, compression ratio, or semantic accuracy is demonstrated.
