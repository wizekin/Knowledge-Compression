# Phase 0.3W — Independent Decoder and Cross-Representation Conformance

**Purpose:** independently implement the published Phase 0 contracts and verify that valid representations reconstruct exactly while malformed or corrupted inputs fail closed.

## Independence boundary

`independent_decoder.py` imports none of the producer/validator modules from 0.3S, 0.3T, 0.3V-K, 0.3O or 0.3P. It independently implements:
- 0.3S canonical JSON parsing, typed-value/reference/qualifier validation and version checks;
- 0.3T provenance manifest, snapshot, locator, evidence-span and record-hash verification;
- 0.3V-K pattern-template substitution and raw-record decoding;
- 0.3O abstract geometry grammar and primitive/registry conformance;
- 0.3P PBM P4 header, dimensions, row stride, pixel polarity, sidecar and hash verification.

This is an independently written implementation in Python, not a second-language implementation. The 0.3S schema and published phase outputs are the contracts and test vectors.

## Frozen inputs

The runner consumes the committed Phase 0/0.2 migrated capsules, both 0.3T provenance manifests and their excerpt-bundle snapshots, the 0.3V-K held-out stream, the 0.3O visual specification, and the 0.3P PBM P4 raster plus sidecar. It does not retrain or mutate any upstream model.

## PBM P4 handling

The parser computes row stride as `ceil(width/8)`, validates exact raster length, and unpacks pixels MSB-first. For widths not divisible by eight, unused low bits in each row are padding and are not interpreted as pixels. The tests include non-byte-aligned rows, truncated data and extra data. The committed 0.3P reference happens to have width 2608 (already byte-aligned).

## Geometry and pattern grammar

The 0.3V-K decoder validates pattern IDs, slot inventories, slot counts and raw fallback records. The 0.3O decoder validates the six declared primitive kinds, stable IDs, coordinate types, directed edge endpoints/coordinates, qualifier-to-measurement bindings, incomplete relationships that must not create edges, and source/registry consistency.

The 0.3P sidecar preserves the exact 0.3O vector specification and binds it to the raster by SHA-256. The decoder verifies that relationship. It does **not** perform OCR or infer the vector scene from raster pixels; pixel-to-semantic-vector reconstruction is not implemented.

## Run

From repository root:

```sh
python -m unittest discover -s Phase_0_3W/tests -v
python Phase_0_3W/run_phase03w.py
```

Python 3.12 standard library only. Generated report: `output/phase03w_report.json`.

## Limits

- Structural validation, hashes and exact reconstruction are not source-truth or factual verification.
- 0.3T only has excerpt-bundle bytes; complete publisher documents are not available.
- 0.3V-K had 0/13 held-out pattern matches and no storage advantage. This phase verifies decoding, not the compression hypothesis.
- Geometry coordinates are abstract layout coordinates, not geographic coordinates.
- The PBM is a synthetic reference, not a natural photograph or demonstrated natural-image carrier.
- No natural-image semantic decoding, compression advantage, or visual usefulness is claimed.
