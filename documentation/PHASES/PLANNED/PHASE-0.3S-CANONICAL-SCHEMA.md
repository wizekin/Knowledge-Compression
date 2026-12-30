# Phase 0.3S — Canonical Capsule Schema Candidate

**Status:** planned; not implemented.

## Objective

Formalize the current miniature Knowledge Capsule as a versioned schema candidate with strict reference, type, and qualifier validation. This is a Phase 0 prototype contract, not proof that the full Phase 1 architecture is complete.

## Inputs

- Phase 0 and Phase 0.2 canonical capsule JSON and execution reports.
- Existing encoder, decoder, and fixed-query fixtures.
- Selected 0.3 cases covering qualifiers, uncertainty, approximate values, lower bounds, incomplete relations, and review items.

## Scope

1. Define versioned shapes for SOURCE, CONCEPT, ENTITY, PREDICATE, CLAIM, EVIDENCE, and CONTEXT.
2. Define ID namespaces, uniqueness, reference resolution, and expected record types.
3. Define ordered typed predicate roles, role counts, and argument validation.
4. Represent negation, uncertainty, modality, time, units, approximate values, lower bounds, and scope explicitly.
5. Keep contradictory claims separate and preserve their evidence independently.
6. Represent unknown references, ambiguous roles, and incomplete relations as unresolved states; do not invent edges.
7. Define canonical serialization, schema version, validation errors, and migration policy.
8. Migrate current Phase 0/0.2 fixtures or document every field that cannot be carried forward.

## Deliverables

Human-readable specification; machine-readable validation schema; reference validator and canonicalizer; valid/invalid fixtures; migration notes; standard-library unit tests; execution report.

## Acceptance criteria

- Existing valid records validate or have an explicit migration record.
- Duplicate IDs, missing references, wrong role types/counts, and illegal role order fail.
- Negation, uncertainty, approximate/lower-bound qualifiers, and contradictions survive serialization unchanged.
- Incomplete relations remain incomplete.
- Repeated canonical serialization is byte-identical.
- Structural validity is never labelled factual truth.

## Out of scope

General-purpose prose understanding, fact-checking, natural-image processing, codec optimization, or full Phase 1 completion.

## Dependency

Phase 0 and 0.2 provide primary fixtures. S becomes a required contract for T, U, and later main Phase 1 design.
