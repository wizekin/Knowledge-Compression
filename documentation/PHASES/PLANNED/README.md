# Planned Phases After Phase 0.3R

**Status:** design only. None of these phases has been implemented or activated.

These packets finish the miniature Phase 0 foundation before the main Phase 1–7 programme. Their order follows the active roadmap's immediate actions: schema, source snapshots, mathematical paths, complete-cost pattern reuse, independent conformance, and integrated review.

| Phase | Title | Dependencies | Completion evidence |
|---|---|---|---|
| [0.3S](PHASE-0.3S-CANONICAL-SCHEMA.md) | Canonical capsule schema candidate | Phase 0/0.2 | Versioned schema, validator, fixtures, tests |
| [0.3T](PHASE-0.3T-SOURCE-PROVENANCE.md) | Source snapshot and locator provenance | 0.3S | Recomputable snapshot manifests and evidence locators |
| [0.3U](PHASE-0.3U-MATHEMATICAL-PATHS.md) | Mathematical pattern/path prototype | 0.3S, 0.3O, 0.3P, 0.3R | Grammar, encoder, independent decoder, exact fixtures, cost report |
| [0.3V](PHASE-0.3V-PATTERN-REUSE.md) | Pattern reuse and MDL/bit-cost benchmark | 0.3S, 0.3T, 0.3U | Frozen corpus and fully accounted comparison |
| [0.3W](PHASE-0.3W-DECODER-CONFORMANCE.md) | Independent decoder and cross-representation conformance | 0.3S–0.3V | Conformance vectors, corruption tests, exact equality report |
| [0.3X](PHASE-0.3X-PHASE0-EXIT.md) | Integrated Phase 0 exit review | 0.3S–0.3W | Evidence-backed Phase 0 decision and Phase 1 go/no-go |

## Dependency and branching diagram

```mermaid
flowchart TD
  S["0.3S: schema"] --> T["0.3T: provenance"]
  T --> U["0.3U: paths"]
  O["0.3O: visual specification"] --> U
  P["0.3P: synthetic PBM"] --> U
  R["0.3R: capped Hough candidates"] --> U
  Q["0.3Q: optional diagnostics"] -.-> U
  U --> V["0.3V: pattern reuse"]
  V --> W["0.3W: decoder conformance"]
  S --> W
  T --> W
  W --> X["0.3X: Phase 0 gate"]
  V --> X
  X --> M["Main Phase 1"]
```

The source-schema/provenance branch and the visual-geometry branch converge at U. Phase 0.3Q is optional diagnostic input only. R's configured peak cap was reached, so no completeness claim is permitted.

## Activation policy

Create a phase folder only when its implementation begins. It must contain source, tests, documentation, and declared inputs before its `phase.json` is committed. The manifest is committed last to prevent automation running against an incomplete folder.

A planned document does not imply a test count, accuracy, compression ratio, natural-image capability, or generated output. These claims require an executed phase and inspected results.

## Main programme after Phase 0

After 0.3X records the Phase 0 decision, proceed through the main roadmap:
- **Phase 1:** architecture and canonical knowledge model.
- **Phase 2:** source identity and provenance.
- **Phase 3:** deterministic knowledge acquisition.
- **Phase 4:** automatic pattern discovery and reuse.
- **Phase 5:** mathematical visual language and PBM representation.
- **Phase 6:** Knowledge Forest/natural-image integration, conditional on measured value.
- **Phase 7:** Unique Number Formula codec and independent decoder.

See the [full roadmap](../../ROADMAP.md).
