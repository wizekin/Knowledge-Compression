# Knowledge Compression — Authoritative Roadmap

**Revision:** updated after Main Phase 2 CI, 30 December 2026.  
**Current implementation stage:** Main Phase 2 complete for its declared source-identity and field-provenance conformance scope; GitHub Actions run 57 passed 14/14 tests and the runner.  
**Current research status:** source identity and field-level provenance are represented by a separate versioned sidecar; no reproducible compression advantage or natural-image knowledge decoding has been demonstrated.  
**Next action:** Main Phase 3 — Deterministic knowledge acquisition. Phase 0.3U-G and E001 remain optional; neither is a prerequisite.

## 1. Authority and scope

This is the sole active roadmap. The opening seven-phase roadmap in [the historical Phase 0 review](../Phase_0/Roadmap%20Implementation%20Review.md) is the source of the original programme, but that large file is a research-history archive, not a second active roadmap. The current plan and its dependency order are maintained here.

Main Phases 0–7 define the programme. The lettered 0.3 stages are bounded implementation packets and experiments used to close the miniature Phase 0 foundation; they do not replace or renumber main Phases 1–7.

The Library review has several competing recommendations. This roadmap retains S–X, places the minimal canonical contract (S) before provenance (T) and knowledge-pattern measurement (V-K), keeps E001 as an optional independent text experiment, and makes U conditional. The order stabilises the knowledge representation before benchmarking its reuse.

## 2. Project objective

Transform source-grounded information into linked, reusable, mathematical knowledge structures that can be serialized and independently reconstructed. Pattern discovery is the central research hypothesis: repeated structure should be learned from data, represented once where beneficial, and instantiated without losing the exact information required by the chosen reconstruction target.

The long-term programme may combine:
- canonical concepts/entities, typed predicates, claims, contexts, evidence and reusable patterns;
- deterministic or unsupervised discovery of recurring structures;
- mathematical and numerical representations;
- a PBM P4 data carrier;
- a separate visual language for learned patterns;
- optional spatial/forest navigation;
- independent decoding and fair cost measurement.

The project must keep three claims separate:
1. exact reconstruction of the input text or structured source;
2. preservation of the selected canonical knowledge fields;
3. compression or visual-usefulness advantage over defined baselines.

A pass on one does not establish the others.

## 3. Current evidence and boundaries

The repository contains:
- an initially curated source-linked capsule and a separate numeric encoder/decoder;
- a PBM P4 carrier that maps the serialized numeric bytes to pixels and back;
- incremental source integration and bounded proposition/extraction experiments;
- graph, decomposition, and spatial-model artifacts;
- an abstract visual specification and synthetic PBM raster;
- pixel-only statistics and Hough line candidates derived from that synthetic raster.

The first two storage comparisons did not show a win: Phase 0's recorded XZ numeric stream was 5,388 B versus 4,244 B for its committed text baseline; Phase 0.2 was 7,360 B versus 5,716 B. The later Library review reports a lean shared-registry comparison with a possible marginal saving, but its supporting files and measurement command are not available in the repository. Treat it as an unverified hypothesis pending reproduction.

The repository has **not** yet demonstrated:
- broad automatic reusable pattern learning on independent held-out domains (0.3V-K tested only 13 new claims from the same cumulative project corpus; none reused a learned pattern);
- a complete pattern model whose full cost beats fair baselines;
- general automatic extraction of knowledge from arbitrary prose;
- a versioned canonical schema shared by all phases;
- a complete reproducible registry of full publisher-document snapshots (not yet available; current 0.3T captures only excerpt bundles);
- cross-language interoperability or interoperability across an independently maintained implementation (0.3W is an independent Python implementation, not a second-language implementation);
- semantic decoding of natural photographs;
- a natural-image knowledge encoding or storage advantage.

Phase 0.3O–0.3R are frozen as a synthetic visual-analysis branch. Q and R are parallel analyses of the P raster; R's peak-cap accounting needs correction before its candidate list can be used as a completeness claim.

## 4. Four scorecards

| Scorecard | Operational measurement | Not sufficient |
|---|---|---|
| Knowledge-field fidelity | Deterministic comparison of fields transformed from a machine-readable source with the source's defined fields | Serializer round-trip alone |
| Exact decoding | Byte-for-byte reconstruction for text experiments; canonical-object equality for structured records | Correct interpretation of the source |
| Automatic reuse efficiency | Held-out template coverage, residual rate, model growth, marginal bits per new record, and amortized full cost | Counting repeated phrases or reporting payload-only savings |
| Storage efficiency | Complete cost against equivalent information under declared XZ, Zstandard, and grammar-compressor baselines | A short payload that omits its dictionary/schema/model |
| Visual usefulness | A separately defined task and measured advantage over IDs, graph navigation, and synthetic alternatives | Producing a diagram or detecting geometric lines |

Visual usefulness remains a separate research outcome; it is not used to excuse a storage loss. The project may add an overall interpretation, but must not collapse these scorecards into one success number.

## 5. Optional E001 — automatic text-pattern induction experiment

**Position:** optional independent experiment; not on the critical path to S, T, or V-K.  
**Status:** planned; the Library `templates.py` remains a baseline prototype, not an accepted compressor.  
**Does not create a new Phase 0.3 letter or replace the Knowledge Capsule roadmap.**

### Research question

Can a deterministic, data-driven pattern learner discover reusable line/record structure from a training corpus and reduce the complete cost of unseen inputs while reconstructing those inputs exactly?

### Required implementation

- Preserve the existing same-token-count `templates.py` algorithm as the baseline.
- Add a variable-length slot method so a slot can represent a multiword span or variable token sequence.
- Include a grammar-induction alternative for nested/repeated structures; do not assume a custom template learner is superior to general grammar compression.
- Keep exact repeated-line dictionary reuse separate from genuinely generalized pattern reuse.
- Preserve all unmatched records as explicit residuals.
- Use a deterministic decoder with an explicit failure path, not removable assertions.

### Corpus and split

- Freeze at least one repetitive structured-text corpus and one natural-prose corpus.
- Store corpus version/source, license, exact bytes, and SHA-256 in a manifest.
- Use a predeclared train/held-out split. Keep line order or time order where that is part of the data-generating process; do not tune on the held-out portion.
- Report domains separately. A log result is not a prose result.

### Baselines and accounting

Compare equivalent input bytes using:
- XZ with declared settings;
- Zstandard with declared settings;
- a grammar-based baseline such as Re-Pair or Sequitur for pattern/grammar claims;
- the template learner and variable-length variant.

Count the complete cost: learned model/rules, slot values, record IDs, residuals, dictionary, schema, headers, per-corpus references, and any shared resources. Report one-document total, multi-document total, and amortized model cost with the number of model-sharing documents stated. Never estimate held-out XZ as `xz(full) - xz(train)`; encode/test the held-out input with a clearly specified baseline.

### Proposed pass/stop rule

A pass requires exact reconstruction of all supported held-out inputs and a reproducible reduction of at least 5% in **complete held-out cost** versus the strongest applicable baseline on the intended prose corpus, including the learned model. The 5% margin is a proposed practical threshold, not an observed result.

If the method only improves logs, classify it as specialised log-pattern compression. If three materially different deterministic approaches fail to improve the intended prose corpus, preserve the negative result and stop describing that branch as a general natural-text compression route. This does not prove that structured knowledge reuse is impossible; that is tested separately in 0.3V-K.

## 6. Phase 0 closure sequence

### Phase 0.3S — Minimal canonical capsule schema and early conformance parser

**Status:** complete for the defined structural-schema and migration scope; 29/29 CI tests passed (run 33).

**Purpose:** freeze the smallest versioned contract needed by the current Phase 0/0.2 capsules and later pattern experiments.

Define record shapes and namespaces for SOURCE, CONCEPT/ENTITY, PREDICATE, CLAIM, EVIDENCE, and CONTEXT; typed and ordered roles; qualifier/value types; polarity, modality, time, units, uncertainty, contradiction, unresolved/absent/unknown states; deterministic serialization; migration; and stable validation errors.

**Additional early decoder requirement:** provide a small schema parser/validator and positive/negative conformance vectors now. This is an early format reality check, not a replacement for the independent implementation in W.

**Exit:** valid Phase 0/0.2 fixtures validate or have explicit migration records; invalid IDs/references/types/roles/qualifiers fail closed; canonical serialization is deterministic.

### Phase 0.3T — Snapshot and locator provenance

**Status:** complete for the defined excerpt-bundle provenance scope; 19/19 CI tests passed (run 39).

Separate source work, edition, version, manifestation, captured bytes, excerpt bundle, evidence span, and locator. Hash only the bytes actually included in the declared digest scope. Distinguish whole-document, snapshot, excerpt-bundle, evidence-span, and canonical-record hashes. The implementation adds a sidecar and preserves the 0.3S wire format. Available captured excerpts and capsule paraphrases are stored separately; publisher line/page locators remain explicitly external and unresolved against local excerpt snapshots.

**Exit:** exact available excerpt-bundle bytes are stored; hashes recompute; internal byte-range locators resolve to the declared snapshot; source version changes create new snapshot identities. Publisher-document bytes were absent, so complete-document hashes remain uncomputed and publisher line/page locators are not claimed as locally resolved.

### Phase 0.3V-K — Knowledge-pattern reuse benchmark

**Status:** complete for the bounded same-project incremental probe; GitHub Actions run 43 passed 10/10 tests and the runner. Exact recovery passed, but 0/13 held-out claims reused a learned pattern and the full codec was larger than raw, XZ, Zstandard and Re-Pair baselines.

**Move this ahead of geometry.** It depends on S and T, not U.

Implemented scope: a deterministic claim-level template learner trained on the 27 Phase 0 claims and tested against the 13 newly added Phase 0.2 claims. It preserved ordered roles, typed argument/qualifier shapes, units, epistemic state and residual references. This bounded run did not test complete subgraph reuse, shared registries, or multiple independent corpora. The near-match tests covered role order, polarity, units and malformed decoder references. Comparisons included raw canonical claim JSON, XZ, Zstandard and a Re-Pair lexical-token grammar baseline, with model/payload/framing/container costs.

**Exit:** reproducible totals and exact object recovery were achieved for the tested subset. No pattern was promoted as a compression mechanism: held-out coverage was 0/13 and the complete codec cost 15,015 B versus 11,076 B raw, 1,388 B XZ, 1,336 B Zstandard and 5,034 B Re-Pair. This negative result is limited to one small, single-topic incremental corpus; it does not establish that reusable knowledge structures cannot compress other datasets.

### Phase 0.3U-G — Conditional mathematical geometry/path experiment

This is an optional geometry workstream, not a prerequisite for V-K.

If there is a concrete need to encode graph or visual geometry, define a narrow, versioned grammar for points, line segments, directed edges, and paths. Authoritative fixtures must come from source-known Phase 0.3O geometry. Pixel-derived Hough lines remain hypotheses/residuals. The Phase 0.3R cap semantics must be corrected before any completeness-dependent use. Reversible values must use exact integer/rational coordinates or residuals, not two-decimal rounded endpoints.

**Exit:** exact decode, collision tests, explicit residuals, and full grammar/metadata cost. No natural-image semantic claim.

### Phase 0.3W — Independent decoder and cross-representation conformance

**Status:** complete for the bounded frozen-input scope. GitHub Actions run 46 passed 26/26 tests and the runner. The independent Python implementation (no imports from 0.3S/T/V-K/O/P producer modules) validated both canonical capsules; verified 7 excerpt-bundle snapshots, 29 locators, 36 evidence spans and 274 canonical-record hashes; reconstructed all 13 held-out V-K claims exactly; validated 28 abstract geometry primitives; and verified the 2608×3214 PBM P4 raster, 326-byte row stride and sidecar hashes.

The implementation is independent at the code level but not a second-language implementation. PBM pixels are verified against the sidecar; vector semantics are not inferred from pixels. Full publisher documents remain unavailable.

**Exit:** valid frozen vectors reconstruct exactly; invalid versions, references, slots, paths, geometry endpoints/coordinates and corrupted PBM/provenance inputs fail closed with stable error codes. Deterministic checks pass. This is structural conformance, not factual verification or compression evidence.

### Phase 0.3X — Integrated Phase 0 decision

Re-run the source/structured-record fixtures, schema validation, provenance, fixed queries, selected pattern experiments (including E001 only if run), independent decoding, and full cost accounting from frozen inputs.

Report separate evidence-backed statuses for knowledge-field fidelity, exact decoding, automatic reuse efficiency, storage efficiency, and visual usefulness. An unmeasured scorecard remains unmeasured.

**Exit decisions are track-specific:**
- Proceed with main knowledge architecture only after schema, provenance, and independent decoding gates pass.
- Call the representation a compression method only if full-cost held-out measurements beat the declared baselines.
- Proceed with further visual-language work only after a reusable pattern is worth visualising and the visual format has an exact decoder.
- Proceed with natural-image/Knowledge Forest work only after a defined task demonstrates advantage over simpler alternatives.

A negative result is a valid conclusion and must remain visible.

## 7. Main Phases 1–7

The seven main phases remain the high-level programme. The Phase 0 packets above are prototypes and gates, not duplicate full implementations.

1. **Phase 1 — Architecture and canonical knowledge model. COMPLETE for bounded scope.** KC-KNOWLEDGE-CAPSULE 1.0.0, JSON Schema, reference validator, deterministic canonical serialization, conservative 0.3S.1 migration and declared source-field contract are implemented. Run 56: 19/19 tests passed. The seven-field fidelity fixture is synthetic; external-source and Phase 0 claim fidelity remain unestablished.
2. **Phase 2 — Source identity and provenance. COMPLETE FOR BOUNDED SCOPE.** `KC-SOURCE-PROVENANCE` 1.0.0 sidecar; GitHub Actions run 57 passed 14/14 tests and the runner. Work, edition, version, manifestation and capture completeness remain distinct; JSON Pointer field links carry scoped value hashes and explicit missing states. One synthetic structured-record snapshot and six field links verified. The Phase 1 capsule wire format and historical 0.3T.1 format are unchanged. External publisher fidelity is not established.
3. **Phase 3 — Deterministic knowledge acquisition.** Develop bounded structured imports and deterministic surface/relationship extraction. Preserve unknowns rather than inventing fields. Scope claims to the tested input families.
4. **Phase 4 — Automatic pattern discovery and reusable knowledge structures.** Generalise only patterns that pass full-cost and fidelity tests. Measure structural novelty, model growth, residual rate, and amortized cost.
5. **Phase 5 — Mathematical visual language and PBM representation.** Design symbols for accepted canonical types and learned patterns. Keep the visual grammar separate from the PBM bitstream carrier; require an independent decoder.
6. **Phase 6 — Knowledge Forest and natural-image integration (conditional).** Compare natural photos against synthetic canvases, random address spaces, graph navigation, and numeric identifiers on a named task. Do not start without measured usefulness.
7. **Phase 7 — Numerical/entropy codec and independent decoder.** Test injectivity, exact reconstruction, integer growth, field-aware coding, shared dictionaries, residuals, and full cost. A Unique Number Formula or bijection is not presumed compact; retain it only if measured against strong coding baselines.

### Main Phase 2 completion record

GitHub Actions run 57 ([run log](https://github.com/wizekin/Knowledge-Compression/actions/runs/52794141971)) passed 14/14 tests and the Phase 2 runner on Python 3.12. The runner verified one synthetic structured-record snapshot and six field links: five present values (including false, zero and explicit null) plus one absent field explicitly represented as unknown. Snapshot content SHA-256: `f11368148677fcaef34da07c02d4f88cb51a90120d123e23d79e8e27c85fade7`; snapshot identity SHA-256: `150b4f53f70599b8454ad91bd16dd4b0c0744ea37f5ac054649311cc55ba8130`. Actions artifact `Phase_2-52794141971`, ID `18258374963`, 4,087 bytes, ZIP SHA-256 `75a765aff8d77b31c13487ec5c2f6c3b0cf189a61bdf64dfb93ac55352454683`.

Scope limits: one synthetic structured JSON record only; no external publisher source or complete document was captured. The six links validate explicit paths and typed values, not the semantic correctness of the mappings. No compression or visual encoding was measured.

### Main Phase 2 implementation record

Phase 2 adds a versioned `KC-SOURCE-PROVENANCE` 1.0.0 manifest and independent verifier. It separates work, edition, version, manifestation, exact captured snapshot bytes and capture completeness; snapshot content and identity hashes have distinct scopes. Field-level JSON Pointer mappings link source fields to canonical target paths, hash selected source values, and represent missing fields only with explicit states. Duplicate mappings, altered bytes/values, source/snapshot mismatches and unsafe paths fail closed. The local Python 3.13 run passed 14/14 tests and the runner verified one synthetic structured-record snapshot with six field links (five present values plus one explicitly unknown field). GitHub Actions verification is pending. No external publisher source was captured; the fixture does not establish source truth or semantic correctness, and no compression or visual encoding was measured.

### Main Phase 1 completion record

Phase 1 establishes a carrier-independent canonical model with nine collections: SOURCE, ENTITY, PREDICATE, CLAIM, EVIDENCE, EXCERPT, CONTEXT, PATTERN and VISUAL_BINDING. It migrates both frozen 0.3S.1 capsules without changing the existing seven record collections, payloads or IDs. A deterministic JSON Pointer contract compares seven declared fields in a synthetic machine-readable fixture; all seven passed. This validates the comparison mechanism, not source truth or fidelity of the manually curated Phase 0 capsules. PATTERN and VISUAL_BINDING remain optional interfaces, not evidence of pattern learning or a visual codec.

## 8. Frozen branch and component policy

- Phases 0.3O–0.3R remain a closed synthetic diagnostic branch unless U-G has a specific, predeclared geometry question.
- Do not create additional lettered computer-vision phases before the 0.3X gate.
- Knowledge Compression owns its own runtime and formats. USG-Workbench and ORE-Neurocomputational are research references, not dependencies. DWB is a separate literal-text compression project.
- New reusable primitives should move into one shared package when S or the next phase needs them; do not create an empty abstraction layer in advance.

## 9. Research decision rules

- A template match is evidence of surface reuse, not semantic equivalence.
- A source-to-capsule transformation must be tested against machine-readable reference fields where available; capsule-to-bytes round-trip alone is insufficient.
- Storage claims must compare equivalent information and include shared-model cost.
- Pattern/grammar reuse must be compared with grammar-based compressors, not only a general-purpose compressor.
- A mathematical bijection is not a compression gain unless code lengths improve under the tested distribution.
- Natural images, visual symbols, and forest navigation are optional research branches and must earn their place through separate measurements.
