# Main Phase 7 — Numerical/Entropy Codec (foundation experiment)

## Bounded objective
Establish independently decodable integer-sequence codecs before attempting learned dictionaries, semantic field models, or a new capsule wire format. Existing Phase 1 capsule and Phase 5 PBM formats are not changed.

## Implemented comparison
- fixed-width unsigned integers (sequence-wide width)
- unsigned LEB128-style variable-length integers
- Elias gamma
- Elias delta
- field-wise delta transform with zigzag mapping for signed differences
- raw canonical JSON, zlib level 9, bzip2 level 9 and XZ preset 9 baselines

The binary artifact counts its magic/version, codec ID, transform ID, tuple arity, integer count, exact bit length and payload. Field-delta mode is reversed by the independent decoder; it does not rely on an unstated external transform. Compressed baselines are measured over the same canonical JSON triple sequence. The deterministic default triples are synthetic. Use `--capsule` to run the narrow numeric-suffix adapter over a supplied KC capsule; this is not a general identifier parser.

## Run
```bash
python -m unittest discover -s Phase_7/tests -v
python Phase_7/run_phase7.py
python Phase_7/run_phase7.py --capsule path/to/capsule.json
```

## Interpretation
A codec round-trip proves only exact recovery of the tested integer sequence. It does not prove source fidelity, semantic equivalence, or a compression advantage. Compare complete artifact bytes, not payload bits alone. Field-wise delta is a reversible transform, not a learned dictionary. This foundation packet does not yet test shared dictionaries or residual escape models; those remain later Phase 7 experiments and require held-out evaluation plus full shared-model accounting.

## Connection to visual-carrier objective
The codecs produce a binary stream that can subsequently be passed to the existing Phase 5 PBM P4 carrier. Phase 7 measures numerical stream cost independently; a later combined test must count PBM headers/raster padding and compare the same compressed bytes before and after rasterization. No visual semantics or image-based decoding are claimed.
