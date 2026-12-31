# Main Phase 5 — Mathematical Visual Language and PBM Representation

## Bounded experiment
Nine distinct 8×8 monochrome glyphs identify the nine canonical capsule record collections. Each record is represented by its collection glyph, a 4-byte record length, and exact canonical JSON record bytes. The envelope and self-describing symbol table are included in the raster stream.

The stream is represented as PBM P4 with width 8. Each stream byte becomes one 8-pixel raster row; the PBM height determines the exact raster byte count. Grammar 1.1.0 appends a SHA-256 digest over the complete binary stream before the digest, so payload corruption is detected before record parsing. No external sidecar is needed. The decoder is a separate implementation and does not import encoder code. It rejects altered or noncanonical symbol tables, carrier layouts, record JSON, and stream bytes rather than silently reinterpreting glyphs. The decoder retains read compatibility with grammar 1.0.0 files; the encoder writes 1.1.0.

## Gate discipline
Phase 4's candidate pattern remains proposed because it did not beat storage baselines. Phase 5 therefore visualises canonical record types only. It does not create a VISUAL_BINDING for an unvalidated pattern and does not claim learned-pattern visualisation.

## Run
python -m unittest discover -s Phase_5/tests -v
python Phase_5/run_phase5.py

## Interpretation
A successful decode demonstrates a reversible PBM carrier for these capsule records. It does not establish semantic understanding, natural-photo decoding, visual usefulness, or a storage advantage. Record bodies remain canonical JSON bytes carried as raster rows; glyphs identify collection types only.

The report compares complete PBM files (including in-band grammar descriptor, envelope, record lengths, glyphs, integrity digest and PBM header) with canonical JSON and XZ. Zstandard is measured only if installed. The committed PBM fixture files and `phase5_report.json` still describe grammar 1.0.0. The encoder now writes 1.1.0, so the published byte comparisons apply only to those committed 1.0.0 fixtures. Regenerate the Phase 5 outputs before publishing any 1.1.0 size comparison.
