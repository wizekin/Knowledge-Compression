# Knowledge Compression — Phase 0 demo bundle

This bundle contains the first real-source Knowledge Capsule experiment.

## Run

Requires Python 3.10+ and Pillow.

```bash
python build_phase0.py
python run_phase0.py
```

`run_phase0.py` runs the build, standalone numeric encoder, independent decoder, direct PBM bitstream encoder/decoder, canonical equality checks, integrity checks, fixed query tests and storage measurements. The PBM data file contains the actual serialized data bits (one pixel per bit); it is not a diagram of the knowledge graph.

## Main files

- `build_phase0.py` — curated sources, concepts, predicate definitions, contexts, evidence and claims.
- `encode_phase0.py` — KC-P0-NUMERIC string-table + tagged-value baseline encoder.
- `decode_phase0.py` — separate decoder; does not import encoder code.
- `encode_kcnum_to_pbm.py` — packs each bit of the numeric stream into one PBM P4 pixel (1=black, 0=white).
- `decode_pbm_to_kcnum.py` — independently extracts the exact original byte stream from PBM P4.
- `render_visual.py` — optional project-specific, data-driven human-readable graph preview.
- `run_phase0.py` — end-to-end runner and report generator.
- `capsule.json` — human-readable capsule.
- `capsule.canonical.json` — deterministic canonical JSON bytes.
- `capsule.kcnum` — numeric wire-format demonstration.
- `decoded_capsule.json` — standalone decoder output.
- `capsule_data.pbm` — **the actual data-bearing PBM P4 bitstream**. Its raster is byte-for-byte identical to `capsule.kcnum`.
- `capsule_from_pbm.kcnum` — recovered numeric stream, expected to be byte-for-byte identical to `capsule.kcnum`.
- `decoded_capsule_from_pbm.json` — canonical object independently decoded after PBM extraction.
- `knowledge_capsule_graph_preview.pbm` — optional diagram only; not the encoded data.
- `knowledge_capsule_graph_preview.png` — optional human-readable graph preview.
- `plain_language_baseline.txt` — readable comparison baseline containing the same selected knowledge records.
- `phase0_report.json` / `Phase 0 Execution Report.md` — machine-readable and human-readable test results.

## Important boundaries

This is a manually curated three-source prototype, not an automatic article reader. The numeric file is a simple lossless serializer, not the final Unique Number Formula codec. The data-bearing PBM is a direct pixel encoding of that serializer's bits; an independent decoder extracts the bytes exactly and the capsule decoder then reconstructs the canonical object. The optional graph preview is not the data carrier. The storage results do not show an advantage over the compressed plain-language baseline.
