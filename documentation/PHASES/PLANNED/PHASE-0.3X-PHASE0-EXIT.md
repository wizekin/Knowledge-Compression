# Phase 0.3X — Integrated Phase 0 Exit Review

**Status:** planned; not implemented.  
**Dependencies:** accepted outputs from 0.3S–0.3W and the original Phase 0 source-linked capsule.

## Objective

Run the miniature source-grounded knowledge system end to end and decide whether it meets the Phase 0 exit conditions. Report pass, partial, fail, or not-measured separately for each success dimension.

## Required checks

- Canonical schema validation and exact reconstruction.
- Source snapshot, hash scope, locator, and evidence-span verification.
- Fixed query suite covering supported role, time, negation, uncertainty, units, and contradictions.
- Independent numeric decoding.
- PBM P4 pixel-to-byte extraction and canonical decode.
- Mathematical path/primitive round-trip for the declared supported subset.
- Pattern-reuse benchmark with all shared resources included.
- Reproducibility from frozen inputs and manifests.
- Explicit unresolved claims, ambiguous units, source overlaps, and review items.

## Four separate scorecards

| Dimension | Exit question |
|---|---|
| Knowledge fidelity | Does the decoded capsule preserve all required fields and distinctions? |
| Learning efficiency | Does reuse reduce later correction effort without increasing errors, and is there enough evidence to judge it? |
| Visual usefulness | Does the visual representation improve a defined retrieval, comparison, or navigation task? |
| Storage efficiency | Is the complete representation smaller than an equivalent baseline after shared resources and decoder costs are counted? |

## Deliverables

Integrated runner and frozen-input manifest; integrity report; query/conformance report; storage comparison; intervention/correction report where measured; risk register; Phase 1 go/no-go recommendation.

## Acceptance criteria

Mandatory structural, provenance, query, and carrier checks are reproducible. Independent decoding reconstructs the expected canonical object. Storage accounts for definitions, dictionaries, metadata, references, residuals, and decoder dependencies. Each scorecard receives an evidence-backed status. Phase 1 proceeds only with a written decision.

A storage loss is not hidden or relabelled as a win; the decision should state whether a distinct visual/interaction benefit justifies continuation.
