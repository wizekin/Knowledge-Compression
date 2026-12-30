# Phase 0.3S — Canonical Capsule Schema and Early Conformance Parser

**Status:** complete for the defined structural-schema and migration scope. GitHub Actions run 33 passed 29/29 tests and the migration runner; no source-truth or compression claim is implied.

## Purpose

Freeze a minimal versioned record contract for the Phase 0/0.2 Knowledge Capsules and provide an executable parser/validator before provenance and knowledge-pattern experiments. This is a Phase 0 prototype, not the full main Phase 1 architecture.

## Run

From the repository root:

    python -m unittest discover -s Phase_0_3S/tests -v
    python Phase_0_3S/run_phase03s.py

The phase uses only the Python standard library. GitHub Actions executes the same tests and migration check.

## Record model

- SOURCE — source work/capture metadata.
- ENTITY — legacy concept identity and label.
- PREDICATE — relation definition with ordered roles.
- CLAIM — role-bound arguments, typed qualifier values, polarity/modality/uncertainty state, context and evidence references.
- EVIDENCE — source/excerpt reference plus stance.
- EXCERPT — captured evidence text and locator.
- CONTEXT — explicit source and claim membership.

IDs are unique within each namespace. References declare a namespace and target ID. Predicate roles and argument ordinals must match exactly. Claims are never merged by a canonical key; contradictory claims remain separate records.

## Typed values and epistemic states

Supported values include strings, integers, decimal strings, quantities with units and approximation/operators, dates with precision, date ranges, polarity, modality, uncertainty, scope, arrays, objects, nulls and typed references.

A missing qualifier is distinct from an explicitly empty, unknown, unresolved or unsupported qualifier. A present state requires a value. Decimal values are base-10 strings, not binary floating-point numbers.

## Conservative migration

The two checked-in vectors migrate the actual Phase 0 and Phase 0.2 capsules. Legacy argument strings that resolve to concept IDs become ENTITY references; other values retain their JSON types. Existing qualifier keys and values are preserved with origin=legacy_untyped. No attempt is made to infer quantities from labels, or to infer polarity, modality, uncertainty or scope from prose.

The migration does not claim source truth. It preserves the existing capsule representation and records what the old format did not specify.

## Validation contract

The parser rejects malformed JSON, duplicate JSON keys, unsupported versions, duplicate record IDs, unresolved/wrong-namespace references, invalid role order/count, duplicate references/qualifiers, malformed typed values, invalid states, and invalid evidence stances using stable error codes.

Canonical JSON uses UTF-8, sorted object keys, compact separators and no non-finite numbers. Structural validation is not factual verification and does not demonstrate compression.

## Files

- canonical_capsule.py — parser, validator, typed-value checks and canonical serializer.
- schema/canonical_capsule.schema.json — machine-readable JSON Schema.
- migrate_legacy.py — deterministic conservative migration.
- fixtures/ — migrated Phase 0 and 0.2 conformance vectors.
- tests/test_canonical_capsule.py — positive and negative tests.
- run_phase03s.py — reproducible migration-vector runner.
- migration_report.json — migration inventory and explicit limitations.
- output/phase03s_report.json — generated execution report.
