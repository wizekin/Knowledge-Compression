# Phase 0.3R — Pixel-only geometric line detection

- Input PBM SHA-256: 6757a460716153b5c0f25a74609f97838b2158bc92695421aaa4eb1dc2dbee51
- Dimensions: 2608 × 3214
- Foreground pixels: 29,529
- Minimum Hough votes: 26
- Hough peaks: 80
- Peak limit reached: True
- Peaks with accepted line segments: 79
- Feature report SHA-256: c6c9a74447b2e0340deb5b8466f2ca5f46e15925bbaebd40a1e4a49e66fd9f54

## Strongest line candidates

- Orientation 90 degrees; rho 1332 px; 3011 votes; 1 segment(s).
- Orientation 0 degrees; rho 632 px; 770 votes; 2 segment(s).
- Orientation 0 degrees; rho 1012 px; 390 votes; 4 segment(s).
- Orientation 90 degrees; rho 1472 px; 278 votes; 5 segment(s).
- Orientation 0 degrees; rho 32 px; 234 votes; 8 segment(s).
- Orientation 1 degrees; rho 617 px; 214 votes; 9 segment(s).
- Orientation 0 degrees; rho 646 px; 203 votes; 7 segment(s).
- Orientation 0 degrees; rho 44 px; 196 votes; 7 segment(s).
- Orientation 0 degrees; rho 1005 px; 196 votes; 9 segment(s).
- Orientation 0 degrees; rho 38 px; 194 votes; 6 segment(s).
- Orientation 90 degrees; rho 1512 px; 188 votes; 11 segment(s).
- Orientation 90 degrees; rho 1554 px; 188 votes; 6 segment(s).
- Orientation 90 degrees; rho 1524 px; 186 votes; 7 segment(s).
- Orientation 1 degrees; rho 624 px; 185 votes; 5 segment(s).
- Orientation 0 degrees; rho 651 px; 183 votes; 6 segment(s).
- Orientation 90 degrees; rho 1500 px; 176 votes; 9 segment(s).
- Orientation 179 degrees; rho 1017 px; 176 votes; 7 segment(s).
- Orientation 90 degrees; rho 1536 px; 174 votes; 6 segment(s).
- Orientation 90 degrees; rho 1506 px; 173 votes; 7 segment(s).
- Orientation 179 degrees; rho 1022 px; 173 votes; 3 segment(s).

## Natural-image connection

Straight edges and elongated structures are common low-level image patterns. Hough voting provides a deterministic geometric detector that can later be evaluated on natural-image edges. This run uses only a synthetic one-bit reference raster.

## Limits

- Detected lines are geometric candidates from pixel votes, not semantic objects.
- Text strokes and aligned edges can create line candidates.
- The input is the synthetic Phase 0.3P raster, not a natural photograph.
- The detector uses one-degree angle bins and a fixed pixel-distance tolerance.
- No natural-image generalization, semantic graph reconstruction, text decoding, or compression is demonstrated.
