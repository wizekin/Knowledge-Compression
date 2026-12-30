# Phase 0.3S — Minimal Canonical Capsule Schema and Early Conformance Parser

**Status:** planned; not implemented.

## Objective

Freeze the smallest versioned contract needed by the Phase 0/0.2 Knowledge Capsules and the next structured pattern experiment. This is a Phase 0 prototype contract, not the full main Phase 1 architecture.

## Inputs

- Phase 0 and Phase 0.2 canonical capsule JSON.
- Existing independent encoder/decoder wire-format behavior.
- Existing qualifier, approximate-value, lower-bound, unresolved, and incomplete-relationship examples.

## Scope

1. Define versioned SOURCE, CONCEPT, ENTITY, PREDICATE, CLAIM, EVIDENCE, and CONTEXT records.
2. Define ID namespaces, uniqueness, typed reference resolution, ordered predicate roles, and role counts.
3. Define typed canonical values for strings, integer/decimal quantities, units, dates/ranges, polarity, modality, uncertainty, and scope.
4. Distinguish absent, explicitly empty, unknown, unresolved, and unsupported values.
5. Keep contradictory claims separate; do not merge them through a canonical key.
6. Define evidence stance and attribution separately from the claim itself.
7. Define deterministic serialization, numeric precision/scale rules, version compatibility, and stable validation error codes.
8. Migrate Phase 0/0.2 fixtures or record each migration loss explicitly.
9. Produce a small parser/validator skeleton and positive/negative conformance vectors immediately. This is the early format reality check before U/V/W.

## Deliverables

Human-readable schema; machine-readable schema/validator; canonicalization module; validator and parser skeleton; valid/invalid fixtures; migration report; standard-library unittest tests.

## Acceptance criteria

- Valid Phase 0/0.2 records validate or have explicit migration records.
- Duplicate IDs, missing/wrong-type references, invalid role order/count, and invalid qualifier/value shapes fail.
- Negation, uncertainty, approximate values, lower bounds, time, and contradiction remain unchanged through canonical serialization.
- Incomplete relationships remain incomplete.
- Canonical serialization is byte-identical across repeat runs.
- The parser rejects unsupported versions and malformed data using stable errors.
- Passing schema validation is labelled structural validity, not truth.

## Excluded methods

No human annotation or manual adjudication is required or used. No LLM, embedding, or neural extractor is part of this schema phase.

## Dependency

Phase 0/0.2 are the source fixtures. S is required by T and V-K, and the parser skeleton is strengthened into the independent decoder/conformance package in W.
