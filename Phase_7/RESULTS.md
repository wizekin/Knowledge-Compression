# Phase 7 foundation experiment — results

**GitHub Actions:** [run 52836121651](https://github.com/wizekin/Knowledge-Compression/actions/runs/52836121651)  
**Commit tested:** `6607a6d6e3564f796c4b159eff24417b6ac622e8`  
**Tests:** all 5 Phase 7 tests passed; benchmark completed and report artifact uploaded.

## Fixture and scope

The default run used 12 deterministic synthetic numeric triples (36 integers). It did not use the 1,057-row external Wikidata corpus from Phase 6. It tests codec mechanics only. The optional `--capsule` adapter accepts a capsule file and extracts numeric suffixes from two-argument claim references; this is not a general identifier or semantic parser.

## Complete framed artifact sizes

| Representation | Fixed | Varint | Elias gamma | Elias delta |
|---|---:|---:|---:|---:|
| Flat unsigned triples | 43 B | 52 B | 49 B | 50 B |
| Field-wise delta + zigzag | 48 B | 52 B | **35 B** | 39 B |

These totals include the 16-byte binary envelope (magic/version, codec, transform, arity, count and bit length) and payload padding.

## Baselines over the canonical JSON triple sequence

| Baseline | Size |
|---|---:|
| Canonical JSON | 126 B |
| zlib level 9 | **92 B** |
| bzip2 level 9 | 109 B |
| XZ preset 9 | 144 B |

## Interpretation

- The best tested integer representation was field-wise delta + zigzag followed by Elias gamma: 35 B on this small synthetic fixture.
- This is smaller than the listed generic baselines on this fixture, but it is not evidence of a general compression advantage. The sample is tiny, synthetic, and intentionally simple; no held-out distribution or external corpus was evaluated.
- The transform and tuple arity are explicitly framed and counted. The independent decoder reconstructs the original row-major integer triples.
- No learned/shared dictionary, unknown-value residual strategy, external-source field fidelity, or PBM end-to-end cost was tested. These remain open Phase 7 work.
- Numeric suffix extraction preserves the numeric tuple, not the original string IDs or their namespace prefixes.

The result is a promising codec candidate for larger held-out tests, not a promoted project-wide compression method.
