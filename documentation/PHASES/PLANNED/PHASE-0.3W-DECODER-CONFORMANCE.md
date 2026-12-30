# Phase 0.3W — Independent Decoder and Cross-Representation Conformance

**Status:** planned; not implemented.  
**Dependencies:** 0.3S, 0.3T, and the selected accepted representation from 0.3V-K. If U-G is run, its grammar is an additional optional conformance target.

## Objective

Demonstrate that the published schema and selected encoding can be read by a separate decoder implementation without encoder-only state or hidden lookup tables.

## Scope

1. Implement an independent parser/decoder from the published format contract.
2. Do not reuse encoder-internal objects or mutable in-memory state as the decoder's sole source of truth.
3. Reconstruct canonical capsule records and compare against frozen expected objects.
4. Verify the selected pattern representation and residual data.
5. Verify PBM P4 parsing, dimensions, row stride, padding, byte extraction, and polarity for the carrier path.
6. Publish versioned conformance vectors.
7. Test corruption: truncated streams, altered digests, unknown IDs, wrong reference types, malformed values, unsupported versions, and non-zero row padding.
8. Verify decimal/scaled values, negative/uncertain/approximate/lower-bound claims, time, and contradictory records survive unchanged.
9. Report any shared libraries and schemas used by both implementations.

## Deliverables

Independent decoder package; positive and negative vectors; corruption suite; exact canonical equality report; reproducible execution record.

## Acceptance criteria

Valid vectors reconstruct the exact canonical object. Invalid vectors fail closed with stable error categories. Repeated runs are deterministic. PBM extraction reproduces the expected serialized bytes. Decoder results are reported separately from source truth and compression advantage.

## Early decoder dependency

0.3S already creates a small parser/validator skeleton and conformance vectors. W is the independent implementation and full corruption/conformance gate; it is not the first time schema parsing is tested.
