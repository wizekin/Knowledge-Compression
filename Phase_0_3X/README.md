# Phase 0.3X — Integrated Phase 0 Decision

## Purpose

Close Phase 0 with a reproducible, evidence-backed decision across five independent scorecards: knowledge-field fidelity, exact decoding, automatic pattern reuse, storage efficiency, and visual usefulness. A successful structural gate must not be promoted into a claim about a different scorecard.

## Reproduction

From the repository root, with Python 3.12:

```sh
python -m unittest discover -s Phase_0_3X/tests -v
python -m pip install zstandard==0.23.0
python Phase_0_3X/run_phase03x.py
```

The runner re-runs the ten legacy deterministic query checks on both the original Phase 0 and integrated Phase 0.2 capsules (20/20 total), then re-executes the test suites and runners for 0.3S, 0.3T, 0.3V-K and 0.3W in dependency order. It then builds a deterministic decision report and records SHA-256 hashes for the frozen source capsules, migrated fixtures, geometry/PBM inputs and upstream reports. It does not modify those inputs. Upstream runners regenerate their declared outputs.

## Integrated findings

- **Knowledge-field fidelity — NOT ESTABLISHED.** The capsules were manually curated. The available tests establish schema validity, canonical migration, excerpt byte identity and record-hash consistency, not a complete source-field-to-capsule comparison or source truth.
- **Exact decoding — PASS, bounded.** The independent Python decoder validates canonical objects, excerpt provenance, the held-out pattern stream, abstract geometry specification and synthetic PBM P4 raster/sidecar. It is not a second-language implementation. Full publisher documents are unavailable.
- **Automatic pattern reuse — NEGATIVE on this corpus.** Three patterns were learned from 27 training claims; none of 13 held-out claims reused one. Exact reconstruction still passed.
- **Storage efficiency — NEGATIVE on this corpus.** The complete pattern codec is 15,015 B versus 11,076 B raw, 1,388 B XZ, 1,336 B Zstandard and 5,034 B Re-Pair. Shared schema/decoder runtime is excluded and disclosed.
- **Visual usefulness — UNMEASURED.** The 2608×3214 PBM is synthetic; its sidecar supplies the vector specification. Pixel-to-semantic-vector decoding and a task advantage over simpler representations are not implemented or measured.

## Phase decision

**Proceed with limits to Main Phase 1 — Architecture and canonical knowledge model.** The schema, available excerpt provenance and bounded independent-decoder gates pass. Phase 1 may specify and generalise the Knowledge Capsule and define deterministic source-field fidelity contracts. It must not assume automatic extraction, source completeness or semantic correctness.

Do **not** claim a compression method or proceed to new visual-language/natural-image work on this evidence. Defer optional 0.3U-G unless a concrete geometry question arises. E001 remains optional and is not required to close Phase 0.

## Connection to the natural-image carrier objective

The current knowledge structures are potential symbolic inputs to a later visual carrier, but the evidence does not yet justify mapping them onto natural-image patterns. The pattern learner found no held-out reuse, the raster is a synthetic reference, and no semantic pixel decoder or separate visual task advantage exists. Phase 1 therefore advances the knowledge representation only; it does not advance a claim of image-based encoding.

## Scope and integrity

This is a decision over the frozen Phase 0 corpus and declared tests. It is not independent source verification, broad-domain generalisation, cross-language interoperability, compression proof, or natural-image understanding. A negative result is preserved rather than hidden behind the structural PASS.


## Verified CI run

GitHub Actions run 52 passed: 12/12 Phase 0.3X tests; 29/29 0.3S, 19/19 0.3T, 10/10 0.3V-K and 26/26 0.3W tests were re-run, and all four upstream runners succeeded. The ten deterministic lookups passed on both Phase 0 and Phase 0.2 capsules (20/20). See [run 52](https://github.com/wizekin/Knowledge-Compression/actions/runs/52774865468).
