# Knowledge Compression — Architecture and Data Flow

## Architectural principle

The architecture is knowledge-first and carrier-independent:

1. Acquire source material with explicit provenance.
2. Represent reviewed information as canonical, typed knowledge records.
3. Preserve evidence and unresolved interpretations.
4. Discover repeated structures without merging distinct meanings.
5. Select a representation or carrier for a stated task.
6. Decode independently and compare the recovered canonical object with the original.
7. Measure fidelity, usability, and storage separately.

A visual position, pixel pattern, integer identifier, or path is not a source of meaning without a shared, versioned rule that defines the binding.

## Canonical Knowledge Capsule

| Record | Responsibility | Invariant |
|---|---|---|
| SOURCE | Work, edition, version, manifestation, snapshot, locator | Title/URL alone is not snapshot identity |
| ENTITY (concept or particular thing) | Stable identity for an abstract concept or particular thing | Identity is independent of label |
| PREDICATE | Reusable relation with ordered, typed roles | Role reversal may change meaning |
| CLAIM | Predicate instance with role-bound arguments and qualifiers | Claim is not evidence |
| EVIDENCE | Source locator linked to claim with a support stance | Excerpt hash is not automatically a full-document hash |
| CONTEXT | Bounded grouping of claims and sources | Membership does not merge claims |
| PATTERN | Proposed or validated recurring structure with variable slots | Validation requires exact reconstruction, held-out testing and complete-cost measurement |
| VISUAL_BINDING | Mapping from canonical object/pattern to symbol or path | Binding never replaces the canonical object |

Main Phase 1 defines KC-KNOWLEDGE-CAPSULE 1.0.0, a versioned JSON Schema and a standard-library reference validator. It preserves the seven 0.3S record collections and adds optional PATTERN and VISUAL_BINDING collections. The migration is conservative; it does not infer semantics absent from the legacy records. The schema and validator establish structural conformance, not source truth.

## Source identity and provenance — Main Phase 2

Main Phase 2 defines a separate `KC-SOURCE-PROVENANCE` 1.0.0 manifest; it does not change the Phase 1 canonical capsule wire format or historical 0.3T.1 sidecar. Work, edition, version and manifestation are separate declared identity dimensions. A snapshot binds canonical identity metadata to the exact captured bytes using an identity digest; a separate content digest covers only those bytes. Capture completeness is explicit (`complete_document`, `partial_excerpt_bundle`, `structured_record`, or `unknown`) and hashes never imply completeness or authenticity.

Field-level provenance maps an exact source JSON Pointer to a canonical target JSON Pointer. Each present source value receives a canonical-value digest and typed expected value. Missing fields require an explicit non-present state. The verifier checks snapshot bytes, identity, field hashes, source-to-snapshot association and (when supplied) the canonical projection. These are deterministic provenance checks, not automatic semantic extraction or proof that the mapping is conceptually correct. The current conformance fixture is synthetic and does not validate external publisher data.

## Deterministic acquisition — Main Phase 3

Main Phase 3 implements two separate bounded acquisition paths, both emitting KC-KNOWLEDGE-CAPSULE 1.0.0:

- **Structured JSON import:** strict, declarative import of source-defined entities, predicate definitions, ordered roles, relation arguments and typed qualifiers. Unknown/missing relation fields, unresolved entity/predicate IDs, role-set mismatches, duplicate JSON keys and binary floats fail closed. Every relation row is linked to a JSON Pointer and verified against the exact source snapshot.
- **Literal surface-rule extraction:** exact case-sensitive templates with two declared entity slots and a literal connector. Only exactly one matching rule emits a claim. Unmatched and ambiguous lines remain residuals; no fuzzy matching, entity invention, general NLP or inferred relation is performed. Each claim has a UTF-8 byte-range excerpt locator verified against the exact snapshot.

Both paths create SOURCE, ENTITY, PREDICATE, CLAIM, EVIDENCE, EXCERPT and CONTEXT records. Evidence stance is `mentions`, not proof of truth. Phase 3 initially leaves PATTERN and VISUAL_BINDING empty. The checked-in fixtures are synthetic; tests establish deterministic mapping and structural/provenance conformance, not semantic correctness or external-source fidelity. GitHub Actions run 65 passed 29/29 tests. No compression or visual encoding was measured.

## Lexical-semantic capability and processing layers

The LS subsystem is an optional upstream capability layer around the deterministic Phase 3 acquisition paths. It does not change the canonical Knowledge Capsule schema and does not automatically promote a lexical decision into a CLAIM.

### Lexical resource — LS-1 and LS-1.1

LS-1 imports the pinned Open English WordNet 2026 WNDB release into SQLite. It provides normalized lookup, validated lemma candidates, possible lexical POS, all recorded senses, sense-bound members, definitions and typed relation pointers. LS-1.1 independently recounts WNDB source records and checks the SQLite import, then exposes an optional Phase 3 sidecar with token candidates and exact character/UTF-8 byte offsets.

The WNDB-to-SQLite audit verifies import integrity for the audited measures. It does not reconcile publisher cross-format totals: observed counts remain 680 words and 10,825 relations below the publisher-reported figures. Zero dangling relation targets does not establish complete publisher coverage.

### Context and role hypotheses — LS-1.2 and LS-1.3

- **LS-1.2** ranks candidate senses using unique normalized overlap between sentence context and each sense's definition/member signature. It selects only with nonzero evidence and a strict one-point lead; otherwise it abstains. Scores are counts, not probabilities.
- **LS-1.3** proposes shallow subject, predicate, object, prepositional-object, noun-modifier and simple copular-complement roles from lexical POS candidates and local word order. It weights context overlap by these hypotheses. These rules are not a dependency parser and do not robustly handle complex syntax, passive voice, coordination or long-distance dependencies.

Both are diagnostic sidecars. They do not establish sentence truth, infer complete predicate semantics, resolve coreference or directly create canonical claims.

### Frozen intrinsic WSD evaluation — LS-1.4 through LS-1.6

LS-1.4 builds a frozen 800-instance benchmark from OEWN's own gloss examples and example-to-synset attachments. Quoted example spans are removed from candidate glosses to prevent direct text leakage. Labels remain inherited weak labels from the same lexical resource, so this is intrinsic evaluation rather than independent external validation.

LS-1.5 adds candidate-contrastive weighting: terms shared by all candidates contribute zero; candidate-discriminative terms contribute more. LS-1.6 adds direct typed OEWN relation-neighbour terms at a fixed 0.5 multiplier, with candidate discrimination and unchanged LS-1.5 thresholds. Relation links are lexical-network associations, not contextual entailments.

On the 400 polysemous cases, LS-1.5 selected 35 (18 correct) and LS-1.6 selected 34 (20 correct). Selective accuracy was 51.43% and 58.82%, respectively, at 8.75% and 8.50% coverage. The observed difference is descriptive: confidence intervals overlap, no paired significance test was run, and coverage remains very low. The benchmark was reused across phases, so these results do not demonstrate untouched-test generalization.

### Diversified evaluation foundation — LS-EVAL-1

LS-EVAL-1 adds document-level seeded development/validation/held-out splits, stratified sampling, provenance and license metadata, duplicate/leakage audits, source/domain/ambiguity/length breakdowns, Wilson intervals, a deterministic random-candidate baseline and paired McNemar comparison.

Its first external capture is English Wikipedia article revisions with internal-link destinations. The frozen benchmark has 2,897 examples from 26 revision-pinned pages, 447 ambiguous candidate sets, 204 held-out examples and 10 domains. These weak link labels define **entity disambiguation**, not WordNet WSD. No LS model has yet been evaluated on this benchmark; it cannot be used to directly re-score LS-1.2–LS-1.6. The registered Wikidata track is not yet implemented.

### Capability boundary and next gate

The lexical-semantic track prioritizes interpretation and knowledge representation before further carrier optimization. Human annotation/adjudication, LLM labels, embeddings and neural extractors are not required. Machine labels must retain their source and limitations.

Before LS-1.7, obtain an independent licensed WSD-compatible source, build a provenance-preserving adapter, freeze source-separated splits, and compare existing systems without tuning on held-out data. If no suitable corpus is available, do not claim cross-source generalization.

The PBM/natural-image carrier remains downstream. No LS phase demonstrates semantic decoding of natural photographs, visual usefulness, or a compression advantage. See the [consolidated LS track](LEXICAL-SEMANTIC-TRACK.md) for phase links and detailed results.

## Automatic structural pattern discovery — Main Phase 4

Main Phase 4 learns deterministic canonical claim skeletons separately for the two Phase 3 acquisition tracks. Claim/entity IDs and evidence/context/source-relation references are slots; predicate identity, ordered roles, qualifier structure and values, polarity and modality remain invariant. A skeleton must occur at least twice in training before it is learned. Unseen structures remain explicit residuals. The split is predeclared by claim ID, and held-out claims do not contribute to model construction.

The decoder reconstructs complete canonical claim objects and compares canonical bytes; it verifies SHA-256 digests for the shared model and each instance's slot map before reconstruction. Proposed patterns are emitted in the Phase 1 `PATTERN` collection as `proposed`; they are not promoted to `validated` when the complete representation loses to storage baselines. Run 69 passed 22/22 tests. On the synthetic text fixture, 1/1 held-out claim reused a pattern, but complete codec cost was 1,338 B versus 557 B raw and 360 B XZ. On the synthetic structured fixture, reuse was 0/1 and cost was 911 B versus 589 B raw and 388 B XZ. Zstandard was unavailable in the runner; the included byte-pair grammar is Re-Pair-style, not reference Re-Pair. This is structural recurrence within two tiny fixtures, not semantic generalization or a compression result.

The pattern skeleton could later map to a mathematical visual symbol while slots retain entity and evidence bindings. No visual grammar, PBM encoding, image decoding or visual-usefulness task is implemented in Phase 4.

## Canonical invariants

- IDs are unique within declared namespaces and versions.
- Every reference resolves to the expected record type.
- Predicate roles are ordered, typed, and validated.
- Negation, uncertainty, contradiction, modality, time, units, and scope remain explicit.
- Claims and evidence remain separate.
- Ambiguous references, incomplete relationships, and unresolved units remain reviewable.
- Serialization is deterministic and versioned (KC-KNOWLEDGE-CAPSULE 1.0.0).
- Decoder output is compared with canonical input, not only encoder intermediates.

## Transformation pipeline

```mermaid
flowchart LR
  A["Source bytes / structured input"] --> B["Snapshot and locator provenance"]
  B --> C["Bounded acquisition and review"]
  C --> D["Canonical Knowledge Capsule"]
  D --> E["Pattern discovery and reuse"]
  D --> F["Numerical serialization"]
  D --> G["Mathematical visual grammar"]
  E --> F
  E --> G
  F --> H["PBM P4 data carrier"]
  G --> I["Separate visual rendering"]
  H --> J["Pixel-to-byte extraction"]
  J --> K["Independent canonical decoder"]
  K --> L["Canonical fidelity comparison"]
  I --> M["Visual usefulness evaluation"]
```

The carrier and visualization branches are separate. A direct PBM P4 bitstream can preserve serialized bytes exactly; that does not make a graph preview or natural photograph a lossless encoding.

## PBM P4 data carrier

The initial carrier maps one serialized data bit to one raster pixel, with the documented polarity: 1 is black and 0 is white. The P4 header declares dimensions; an independent reader validates dimensions, row stride, padding, and payload length before extracting the byte stream for canonical decoding.

This direct one-pixel-per-bit layout is a binary carrier, not semantic compression. Header overhead must be counted. A preview image is not a substitute for the data-bearing PBM.

## Visual-analysis branch

- **0.3O:** deterministic abstract 2-D visual specification from the corrected spatial model. Coordinates are canvas positions, not geography.
- **0.3P:** synthetic PBM reference raster and provenance sidecar.
- **0.3Q:** pixel statistics, horizontal runs, 8-connected components, projections, and multiscale occupancy.
- **0.3R:** Hough line candidates from PBM pixels only; the detector does not inspect the sidecar or graph model.

Q and R are sibling analyses of P, not a pipeline in which R consumes Q. R's configured 80-peak cap was reached. Its returned candidates are truncated, and glyph strokes/aligned text edges can contribute votes. Lines are geometric hypotheses, not semantic relations.

## Independent decoding

Tests should cover canonical encode/decode equality, PBM pixel-to-byte extraction, duplicate IDs, unresolved references, role reversal, negative/uncertain/contradictory claims, malformed dimensions, truncated bytes, padding bits, version mismatch, and complete bit-cost accounting.

A passing validator is not factual verification. A passing round-trip proves fidelity to the represented object, not correctness of the source interpretation.

## External research boundaries

USG and ORE are not dependencies. DWB is a separate literal-text codec track. No component inherits validation from another repository.


## Pattern-learning path

The main unresolved mechanism is automatic discovery and reuse of recurring structure. The current `templates.py` Library prototype is a small surface-line experiment, not part of the repository runtime and not a validated codec. Main Phase 1 defines PATTERN as a proposed/validated/rejected record and VISUAL_BINDING as a separate optional mapping; neither implies a successful pattern learner or visual decoder. Its current algorithm only clusters equal token-count lines and encodes single-token wildcard positions. It is retained as the baseline for E001, where variable-length spans, grammar induction, held-out coverage, and full model cost will be compared.

Two experiments must remain separate:

- **Text-pattern induction (E001):** exact line/text reconstruction with a learned reusable model. This tests whether the pattern model generalizes to unseen text and lowers total cost.
- **Knowledge-pattern reuse (0.3V-K):** reuse of typed canonical claims/subgraphs/qualifier structures after schema and source provenance are stable. It must preserve type, role, polarity, units, scope, time, evidence, and contradictions.

A text template that reconstructs a sentence exactly does not establish that it has learned the sentence's meaning. A knowledge pattern that reuses a typed object does not establish that it reduces storage. Each branch has separate acceptance tests.

## Shared implementation package

No shared `kc/` package currently exists. The next phase that needs common primitives should extract only stable, reusable code: canonical JSON, hashing, typed-value validation, P4 parsing, deterministic errors, and input/output manifest handling. Phase scripts remain experiment runners; schema and codec logic must not be copied or imported from unrelated phase folders. Do not build an empty package layer before a real consumer exists.


## Mathematical visual language and PBM carrier — Main Phase 5

Main Phase 5 defines KC-VISUAL-LANGUAGE 1.0.0 as a bounded carrier experiment. Nine distinct 8×8 monochrome glyphs identify the nine canonical capsule collections. A record is represented by its collection glyph, a 4-byte length and its exact canonical JSON bytes. An in-band grammar descriptor and envelope precede the records.

The resulting byte stream is represented as PBM P4 with width 8 and one stream byte per raster row. The PBM height therefore provides the exact raster byte count; no sidecar is needed. A separate decoder implementation (no import from the encoder) reconstructs and validates the capsule.

Run 71 passed 11/11 tests. Both Phase 4 synthetic capsules decoded exactly. Text fixture: PBM 7,849 B vs canonical JSON 6,688 B and XZ 1,716 B. Structured fixture: PBM 4,702 B vs 3,663 B and 1,236 B. This is a reversible raster carrier, not a compression improvement. Glyphs identify record collections, not concept semantics; record bodies remain canonical JSON payload bytes. No natural-image semantic decoding or visual usefulness task was measured.

The Phase 4 candidate pattern remains proposed. Phase 5 adds no VISUAL_BINDING records and does not visually bind an unvalidated pattern. Natural-image integration remains conditional on a separately defined task and evidence of advantage over simpler alternatives.
