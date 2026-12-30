# Phase 0.3Q — Pixel-only structural analysis

- Input PBM SHA-256: 6757a460716153b5c0f25a74609f97838b2158bc92695421aaa4eb1dc2dbee51
- Input sidecar SHA-256: b20d14dfefd8788e4ad0f74b9e691b326982b0037cc7b3020fc10d5aeb4b4ac1
- Dimensions: 2608 × 3214
- Foreground pixels: 29,529 / 8,382,112 (0.352286%)
- Horizontal foreground runs: 18,027
- 8-connected components: 595
- Largest component: 3,011 pixels
- Occupancy map: 326 × 402 pixels (factor 8)
- Feature report SHA-256: 285aae066aaadcb7e7c871b5c6ed92ef811e2d99eb1673f7966964efbbaf813d

## Multi-scale occupancy

- 1×1 cells: 29,529/8,382,112 occupied (0.352286%)
- 2×2 cells: 15,061/2,095,528 occupied (0.718721%)
- 4×4 cells: 6,953/524,208 occupied (1.326382%)
- 8×8 cells: 2,641/131,052 occupied (2.015231%)

## Natural-image connection

This phase performs actual pixel-level analysis on the synthetic PBM and produces a multi-scale occupancy map. Foreground segmentation, connected-component analysis, projections, and scale-dependent occupancy can later be evaluated on natural-image inputs. No natural-image performance is claimed.

## Limits

- Connected components and projections are pixel-level measurements, not semantic object recognition.
- The source is a synthetic raster from an abstract specification, not a natural image.
- 8-connectivity can merge touching text, lines, and symbols; components are not assumed to equal semantic primitives.
- Multi-scale occupancy is a spatial summary, not a learned representation.
- No OCR, graph reconstruction, natural-image generalization, decoding, lossless recovery, or compression is demonstrated.
