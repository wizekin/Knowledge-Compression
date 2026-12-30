# Knowledge Compression — Authoritative Roadmap and Post-0.3R Plan

**Roadmap basis:** revised seven-phase plan dated 28 December 2026, integrated with repository execution through 0.3R on 30 December 2026.  
**Current gate:** Phase 0 remains open / partial pass.  
**Latest completed implementation stage:** Phase 0.3R.  
**Next planned packets:** 0.3S–0.3X; specified here but not implemented.

## 1. Authority and interpretation

The revised seven-main-phase roadmap in [Phase 0's Roadmap Implementation Review](../Phase_0/Roadmap%20Implementation%20Review.md) supersedes earlier roadmap sequences archived later in that file. This document preserves its programme and adds a current execution overlay.

Main Phases 0–7 define the programme. The 0.3 lettered phases are implementation packets and experiments that extend the miniature Phase 0 foundation; they do not replace or renumber main Phases 1–7.

Phases 0.3O–0.3R are a synthetic visual-analysis branch. 0.3Q and 0.3R are parallel analyses of the 0.3P PBM. Neither demonstrates natural-image semantic understanding. The next packets return to the immediate Phase 0 actions: schema, snapshots/provenance, mathematical path prototypes, full-cost pattern reuse, independent conformance, and an integrated exit review.

## 2. Project definition

The project transforms source-grounded information into linked, reusable, mathematical and visual knowledge structures. A shared decoder should reconstruct the represented knowledge through explicit structures and deterministic rules.

The target architecture combines canonical concepts/entities, typed predicates, claims, contexts and evidence; deterministic mathematics; a PBM P4 data carrier; a separate human-readable visual grammar; reusable graph patterns; optional Knowledge Forest navigation; and independent decoding.

Storage efficiency is important but not the only success criterion. A visual representation may be useful without being smaller. A compact integer code is not automatically meaningful or useful.

## 3. Rules governing every phase

### Reconstruction targets

| Target | Required preservation |
|---|---|
| Exact source text | Original bytes, encoding, spelling, capitalization, punctuation, whitespace, layout |
| Semantic knowledge | Represented concepts/entities, typed roles, claims, qualifiers, contexts, source identity, evidence |
| PBM carrier | Deterministic serialization, pixel-to-byte extraction, canonical decode |
| Human-readable view | Separate inspection view; not the payload unless specified and independently decoded |

Do not call semantic reconstruction byte-exact text recovery. Do not call a decorative graph image the data-bearing PBM.

### Natural photographs are conditional

A branch, curve, landmark, or pixel coordinate has no inherent meaning. A visual path refers to a registered object only through a shared, versioned binding. The full cost of that binding must be counted.

Natural photographs return as a core component only if a controlled experiment shows an advantage over a synthetic canvas, graph navigation, or numerical identifiers for a defined objective.

### Deterministic acquisition is bounded

The core implementation constraint excludes LLMs, neural networks, embeddings, and learned image classifiers. The target is bounded, inspectable acquisition using structured imports, explicit grammars, dictionaries, entity registries, deterministic rules, and ambiguity reporting. Unknown material remains unresolved rather than being assigned invented meaning.

### Reversibility and compactness are separate

Every formula/codec must be tested for:
1. injectivity (distinct inputs do not collide);
2. exact reversibility by an independent decoder;
3. compactness after definitions, dictionaries, registries, schema, references, residuals, and required metadata are counted.

Unique Number Formulas are experimental, not presumed compact. The current numeric serializer is a baseline, not the final codec.

### Component boundaries

Knowledge Compression owns its schemas, rules, tests, reports, and decoders. USG-Workbench and ORE-Neurocomputational are experimental research sources only, not trusted runtime dependencies. DWB literal-text compression is a separate project.

## 4. Canonical Knowledge Capsule

| Record | Role |
|---|---|
| SOURCE | Work, edition, version, manifestation, snapshot, locator |
| CONCEPT / ENTITY | Stable identity independent of written label |
| PREDICATE | Reusable relation with ordered typed roles |
| CLAIM | Predicate instance with role-bound arguments and qualifiers |
| EVIDENCE | Source locator linked to claim with support stance |
| CONTEXT | Bounded grouping without merging claim identities |
| PATTERN | Reusable validated structure with variable slots |
| VISUAL_BINDING | Formal symbol/path mapping that does not replace the canonical object |

Invariants: unique IDs; typed resolving references; ordered predicate roles; explicit negation, uncertainty, modality, units, time, and scope; distinct contradictory claims; explicit unresolved states; deterministic serialization; and independent decoder conformance.

## 5. Current evidence and position

Phase 0 contains 3 sources, 1 context, 37 concepts/entities, 21 predicates, 27 claims, and 11 evidence records. The numeric stream is 13,796 B; the P4 file is 13,807 B including header, with a raster identical to the numeric stream. Independent PBM extraction and capsule decoding reproduced the canonical object; 10 fixed query checks were recorded.

The XZ-9 numeric stream was 5,388 B versus 4,244 B for the equivalent selected text baseline—about 27% larger. Phase 0 therefore remains a partial pass, not a storage win.

Phase 0.2 integrated a fourth source, 13 new claims, one overlap attached to an existing claim, and preserved the prior 27 claims. Its numeric XZ result was 7,360 B versus 5,716 B for the text baseline, also not a storage improvement.

Phases 0.3–0.3N explored proposition identity, bounded extraction, abstention, structural/provenance audits, graph construction, decomposition, and spatial refinement. 0.3O–0.3R created an abstract visual specification, a synthetic PBM, pixel statistics, and Hough line candidates.

| Phase | Evidence | Boundary |
|---|---|---|
| 0.3O | 18/18 tests; 6 locations, 3 directed relations, 6 measurements, 8 qualifiers, 1 incomplete-path callout, 4 context references | Abstract canvas coordinates; no natural-image analysis |
| 0.3P | 21/21 tests; 28 primitives rendered to 2608 × 3214 P4 | Synthetic raster; no semantic graph decoder |
| 0.3Q | 19/19 tests; 29,529 foreground pixels, 18,027 runs, 595 8-connected components | Pixel regions are not semantic objects |
| 0.3R | 11/11 tests; 180 one-degree angle bins; 80 Hough peaks; 79 selected peaks yielded segments | Peak cap reached; candidate inventory truncated |

See [Phase status](../docs/PHASE_STATUS.md) and the [phase index](PHASES/README.md) for full run records and earlier phases.

## 6. Planned packets after Phase 0.3R

These are **design documents only**. No phase directory, manifest, test suite, generated output, or pass result exists for 0.3S–0.3X yet.

### 0.3S — Canonical capsule schema candidate

Formalize SOURCE, CONCEPT/ENTITY, PREDICATE, CLAIM, EVIDENCE, and CONTEXT records; define ID namespaces, ordered typed roles, qualifier states, contradictions, unresolved references, canonical serialization, validation errors, versioning, and migration from the Phase 0/0.2 files.

**Deliverables:** schema specification, machine-readable validation contract, reference validator, valid/invalid fixtures, migration notes, tests.

**Gate:** valid fixtures serialize deterministically; duplicate IDs, unresolved references, wrong role types/counts, dropped qualifiers, and silent contradiction merges fail tests. Structural validity is not factual truth.

### 0.3T — Source snapshot and locator provenance

Separate work, edition, version, manifestation, actual captured snapshot, and locator. Record URL, publisher, dates, media type, encoding, capture scope, and digest scope. Preserve exact evidence text/offsets and source independence notes.

**Deliverables:** source registry, snapshot manifest, locator model, frozen sample bytes or explicitly bounded excerpt bundles, provenance validator, reproducibility tests.

**Gate:** each digest recomputes from its declared bytes; each evidence span resolves to the declared snapshot and locator; excerpt hashes are never described as whole-document hashes.

### 0.3U — Mathematical pattern/path representation prototype

Build a narrow, versioned grammar for selected visual/graph primitives and paths. Compare absolute coordinates, delta/path descriptions, and direct-PBM baseline. Keep source-model geometry distinct from pixel-derived Hough candidates; account for the 0.3R cap.

**Deliverables:** grammar, encoder, independent decoder, synthetic fixtures, exact round-trip tests, cost comparison.

**Gate:** exact supported-structure recovery, collision checks, explicit residuals for unsupported cases, and complete cost including grammar, tables, references, versioning, and residuals. This is not a natural-image semantic decoding test.

### 0.3V — Pattern reuse and minimum-description-cost benchmark

Create controlled corpora with growing repetition. Compare independent instances with shared pattern definitions plus references/instances. Include near-matches that vary in role order, negation, uncertainty, units, scope, evidence, and contradictions.

**Deliverables:** frozen corpus, deterministic runner, complete cost tables, pattern promotion/rejection report.

**Gate:** savings survive inclusion of schema, dictionary, IDs, references, qualifiers, provenance, residuals, and decoder resources. A pattern that repeats but costs more is not promoted as a compression mechanism.

### 0.3W — Independent decoder and cross-representation conformance

Implement a decoder with independent parsing/validation logic. Verify canonical equality, PBM dimensions/stride/padding and byte extraction, path grammar recovery, invalid-reference handling, version mismatch, corruption, and preservation of all qualifiers.

**Deliverables:** decoder package, conformance vectors, positive/negative corpus, exact equality report, run record.

**Gate:** valid fixtures recover exactly; invalid fixtures fail closed with specific errors; repeated runs are deterministic. Exact recovery is not source-truth verification or proof of compression.

### 0.3X — Integrated Phase 0 exit review

Run the miniature system from frozen inputs. Verify schema, source provenance, evidence spans, fixed queries, numeric/PBM round-trips, path representation, and complete storage cost. Report unresolved records, review burden, and the four independent success dimensions.

**Deliverables:** integrated run package, integrity report, query report, storage comparison, risk register, and Phase 1 go/no-go recommendation.

**Gate:** mandatory structural, provenance, query, and carrier conditions are reproducible; storage is fully accounted; fidelity, learning efficiency, visual usefulness, and storage efficiency each receive pass/partial/fail/not-measured status. A storage loss must remain visible.

## 7. Planned dependency graph

```mermaid
flowchart TD
  S["0.3S: schema"] --> T["0.3T: source snapshots"]
  T --> U["0.3U: mathematical paths"]
  O["0.3O: visual specification"] --> U
  P["0.3P: synthetic PBM"] --> U
  R["0.3R: capped Hough candidates"] --> U
  Q["0.3Q: optional pixel diagnostics"] -.-> U
  U --> V["0.3V: pattern reuse"]
  V --> W["0.3W: independent decoder"]
  S --> W
  T --> W
  W --> X["0.3X: Phase 0 exit"]
  V --> X
  X --> P1["Main Phase 1"]
```

The schema/provenance path and visual-geometry path converge at U. Q is diagnostic only. Do not extend feature detection without a defined representation question.

## 8. Main roadmap after the Phase 0 gate

### Phase 1 — Architecture and canonical knowledge model
Formalize the full model, IDs, versioning, role typing, qualifiers, contexts, evidence stances, serialization, validation, error behaviour, and fixtures. **Deliverable:** versioned Knowledge-Capsule specification, validation schema, reference model, and independent round-trip fixtures.

### Phase 2 — Source identity and provenance
Define work, edition, version, manifestation, snapshot/content hash, and locator. Preserve capture/publication dates, URLs, precise page/section/paragraph/table/timestamp locators, evidence excerpts, and source-independence notes. **Deliverable:** every claim traces to a versioned source and precise location.

### Phase 3 — Deterministic knowledge acquisition
Use structured imports, deterministic phrase/entity recognition, restricted grammars, relation rules, number/unit/date handling, ambiguity reporting, and unresolved-input retention. **Deliverable:** inspectable canonical records from restricted inputs without LLMs, embeddings, or neural classifiers.

### Phase 4 — Automatic pattern discovery and reusable knowledge structures
Detect repeated claim shapes, graph motifs, and context combinations; define variable slots and role constraints; measure reuse including shared resources and residuals. **Deliverable:** deterministic pattern discovery that preserves qualifiers, source distinctions, and contradictions.

### Phase 5 — Mathematical visual language and PBM representation
Define visual grammar for concepts, relations, attributes, context, negation, uncertainty, values, nesting, and patterns. Specify symbols, dimensions, ordering, references, bit polarity, P4 header rules, and versioning. **Deliverable:** versioned PBM P4 data format with independent decoder plus a separate mathematical visual language.

### Phase 6 — Knowledge Forest and natural-image integration (conditional)
Build navigation from knowledge-derived landmarks and typed links. Compare photographs, synthetic canvases, random-noise address spaces, and ordinary IDs on the same task. **Deliverable:** retain natural-image features only if they measurably improve a defined objective.

### Phase 7 — Unique Number Formula codec and independent decoder
Test injectivity, exact recovery, integer growth, version compatibility, dictionaries, residuals, and full cost against conventional compression and compressed text. **Deliverable:** independent encoder/decoder and complete fidelity/storage evaluation.

## 9. Stop/go rules

- Do not start the main Phase 1 implementation before 0.3X records the Phase 0 decision.
- Do not promote mathematical paths based on appearance; require exact recovery and full-cost comparison.
- Do not expand natural-image decoding before symbolic visual grammar and controlled geometry tests are reproducible.
- Repetition does not establish semantic validity.
- A compression claim must count all required shared resources.
- Tests, folders, and successful execution are necessary evidence, not sufficient evidence of phase completion.
