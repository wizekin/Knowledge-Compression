# Phase 0.3W — Independent Decoder and Cross-Representation Conformance

**Status:** planned; not implemented.  
**Dependencies:** 0.3S–0.3V.

## Objective

Prove that the canonical schema, mathematical path representation, and PBM carrier can be decoded by an implementation independent enough to detect encoder-specific assumptions and hidden shared state.

## Scope

1. Implement a separate decoder with independent parsing and validation logic.
2. Do not rely on encoder-only intermediate objects, hidden mutable registries, or in-memory state.
3. Verify exact canonical input/output equality.
4. Verify PBM P4 dimensions, row stride, padding, and pixel-to-byte extraction.
5. Verify path grammar parsing and exact primitive reconstruction.
6. Publish versioned conformance vectors.
7. Test truncated streams, altered digests, unknown IDs, wrong types, malformed paths, unsupported versions, and non-zero padding.
8. Verify negative, uncertain, contradictory, approximate, and lower-bound values survive unchanged.

## Deliverables

Independent decoder package; conformance vectors; positive/negative fixtures; corruption tests; canonical-equality report; reproducible execution record.

## Acceptance criteria

Valid fixtures reconstruct the exact expected object. Invalid fixtures fail closed with stable error categories. Repeated runs are deterministic. PBM extraction reproduces the expected serialized bytes. Decoder correctness is reported separately from semantic truth and storage efficiency.

## Independence requirement

The decoder may share the published format specification, but not hidden encoder state or an encoder-only intermediate representation as its sole parser.
