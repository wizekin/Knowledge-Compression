# Phase 0.3T — Source Snapshot and Locator Provenance

**Status:** planned; not implemented.  
**Dependency:** 0.3S.

## Objective

Make source and evidence references reproducible by recording exactly which bytes were captured, what those bytes represent, and how evidence spans are located. A digest must never imply a larger byte scope than it actually covers.

## Inputs

- The versioned schema and validator from 0.3S.
- Phase 0/0.2 source records.
- Actual accessible source bytes or explicitly bounded excerpt bundles.
- Existing claim/evidence references.

## Scope

1. Separate source work, edition, version, manifestation, captured snapshot, excerpt bundle, and locator.
2. Record URI, publisher, publication/update date, capture date, media type, encoding, and byte scope.
3. Hash the actual captured bytes; label whether a digest covers a full document, snapshot, excerpt bundle, evidence span, or canonical record.
4. Define stable page, section, paragraph, table-row, and timestamp locators where applicable.
5. Preserve exact evidence text and offsets within the declared byte snapshot; distinguish byte offsets from Unicode character offsets.
6. Record source relationships and derivative/copy relationships deterministically.
7. Preserve revisions as new snapshots instead of overwriting old identities.
8. Provide reproducible fixtures using machine-readable or public source bytes with explicit licenses.

## Deliverables

Source registry schema; snapshot manifest; locator model; frozen sample bytes/excerpt bundles; provenance validator; hash/offset and Unicode tests.

## Acceptance criteria

- Every digest recomputes from the exact declared bytes.
- Every manifest declares digest scope, media type, and encoding.
- Every evidence locator resolves within its declared snapshot.
- Source revisions produce new snapshot identities.
- Excerpt hashes cannot be mistaken for whole-document hashes.
- A URL/title alone cannot pass as proof that bytes were captured.

## Excluded methods

No manual evidence adjudication or human correction loop is part of this phase. The validator checks byte and locator consistency; it does not certify source truth or independence.

## Integrity warning

SHA-256 establishes byte identity for the bytes hashed. It does not prove factual accuracy, logical entailment, or source independence.
