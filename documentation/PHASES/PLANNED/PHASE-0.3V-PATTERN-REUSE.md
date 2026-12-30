# Phase 0.3V — Pattern Reuse and Minimum-Description-Cost Benchmark

**Status:** planned; not implemented.  
**Dependencies:** 0.3S, 0.3T, 0.3U.

## Objective

Determine when recurring knowledge structures or mathematical paths become cheaper when a reusable definition is stored once and instantiated many times. Include the full representation cost, not just instance payloads.

## Benchmark design

Create frozen corpora with increasing repetition counts, including:
- repeated claim shapes with different entity identifiers;
- repeated typed relation subgraphs;
- repeated visual path/primitive sequences;
- near-matches with changed role order, qualifier, unit, scope, or evidence;
- negated, uncertain, approximate, lower-bound, and contradictory cases.

Compare at least two equivalent encodings: independent instance encodings and shared pattern definitions plus references/instances and residuals.

## Required accounting

Count pattern definitions, version IDs, schemas, code tables, dictionaries, registries, entity/claim IDs, references, evidence, provenance, qualifiers, residuals, and decoder resources. Report whether any component is assumed pre-shared. Include raw and conventionally compressed equivalents with equivalent information and declared settings.

## Deliverables

Frozen benchmark corpus and manifest; deterministic runner; per-pattern and per-corpus cost tables; raw/bit/byte reports; pattern promotion/rejection decisions.

## Acceptance criteria

Totals are reproducible; savings remain after all overhead is included; promotion uses exact bit cost or minimum description length; near-matches preserve required semantic distinctions; storage, fidelity, and visual utility are reported separately.

## Decision rule

A repeated pattern that does not reduce full cost is not promoted as a compression device. It may be retained as an organizational/visual abstraction only if that separate utility is tested.
