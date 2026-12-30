# Phase 0 Closure Archive and Next Main Phase

**Latest completed visual-analysis stage:** Phase 0.3R.  
**Last completed packet:** Main Phase 5 — Mathematical visual language and PBM representation (GitHub Actions run 71 passed; 11/11 tests; exact independent decoding of two synthetic capsules).  
**Previous packet:** Main Phase 2 — Source identity and field-level provenance (run 57 passed; 14/14 tests; one synthetic snapshot and six field links).  
**Next implementation:** Main Phase 6 is conditional, not authorized: a named task must demonstrate that natural-image/Knowledge Forest navigation adds value over simpler alternatives. 0.3U-G and E001 remain optional.  
**Status:** Phase 0.3S, 0.3T, 0.3V-K, 0.3W and 0.3X are complete for their bounded scopes. Main Phases 1–5 are complete for their declared bounded scopes. Phase 4 found only one within-fixture held-out recurrence and no storage win. Phase 5 established reversible PBM transport for canonical records, but PBM was larger than JSON and XZ; visual usefulness and natural-image semantics remain unmeasured.

## Archived Phase 0 sequence

| Order | Work | Dependency | Reason |
|---|---|---|---|
| 0.3S | Minimal canonical capsule schema + early parser/conformance vectors | Phase 0/0.2 records | Establishes the versioned contract for knowledge patterns; complete for bounded scope, 29/29 CI tests passed |
| E001 | Optional automatic template-induction preflight (not a new Phase ID) | Frozen corpora and baseline manifest | Independent text-only test; not a knowledge-schema dependency |
| 0.3T | Source snapshots and locator provenance | 0.3S | Complete for excerpt-bundle scope; 19/19 CI tests passed; publisher document bytes remain unavailable |
| 0.3V-K | Knowledge-pattern reuse benchmark | 0.3S, 0.3T | Complete claim-level probe: 10/10 tests; exact recovery; 0/13 held-out reuse; full codec 15,015 B versus raw 11,076 B, XZ 1,388 B, Zstandard 1,336 B and Re-Pair 5,034 B. Full subgraph/registry reuse remains untested. |
| 0.3U-G | Optional geometry/path experiment | 0.3O/0.3P source-known geometry; 0.3R as hypotheses only | Tests mathematical geometry encoding only if justified |
| 0.3W | Independent decoder and cross-representation conformance | 0.3S, 0.3T, 0.3V-K, frozen 0.3O/0.3P vectors | Complete: 26/26 tests; canonical capsules, provenance, 13 pattern records, 28 geometry primitives and PBM P4/sidecar verified; Python-only independent implementation |
| 0.3X | Integrated Phase 0 decision | S, T, V-K, W; U-G only if run | Separate go/no-go decisions by research track |

## Dependency graph

```mermaid
flowchart TD
  S["0.3S: schema + early parser"]
  S --> T["0.3T: source snapshots"]
  E["E001: optional text-pattern experiment"]
  S --> V["0.3V-K: knowledge pattern benchmark"]
  T --> V
  O["0.3O: source-known visual specification"] -. "optional" .-> U["0.3U-G: geometry/path experiment"]
  P["0.3P: synthetic PBM"] -. "optional carrier fixture" .-> U
  R["0.3R: capped pixel hypotheses"] -. "optional residuals only" .-> U
  S --> W["0.3W: independent decoder"]
  T --> W
  V --> W
  U -. "only if selected" .-> W
  W --> X["0.3X: Phase 0 exit gate — complete"]
  V --> X
  X --> M["Main Phase 1: canonical model"]
  M --> M2["Main Phase 2: source identity + provenance — complete"]
  M2 --> M3["Main Phase 3: deterministic acquisition — complete"]
  M3 --> M4["Main Phase 4: automatic pattern discovery — complete"]
  M4 --> M5["Main Phase 5: visual language + PBM carrier — complete"]
  M5 -. "conditional; requires a named task and measured usefulness" .-> M6["Main Phase 6: Knowledge Forest / natural images"]
```

E001 is independent of the S/T/V-K critical path and is not a prerequisite. It tests exact text reconstruction from surface-pattern reuse; V-K tests canonical knowledge-record reuse. A positive result in one does not imply a positive result in the other.

## Phase 0 exit decision

The integrated gate is implemented in [Phase 0.3X](../../../Phase_0_3X/README.md). It re-runs S/T/V-K/W tests and runners and reports the five scorecards independently. Phase 1 is authorised only as knowledge-architecture specification with deterministic source-field fidelity contracts. Compression and natural-image work remain gated by positive evidence.

## Activation policy

Use frozen inputs, checksums, train/held-out splits, executable tests, declared baselines, and complete cost accounting. Phase 0.3T is complete for the available excerpt bundles; it does not provide complete publisher-page/PDF snapshots. A planned page does not imply a test count, result, or compression ratio. Do not add `phase.json` until implementation, tests, and documentation are ready.

## Constraints

- No human annotation, adjudication, manual correction loop, LLM, embedding, or neural model is part of the active plan.
- Machine-readable structured sources may provide deterministic field-level checks. This is not general prose understanding or source-truth validation.
- 0.3Q/0.3R are frozen diagnostics, not prerequisites for V-K.
- A repeated pattern is not automatically semantic equivalence or a storage saving.

See [the roadmap](../../ROADMAP.md) and [review alignment](../../REVIEW-ALIGNMENT.md).
