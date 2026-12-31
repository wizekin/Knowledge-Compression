# Main Phase 1 — Architecture and Canonical Knowledge Model

**Status:** implemented for the versioned architecture, conservative 0.3S migration and declared source-field conformance scope. It does not establish source truth, open-domain extraction, compression advantage or natural-image decoding.

## Canonical format

The format is KC-KNOWLEDGE-CAPSULE version 1.0.0. It defines nine collections:

| Record | Purpose | Invariant |
|---|---|---|
| SOURCE | Source work and bibliographic identity | A title or URL alone is not snapshot identity; capture bytes and provenance remain separately declared. |
| ENTITY | Concept or particular-thing identity | Identity is separate from its label. |
| PREDICATE | Relation definition | Ordered roles are unique and order-sensitive. |
| CLAIM | One role-bound proposition | A claim is not evidence; contradictions remain separate. |
| EVIDENCE | Claim/source support relation | Stance is explicit and is not a truth score. |
| EXCERPT | Captured evidence text | Excerpt identity does not imply a full-document hash. |
| CONTEXT | Bounded grouping | Membership does not merge claims or make them timeless. |
| PATTERN | Candidate or tested reusable structure | Validation requires exact reconstruction, held-out testing and full-cost measurement. |
| VISUAL_BINDING | Optional mapping to a visual symbol/grammar | A binding does not replace canonical meaning and requires a decoder identity. |

The first seven collections preserve the 0.3S model. PATTERN and VISUAL_BINDING are explicit, empty-by-default extension points. Their presence does not assert that a pattern has been learned or that a visual codec exists.

## Canonical rules

- IDs are unique within namespaces and references must resolve.
- Predicate argument order must match ordered_roles exactly. Every ordered role has an explicit role_types declaration; reference roles name a namespace, scalar roles name a supported typed-value kind, and ANY is used only when legacy observations are not type-uniform.
- Typed values distinguish strings, integers, base-10 decimals, booleans, nulls, quantities, dates, ranges, polarity, modality, uncertainty, scope, arrays, objects and references.
- present, explicit_empty, unknown, unresolved and unsupported remain distinct.
- false, zero, empty string, explicit null and an absent field are not interchangeable.
- Evidence, excerpts and sources remain separate.
- Context membership is bidirectional and does not collapse records.
- A proposed pattern is not a validated pattern. Validation requires exact reconstruction, a held-out test and full-cost measurement.
- Visual bindings require a resolvable target, symbol, grammar version and decoder identifier.
- Canonical JSON is UTF-8, sorted-key, compact JSON. Binary floating-point values are rejected; decimal values use canonical base-10 strings.
- Structural validation is not factual verification.

## Conservative migration

The migrator accepts only canonical 0.3S.1 capsules. It preserves original metadata, all existing record fields and IDs, adds explicit inferred role_types declarations to predicate records, adds empty PATTERN and VISUAL_BINDING collections, and records the migration policy. A role type is inferred only from consistent observed argument value types; mixed or absent observations become ANY. It does not reinterpret legacy qualifiers or infer source facts.

## Source-field fidelity contract

The field-contract checker evaluates a declared inventory of JSON Pointer source fields against a canonical projection. Every declared field must have exactly one mapping. It supports exact JSON identity, typed-value mapping and stateful typed-value mapping. A missing source field must map to an explicit non-present state.

The checked-in fixture contains seven synthetic fields, including explicit null, false and one absent field. It demonstrates that the comparison detects changed values and ambiguous absence. It is not evidence about an external publisher or the Phase 0 capsules.

## Run

From repository root:

    python -m unittest discover -s Phase_1/tests -v
    python Phase_1/run_phase1.py

Python 3.12 standard library only; no third-party dependencies.

## Connection to the visual-carrier objective

The canonical model supplies typed, linked objects that could later be assigned to a mathematical visual grammar. PATTERN and VISUAL_BINDING keep reusable structure separate from its visual representation. This phase defines the interface only: it does not map natural-image patterns, rasterize knowledge, or demonstrate visual usefulness or compression.

## Files

- knowledge_capsule.py — canonical validator, deterministic serializer and 0.3S.1 migration.
- schema/knowledge_capsule.schema.json — JSON Schema envelope and record shapes.
- source_field_contract.py — deterministic JSON Pointer field-preservation checker.
- fixtures/ — synthetic field-contract conformance vectors.
- tests/test_phase1.py — positive, negative and migration tests.
- tests/test_adversarial_contracts.py — malformed type, reference and Unicode edge cases.
- run_phase1.py — deterministic runner and report.
- output/phase1_report.json — generated report.
