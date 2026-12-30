# Knowledge Compression — Phase 0.2 Demo

This bundle contains the updated four-source capsule, the KC-P0 numeric stream, the direct data-bearing PBM P4 carrier, the independent decoder, the encoder, the integration runner, and the execution report.

Run `python run_phase02.py` from this directory to reproduce the Phase 0.2 integration from the original `capsule.json` baseline. The script expects the baseline capsule and encoder/decoder scripts to be in the same directory.

The PBM is the actual bitstream represented as black/white pixels. It is not the optional human-readable graph preview. The `.kcnum` and `.pbm` files carry the same bytes; do not count both as separate payloads.

The new S004 propositions were manually curated. The deterministic matching step compares predicate IDs and role/value arguments; it does not perform general semantic understanding. See the report for limitations and measurements.
