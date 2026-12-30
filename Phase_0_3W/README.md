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

## Verified results — GitHub Actions run 46

**PASS — 26/26 tests**

- Phase 0 canonical capsule: 27 claims; 37 entities; 21 predicates; 11 evidence records; 10 excerpts; 3 sources; 1 context. Canonical SHA-256: `270b8815384aec77e8acf07eb0c729c4f22a0acf20ade8f9249bb4d5620bc6e4`.
- Phase 0.2 canonical capsule: 40 claims; 54 entities; 28 predicates; 25 evidence records; 12 excerpts; 4 sources; 1 context. Canonical SHA-256: `2ca9b0848bdf882428901fd1602cbf7b3050574f669cfd53c58e0313693fe61a`.
- Provenance verified across both capsules: 7 snapshots, 29 locators, 36 evidence spans and 274 canonical-record hashes. Complete publisher-document hashes: 0 (the inputs contain excerpt bundles only).
- V-K stream: 13 held-out records decoded exactly; decoded and expected SHA-256 both `9803e1f20ce162d286265ab1b6e64cb5f03245cc098f532eeba12804b59f5ecf`.
- O geometry grammar: 6 locations, 3 directed relations, 6 measurements, 8 qualifiers, 1 incomplete relationship and 4 context references; specification reconstructed exactly.
- P4: 2608 × 3214 pixels; 326 bytes per row; 1,047,764 raster bytes; 0 padding bits per row; 28 primitive IDs; PBM and sidecar hashes verified.
- Corruption tests cover duplicate JSON keys, unsupported versions, unknown references, qualifier corruption, unsafe provenance paths, changed capsule/snapshot hashes, unknown pattern IDs, invalid slots, invalid geometry references/coordinates, and truncated/extra PBM raster data.

Run: [GitHub Actions run 46](https://github.com/wizekin/Knowledge-Compression/actions/runs/52771849171). Generated report: `output/phase03w_report.json`. Output commit: `3bef0865530cf21e6f86de28c80d2cdac9f93cd0`. Artifact: `Phase_0_3W-52771849171` (5,284 bytes; SHA-256 `101eb008a7b3533d83323a75ecc750cfe029864331fab25b50048b0b49d070fb`).

**Interpretation:** this is an independently written Python decoder, not a second-language implementation. The PBM pixels and sidecar are verified, but pixel-to-semantic-vector reconstruction is not implemented. Exact structural recovery and hash verification do not establish source truth, factual accuracy, compression advantage or natural-image semantic decoding.
