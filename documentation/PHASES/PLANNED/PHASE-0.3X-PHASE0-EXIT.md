# Phase 0.3X — Integrated Phase 0 Decision Gate

**Status:** planned; not implemented.  
**Dependencies:** 0.3S, 0.3T, 0.3V-K, and 0.3W. U-G is included only if it was selected and executed.

## Objective

Run the miniature source-grounded knowledge system from frozen inputs and make separate, evidence-based continuation decisions for representation, pattern reuse, storage compression, and visual research.

## Required checks

- Canonical schema validation and migration integrity.
- Source snapshot, digest scope, locator, and evidence-span verification.
- Fixed query functions that resolve answers from decoded data and compare actual values—not hard-coded record IDs.
- Text-template and knowledge-pattern experiments with held-out splits and complete model/resource cost.
- Independent numeric/pattern decoding and PBM P4 extraction.
- Reproducibility from frozen inputs and manifests.
- Explicit unresolved/unsupported records, residual rates, and resource usage.

## Separate scorecards

| Dimension | Exit question |
|---|---|
| Knowledge-field fidelity | Do selected machine-readable source fields map to and survive in the canonical records under the declared mapping? |
| Exact decoding | Does an independent decoder reconstruct the encoded text or canonical object exactly? |
| Automatic reuse efficiency | Does model growth amortize, held-out residual rate fall, or marginal cost per new record decrease? |
| Storage efficiency | Does the complete representation beat the best applicable baseline after shared costs are counted? |
| Visual usefulness | Has a defined task shown a measured advantage over simpler graph/ID/synthetic alternatives? |

No human annotation, adjudication, manual correction, or LLM score is required or permitted as a substitute for these automated tests. If a property cannot be verified from a machine-readable source or exact program behavior, mark it not measured.

## Deliverables

Integrated runner and frozen-input manifest; schema/provenance report; query and conformance report; held-out pattern benchmark; full-cost storage report; output hashes; risk register; separate go/no-go decisions.

## Gate policy

- **Knowledge representation may proceed** only if the schema, provenance, and independent decoder gates pass on the declared structured fixtures.
- **A compression claim may proceed** only if complete held-out cost beats the strongest applicable baseline under reproducible runs.
- **Further visual-language work may proceed** only if there are validated patterns worth rendering and a reversible visual decoder.
- **Natural-image/Knowledge Forest work may proceed** only if a specified task and controlled comparison show value over simpler alternatives.
- A failed or unmeasured scorecard remains failed or unmeasured. It is never converted into a pass by success on another scorecard.
