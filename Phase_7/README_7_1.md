# Phase 7.1 — External Wikidata held-out codec experiment

This experiment extends the Phase 7 integer-codec foundation to a fresh, frozen Wikidata snapshot using the same four-property country query family used in Phase 6.

## Method
- Fetch a JSON SPARQL response, or pass a frozen response with `--snapshot`.
- Extract unique `(QID, PID, QID)` triples.
- Split deterministically: SHA-256 of the ASCII triple joined by NUL, first 32 bits modulo 5; bucket 0 is held out.
- Sort each partition lexicographically by its full identifiers.
- Encode the decimal suffixes field-wise using delta + zigzag, then fixed-width, varint, Elias gamma or Elias delta.
- Decode independently and reconstruct the exact QID/PID/QID strings.
- Compare the complete held-out artifact against canonical JSON, zlib-9, bzip2-9 and XZ-9.

The wrapper counts namespace prefixes, field order, schema/version, metadata length, inner codec header, payload and padding. No codebook or learned dictionary is used.

## Run
```bash
python -m unittest discover -s Phase_7/tests -v
python Phase_7/external_wikidata_experiment.py
python Phase_7/external_wikidata_experiment.py --snapshot path/to/sparql-response.json
```

The GitHub Actions artifact stores the exact source response, report and held-out encoded candidates for replay.

## Scope boundary
Only the three identifier fields are encoded. Evidence, excerpt text, labels, qualifiers and provenance are excluded, so this is not a full knowledge-capsule compression result. The fresh snapshot may differ from the Phase 6 response. No learned dictionary/residual model, factual adjudication, semantic parsing, or PBM carrier test is included.

## Visual-carrier connection
The winning (if any) binary stream can later be passed to the Phase 5 PBM P4 carrier. This step isolates whether field-aware numerical coding reduces the source triple representation before rasterization; it does not claim image pixels encode knowledge meaning.
