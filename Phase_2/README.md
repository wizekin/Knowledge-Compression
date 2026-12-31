# Main Phase 2 — Source Identity and Field-Level Provenance

**Status:** implemented for the checked-in synthetic structured-record conformance fixture. This is not external-source validation.

## Purpose

Generalise the Phase 0.3T provenance approach for the Main Phase 1 canonical Knowledge Capsule. Phase 2 gives source identity, exact captured bytes, snapshots and field-level provenance explicit, independently verifiable representations. It does not alter the Phase 1 capsule schema or the historical 0.3T.1 sidecar format.

## Identity dimensions

Each source record keeps these dimensions separate:

- **Work:** declared work identity; no cross-publisher equivalence is inferred.
- **Edition:** declared edition identity; publication date alone is not silently treated as a version.
- **Version:** explicit version or unknown.
- **Manifestation:** declared representation/URL; a URL does not prove that bytes were captured.
- **Snapshot:** content-addressed identity for the exact captured bytes plus canonical identity metadata.
- **Capture completeness:** `complete_document`, `partial_excerpt_bundle`, `structured_record`, or `unknown`.

The manifest states whether complete publisher-document bytes were included. The flag is derived only from an explicit `complete_document` declaration; it does not independently authenticate that declaration.

## Hash scopes

| Digest | Exact scope |
|---|---|
| Snapshot content SHA-256 | Exact bytes stored in the snapshot file |
| Snapshot identity SHA-256 | Canonical identity JSON UTF-8 bytes + NUL + exact snapshot bytes |
| Field value SHA-256 | Canonical JSON UTF-8 bytes of the value selected by the source JSON Pointer |

Hashes establish identity within these scopes. They do not prove authenticity, factual truth, publisher origin, or completeness.

## Field-level provenance

Each mapping declares a unique mapping ID, source ID, source JSON Pointer and canonical target JSON Pointer. The manifest records the snapshot ID, source locator, selected-value hash and typed expected target value. The verifier checks the snapshot bytes, resolves the pointer, recomputes the field digest and optionally compares the target value in a supplied canonical projection.

A missing source field must declare an explicit non-present state (`unknown`, `unresolved`, `unsupported`, or `explicit_empty`). Present `false`, zero, empty strings and explicit null remain distinct typed values. Duplicate source mappings and duplicate canonical targets are rejected.

This is a deterministic mapping/conformance mechanism, not automatic semantic extraction. A mapping's existence does not prove that the chosen canonical field is the right interpretation of the source field.

## Fixture and tests

The checked-in fixture is one synthetic JSON record with five present fields and one absent field explicitly mapped to `unknown`. It deliberately includes `false`, `0` and explicit `null` to ensure they remain distinct. Tests cover exact verification, byte mutation, identity/version changes, incomplete-capture labelling, duplicate mappings, missing source fields, canonical-value mutation, unsafe paths, float rejection, undeclared bytes, source/snapshot mismatch and field-hash mutation.

## Run

From repository root:

```bash
python -m unittest discover -s Phase_2/tests -v
python Phase_2/run_phase2.py
```

Python 3.12 standard library only.

## Connection to the visual-carrier objective

Phase 2 ensures that canonical fields proposed for later mathematical visual symbols can retain a traceable path back to captured source data. It supplies provenance and verifiable field identity, not the visual grammar, image-pattern encoding, pixel decoder, compression gain or visual-usefulness evaluation.

## Limitations

- Only a synthetic structured JSON fixture is exercised here.
- No external publisher bytes or complete publisher documents are supplied.
- Source-field mappings are explicit; this phase does not discover or semantically validate them.
- JSON Pointer locators address fields in structured JSON snapshots; the phase does not claim publisher page/line resolution.
- No compression or natural-image encoding is measured.

The manifest is now self-checksummed with a canonical SHA-256 digest. Verification checks the manifest digest before trusting snapshot paths, source identities, field mappings or selected-value locators. Snapshot JSON is parsed with duplicate-key rejection; unsafe paths and malformed pointers fail closed. Tests that target a specific downstream invariant reseal the manifest after deliberate mutation, so the test reaches that invariant rather than stopping at the integrity envelope.
