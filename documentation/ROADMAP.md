# Knowledge Compression — Authoritative Roadmap

**Revision:** LS-1.16 corrected contextual word-sense evaluation and audit completed (2 January 2027).  
**Current implementation stage:** Main Phases 1–7 remain preserved as bounded artifacts. Phase 7.1 did not establish a storage advantage over the strongest tested baseline. LS-0 completed its baseline audit. LS-1's checksum-pinned Open English WordNet 2026 WNDB import, SQLite lexical index and stable synset-ID alias map passed 15/15 CI fixture tests and a full-resource Actions run. It provides normalization, validated lemma candidates, possible POS, sense enumeration and typed lexical pointers. The synset count matches the publisher's core figure; lexical-entry and relation counts do not, and remain explicitly unreconciled.  
**Current research status:** The current Phase 3 text path uses exact, case-sensitive, explicitly configured full-line patterns with declared entity aliases and two slots. The structured JSON path maps declared fields but does not infer missing meanings. Canonical capsules can represent typed entities, predicates, ordered roles, claims, qualifiers, polarity and modality; representational capacity is not language interpretation. General compositional semantics, robust grammatical analysis, coreference and paraphrase recognition remain unimplemented. LS-1.2 adds a Lesk-style lexical-overlap baseline; LS-1.3 adds shallow POS-guided role hypotheses and role-weighted lexical evidence, not a full parser.  
**Next action:** LS-1.12 production evaluation succeeded (run 53253088789). LS-1.13 production evaluation succeeded after an import-path repair (run 53275923162), but its rare-sense proxy covers all 83,894 test pairs and its polysemous-lemma slice is empty; source slices are stratified zero-shot reports, not supervised source-held-out transfer. The benchmark still has no licensed semantic-domain labels. LS-1.14 production evaluation succeeded (run 53276398411): the pinned OEWN graph contains 107,535 synsets and 337,692 typed edges, has zero dangling targets, and achieved 1,500/1,500 exact matches in the sampled structural pointer-retrieval probe. This is bounded structural retrieval, not independent semantic accuracy. LS-1.15 integrated diagnostics completed (run 53278276989). LS-1.16's corrected production evaluation completed successfully (run 53295429595; artifact 18465302242): 21,489/26,311 held-out SemCor test annotations were eligible (81.67% coverage); MFS reached 64.78% and gloss-overlap Lesk 52.34%. The corrected alignment audit distinguishes 203 annotations with unmapped aliases from confirmed database-absent IDs (zero), and records 16 global-ID/lemma-POS mismatches separately. The exact McNemar probability is preserved as a rational with log10 p = -350.1763862348762; float underflow is explicitly marked rather than reported as zero. This remains a one-source Brown-domain comparison of deterministic baselines, not broad semantic understanding or a learned contextual model. The next planned stage is LS-1.17 grammatical roles and argument structure. Do not claim broad semantic understanding, general-domain WSD, or cross-domain generalization. Phase 7.2 remains paused; natural images remain a downstream carrier goal.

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

1. **Phase 1 — Architecture and canonical knowledge model. COMPLETE for bounded scope.** KC-KNOWLEDGE-CAPSULE 1.0.0, JSON Schema, reference validator, deterministic canonical serialization, conservative 0.3S.1 migration and declared source-field contract are implemented. Historical run 56: 19/19 tests passed; current suite contains 30 cases including typed-role and malformed-reference regressions. The seven-field fidelity fixture is synthetic; external-source and Phase 0 claim fidelity remain unestablished.
2. **Phase 2 — Source identity and provenance. COMPLETE FOR BOUNDED SCOPE.** `KC-SOURCE-PROVENANCE` 1.0.0 sidecar; Historical GitHub Actions run 57 passed 14/14 tests; the current suite contains 15 cases, including manifest-integrity and duplicate-key ingestion regressions. Work, edition, version, manifestation and capture completeness remain distinct; JSON Pointer field links carry scoped value hashes and explicit missing states. One synthetic structured-record snapshot and six field links verified. The Phase 1 capsule wire format and historical 0.3T.1 format are unchanged. External publisher fidelity is not established.
3. **Phase 3 — Deterministic knowledge acquisition. COMPLETE FOR BOUNDED SCOPE.** Two independent adapters emit Phase 1 canonical capsules: (A) strict normalized-JSON entity/predicate/relation import with JSON Pointer provenance; (B) exact two-slot literal surface rules over one-statement-per-line UTF-8 text, with unmatched/ambiguous residuals and verified byte spans. GitHub Actions run 65 passed 29/29 tests. Synthetic results: structured track 3 entities/1 predicate/2 relations; text track 4 exact claims from 5 lines (1 unmatched, 0 ambiguous). Both capsules passed structural validation and provenance verification. No general NLP, external-source truth, compression or visual advantage is claimed.
4. **Phase 4 — Automatic pattern discovery and reusable knowledge structures. COMPLETE FOR BOUNDED SYNTHETIC SCOPE.** Historical run 69 passed 22/22 tests; current suite contains 26 cases including malformed grammar and extension-field regressions. One text-track pattern was learned from two training claims and reused on the one held-out claim (1/1); exact canonical reconstruction passed. The structured-JSON track learned no pattern and reused 0/1 held-out claims. Complete held-out codec costs were 1,338 B (text) and 993 B (structured), both larger than raw (557 B/589 B) and XZ (360 B/388 B). Zstandard was unavailable in the runner; the custom byte-pair grammar baseline is Re-Pair-style, not reference Re-Pair. Candidate PATTERN records remain `proposed`, not validated. The final rerun also hashes the shared model and per-record slot maps, and mutation tests reject tampered model/slot values. No compression advantage, semantic generalization, external-source fidelity or visual usefulness is established.
5. **Phase 5 — Mathematical visual language and PBM representation. COMPLETE FOR BOUNDED CARRIER SCOPE.** Historical run 71 passed 11/11 tests; current suite contains 15 cases including checksum and canonical-JSON corruption tests. Nine distinct 8×8 glyphs identify the nine canonical record collections; the envelope, in-band symbol table, record lengths and canonical JSON record payloads are carried in PBM P4 (width 8, one stream byte per raster row). A separate decoder reconstructed both Phase 4 capsules exactly with no sidecar. The encoder now writes grammar 1.1.0 with an in-band SHA-256 stream digest; the decoder retains grammar 1.0.0 read compatibility. The byte totals below are historical 1.0.0 fixtures. Text capsule: PBM 7,955 B vs canonical JSON 6,688 B and XZ 1,716 B. Structured capsule: PBM 4,754 B vs 3,663 B and XZ 1,236 B. The Phase 4 pattern remains proposed; no VISUAL_BINDING was added. This is a reversible raster carrier, not a compression win, semantic visual language, natural-image decoder or visual-usefulness result.
6. **Phase 6 — Automated Knowledge Retrieval and Visual Navigation. COMPLETE FOR THE DEFINED MACHINE-ONLY EXPERIMENT.** The approved task was exact retrieval of claims with linked evidence using structured `(source_entity_id, predicate_id, target_entity_id)` queries; no human participants, annotation, ratings, or adjudication were used. The synthetic fixture and external Wikidata corpus were both evaluated. The NASA-backed external run (Actions run [53022391060](https://github.com/wizekin/Knowledge-Compression/actions/runs/53022391060)) passed 14/14 tests and completed the external benchmark on 1,057 unique claims, 781 entities and 2,114 positive/negative queries. All eight strategies achieved exact claim/evidence lookup conformance; this is not semantic retrieval or factual validation. The natural-image arm used NASA's Apollo 8 Earthrise JPEG (80,048 bytes; 1,280×1,280; SHA-256 recorded in `Phase_6/EXTERNAL_FOLLOWUP_RESULTS.md`). Natural-image addressing required 37.45 mean operations/query and 178,214 bytes; natural-image forest required 16.00 node visits/query and 220,181 bytes. Numeric-ID lookup required 1.00 operation/query and 106,229 bytes; graph adjacency required 5.99 and 68,868 bytes; synthetic/random flat layouts required 25.34/17.81 operations and 99,271/99,272 bytes; synthetic/random forests required 12.00 visits and 139,629/139,630 bytes. The natural-image variants did not beat simpler controls in navigation cost or storage. **Decision: do not adopt image-derived addressing or forest navigation; preserve the negative result and return research effort to lexical-semantic capability.** The experiment does not establish natural-language understanding, semantic image recognition, factual truth, human usability, or compression advantage.
7. **Phase 7 — Numerical/entropy codec and independent decoder.** Test injectivity, exact reconstruction, integer growth, field-aware coding, shared dictionaries, residuals, and full cost. A Unique Number Formula or bijection is not presumed compact; retain it only if measured against strong coding baselines.



### Main Phase 4 completion record

GitHub Actions run 69 ([run log](https://github.com/wizekin/Knowledge-Compression/actions/runs/52808640728)) succeeded on Python 3.12: **22/22 tests passed**, and the Phase 4 runner completed. Both Phase 3 capsules were processed independently using predeclared training/held-out claim IDs.

- **Literal surface-rule track:** 4 claims; 3 training, 1 held out. One pattern learned from 2 training claims and reused on the held-out claim (1/1; 100% fixture coverage). Exact canonical reconstruction passed. Complete held-out codec including shared model/framing: **1,338 B**; raw held-out claims: **557 B**; XZ preset 9: **360 B**; byte-pair grammar model plus payload: **1,296 B**. The pattern codec did not beat raw or XZ.
- **Structured-JSON track:** 2 claims; 1 training, 1 held out. No pattern met the two-training-instance threshold; held-out reuse was **0/1**, and the record remained an explicit residual. Exact canonical reconstruction passed. Complete held-out codec: **993 B**; raw: **589 B**; XZ preset 9: **388 B**; byte-pair grammar: **1,403 B**. No storage advantage.
- Zstandard was not installed in the Python 3.12 runner and is explicitly reported unavailable, not inferred. The byte-pair grammar is an in-repository deterministic Re-Pair-style comparator, not the reference Re-Pair implementation.
- Candidate patterns were added to separate canonical capsule outputs as `PATTERN` records with status `proposed`; both output capsules passed the Phase 1 validator. No candidate was promoted to `validated` because the complete codec lost to raw/XZ.
- Exact reconstructed hashes match the corresponding expected claim hashes in the generated report. The report and registry are under `Phase_4/output/`.
- Scope limits: only two small synthetic Phase 3 fixtures; held-out records share the same source/context as training and are not independent-domain validation. Structural recurrence is not semantic equivalence. No natural-image/PBM encoding or visual usefulness was measured. Phase 0.3V-K's earlier 0/13 reuse and negative storage result remain unchanged.

### Main Phase 3 completion record

GitHub Actions run 65 (https://github.com/wizekin/Knowledge-Compression/actions/runs/52798854668) succeeded on Python 3.12: **29/29 tests passed**, and the Phase 3 runner completed. Two separate bounded acquisition tracks were exercised.

- **Literal surface rules:** 5 source lines; 4 exact matches emitted 4 claims; 1 unmatched line preserved byte-for-byte as a residual; 0 ambiguous lines. Output: 1 source, 6 entities, 2 predicates, 4 claims, 4 evidence records, 4 excerpts, 1 context. The 163-byte UTF-8 snapshot and all 4 excerpt spans were verified, including multibyte UTF-8 and LF/CRLF/CR line-ending tests.
- **Structured JSON import:** 3 entities, 1 predicate definition, 2 relation records, 2 claims, 2 evidence records and 2 excerpts. The 1,029-byte exact JSON snapshot and both relation JSON Pointer links were verified. False, zero and explicit null remain distinct; missing polarity/modality remain unknown.
- Both outputs passed the Phase 1 KC-KNOWLEDGE-CAPSULE 1.0.0 structural validator. Mutation tests reject invalid snapshots, spans, role sets, alias collisions, unknown IDs/fields, duplicate JSON keys and unsupported floats.
- Text fixture SHA-256: `2e6ea16f94fcddce7992d1c26b063bb6c2090882b0d4457c5661eeb1d1f55685`. Structured JSON fixture SHA-256: `465e47e350130fc01e90b33d6455c34a8c4d2aac0c5d9fa443c14fcfe3e98ff5`.
- Generated report: `Phase_3/output/phase3_report.json`, GitHub file SHA `361b4095a79914488057cbb968877d829ade987a`. Output commit: `a989300`. Actions artifact `Phase_3-52798854668`, artifact ID `18259858862`, 10,453 bytes, ZIP SHA-256 `266bd89c43355ea9eb03371e37c8817365dcafc83f1edd492a02c54ed71ef74f`.
- Scope limits: both fixtures are synthetic and small. The text adapter is exact-template matching, not general NLP; the structured adapter requires a normalized explicit JSON representation. These tests do not establish external-source fidelity, semantic correctness, source truth, compression advantage, natural-image encoding, or visual usefulness.

### Main Phase 2 completion record

Historical GitHub Actions run 57 ([run log](https://github.com/wizekin/Knowledge-Compression/actions/runs/52794141971)) passed 14/14 tests; the current Phase 2 suite contains 15 cases and adds manifest-integrity and duplicate-key ingestion regressions. The runner verified one synthetic structured-record snapshot and six field links: five present values (including false, zero and explicit null) plus one absent field explicitly represented as unknown. Snapshot content SHA-256: `f11368148677fcaef34da07c02d4f88cb51a90120d123e23d79e8e27c85fade7`; snapshot identity SHA-256: `150b4f53f70599b8454ad91bd16dd4b0c0744ea37f5ac054649311cc55ba8130`. Actions artifact `Phase_2-52794141971`, ID `18258374963`, 4,087 bytes, ZIP SHA-256 `75a765aff8d77b31c13487ec5c2f6c3b0cf189a61bdf64dfb93ac55352454683`.

Scope limits: one synthetic structured JSON record only; no external publisher source or complete document was captured. The six links validate explicit paths and typed values, not the semantic correctness of the mappings. No compression or visual encoding was measured.

### Main Phase 1 completion record

Phase 1 establishes a carrier-independent canonical model with nine collections: SOURCE, ENTITY, PREDICATE, CLAIM, EVIDENCE, EXCERPT, CONTEXT, PATTERN and VISUAL_BINDING. It migrates both frozen 0.3S.1 capsules while preserving all existing fields and IDs and adding explicit inferred role_types to predicate records. A deterministic JSON Pointer contract compares seven declared fields in a synthetic machine-readable fixture; all seven passed. This validates the comparison mechanism, not source truth or fidelity of the manually curated Phase 0 capsules. PATTERN and VISUAL_BINDING remain optional interfaces, not evidence of pattern learning or a visual codec.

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


### Main Phase 5 completion record

GitHub Actions run 71 (https://github.com/wizekin/Knowledge-Compression/actions/runs/52811023846) succeeded on Python 3.12: **11/11 tests passed** and the runner completed. The independent decoder does not import encoder code. Both Phase 4 synthetic capsules reconstructed exactly and passed the Phase 1 validator.

- Nine distinct 8×8 monochrome glyphs identify SOURCE, ENTITY, PREDICATE, CLAIM, EVIDENCE, EXCERPT, CONTEXT, PATTERN and VISUAL_BINDING collections.
- PBM P4 width is 8; each serialized byte becomes one raster row. The PBM height carries the exact raster byte count; no sidecar is required. The in-band grammar descriptor, envelope, record lengths, glyphs and PBM header are included in the measured cost.
- Text fixture: PBM **7,955 B**, canonical JSON **6,688 B**, XZ **1,716 B**. Structured fixture: PBM **4,754 B**, canonical JSON **3,663 B**, XZ **1,236 B**. Zstandard was unavailable in the runner.
- Exact decoded canonical hashes matched: text `3095d06063d8155bed75e8cb78fca97b88102da802945111f2cd8dc9ebcbdc5f`; structured `81e181b9f4b5b212fe4936391e645018ab926abdc85a4faaa84d561f50295282`.
- PBM outputs: `Phase_5/output/literal_surface_rules.pbm` (7,955 B; SHA-256 `d9e93d9f8ead637563f158ee935c84336d7c1f08394ab5c1b1dec3c2af039320`) and `Phase_5/output/structured_json.pbm` (4,754 B; full digest in generated report).
- No visual usefulness task was run. Glyphs identify record collections only; record bodies remain canonical JSON bytes carried as raster rows. No natural images, learned-pattern bindings, or semantic photograph decoding were implemented. The Phase 4 candidate remains proposed and no VISUAL_BINDING records were fabricated.


### 30 December 2026 — Phase 6 external follow-up and Phase 7 foundation update

This addendum supersedes older Phase 6 statements above that say the natural-image arm was unrun. The external follow-up is recorded in `Phase_6/EXTERNAL_FOLLOWUP_RESULTS.md`: 1,057 unique Wikidata claims and 781 entities were acquired from one structured source. All tested exact structured-ID retrieval strategies returned exact claim/evidence IDs for the generated queries; this is retrieval conformance, not factual truth or natural-language understanding. Numeric-ID lookup used 1.00 mean operation/query and 104,115 serialized index bytes. The natural-image patch strategy used 51.90 operations/query and 1,390,708 bytes including the image; the natural-image forest used 16.00 node visits/query and 1,432,873 bytes. Synthetic/random forests were 1,464 bytes on the earlier small fixture, and external follow-up comparisons likewise did not establish a natural-image advantage. Preserve this negative result.

Main Phase 7 foundation packet (`Phase_7/`) implements fixed-width, unsigned varint, Elias gamma and Elias delta encodings; field-wise delta + zigzag; a framed binary format that records codec/transform/arity/count/bit length; and an independent decoder that reverses the field transform. It compares complete framed artifacts against canonical JSON, zlib-9, bzip2-9 and XZ-9. On 12 deterministic synthetic triples (36 integers), field-wise delta + zigzag + Elias gamma used 35 bytes; zlib-9 over the canonical JSON triples used 92 bytes. Historical Phase 7 foundation run 52836121651 passed five tests; the current Phase 7 suite contains 13 tests. This is a promising result on a tiny synthetic fixture only. It does not test the external Wikidata corpus, held-out distributions, learned/shared dictionaries, residual fallback, source-field fidelity, or PBM end-to-end cost. The result is not grounds to promote the codec as a general compression method. See `Phase_7/RESULTS.md`.



## 10. Active lexical-semantic track

### LS-1.1 — WNDB coverage audit and Phase 3 lexical integration

The LS-1.1 implementation adds an independent recount of the pinned WNDB index/data files and checks those counts against the SQLite import. It also adds an optional Phase 3 lexical sidecar that records all lexicon-supported lemma/POS candidates and all available senses for each source token, preserving exact source offsets. It does not alter canonical claims or residuals and does not perform contextual sense selection, parsing, or compositional semantics. The publisher's repository-level totals (136,018 words and 348,517 relations) remain unreconciled with the WNDB counts; matching the WNDB source files to SQLite is an importer-integrity result, not proof of publisher-wide completeness.

The next semantic capability target is context-sensitive candidate ranking with explicit abstention and a traceable evidence path. It must not promote a lexical association to a knowledge claim without a separately validated relation structure. No human annotation, human adjudication, LLM or embedding dependency is required.


### LS-1.2 — Context-sensitive word-sense analysis

LS-1.2 implements a deterministic Lesk-style baseline. For each token, it compares normalized terms in the surrounding punctuation-delimited sentence with each candidate sense's WordNet gloss and same-synset members. Candidate scores are unique-term overlap counts, not probabilities. Selection requires a nonzero score and a one-point margin over the runner-up; weak evidence and ties cause abstention. Each result records context tokens, candidate sense IDs, scores, overlapping terms, thresholds and selection status. The Phase 3 lexical sidecar includes these results without changing claims, residuals, source bytes or provenance.

Seven deterministic fixture tests cover two senses of “bank”, tie/weak-evidence abstention, unknown words, sentence boundaries and determinism. They are algorithm conformance tests, not a semantic accuracy benchmark. GitHub Actions run 52908198693 passed the LS-1.2 suite and full-resource Phase 3 integration. The method does not parse syntax, resolve coreference, compose sentence meaning or establish facts.


### LS-1.3 — Grammatical roles and compositional context

LS-1.3 investigates whether shallow grammatical-role evidence can improve contextual sense ranking. A deterministic rule-based analyzer uses LS-1 POS candidates and local surface order to propose subject, predicate, direct-object, prepositional-object, noun-modifier and simple copular-complement roles. Predicate frames link candidate subjects and objects by token index. Role assignments retain the rule that generated them.

A separate role-aware scorer compares sense gloss/member terms with context lemmas, weighting matches according to the proposed role (predicate 3; subject/direct object/prepositional object/complement 2; noun modifier/other context 1). The weights are hand-specified heuristics, not learned values or probabilities. Ties and weak evidence abstain. LS-1.2's unweighted score remains available as a baseline.

Seven deterministic fixtures test subject/object/prepositional roles, noun modifiers, role-weighted sense ranking, abstention, exact spans and determinism. These are conformance tests, not semantic accuracy evidence. On the frozen LS-1.4 benchmark, role weighting selected 298 instances and was correct on 168 (56.38%); the most-frequent-sense baseline was correct on 202 of those same instances (67.79%). This is an 11.41-point negative result for the current heuristic. The separate polysemous-only result is 42/139 (30.22%) as reported in LS-1.5 results. Passive voice, coordination, relative clauses, nested clauses and long-distance dependencies are not robustly handled. No canonical claims are generated.

The role-labelled frames are candidate typed structures for later mathematical pattern and visual-carrier research; no image encoding or visual usefulness is demonstrated.

### 30 December 2026 — Phase 7.1 implementation

Phase 7.1 adds an external Wikidata held-out experiment. It fetches and freezes a fresh response from the Phase 6 four-property country query, extracts unique `(QID, PID, QID)` triples, and uses a deterministic SHA-256 modulo-5 split (bucket zero held out). The held-out triples are sorted by full identifier and encoded using field-wise delta + zigzag followed by each Phase 7 integer codec (fixed-width, varint, Elias gamma, Elias delta). The independent decoder reconstructs the exact full QID/PID/QID strings using an explicitly counted namespace/field metadata wrapper.

The comparison includes canonical JSON, zlib-9, bzip2-9 and XZ-9. The complete codec size includes wrapper magic/version, metadata length, namespace prefixes, field order/schema, inner codec header, payload and padding. The narrative external result is retained; the exact fetched SPARQL response and held-out binary candidates are not committed in this checkout in the Actions artifact for replay.

This is a fresh capture from the same query family, not a claim that the snapshot is byte-identical to Phase 6's earlier 1,057-claim response. Only the three identifier fields are encoded; evidence, excerpts, labels, qualifiers and provenance are excluded. No dictionary or residual model is trained in this step. Results are pending CI and must not be treated as compression evidence until the external run and all tests succeed. See `Phase_7/README_7_1.md`.


### Phase 7.1 result — 30 December 2026

Phase 7.1 completed in GitHub Actions run 52839352407 (all 9 tests passed; external benchmark completed). A fresh frozen Wikidata Query Service response contained 1,057 result rows and 1,057 unique `(QID, PID, QID)` triples (227,869 bytes; SHA-256 `67815dfffb0cb615f7411e519447cef923bedf29f4d38450e8ddef6e5994781b`). A deterministic SHA-256 modulo-5 split yielded 839 training-diagnostic triples and 218 held-out triples. No learned model/dictionary was trained; this is a held-out codec test, not learned generalization.

On held-out triples, the best field-aware numerical codec (delta + zigzag + Elias delta) used 1,148 bytes including all namespace/schema and codec framing. This was 7 bytes smaller than zlib-9 (1,155 B), but 118 bytes larger than bzip2-9 (1,030 B) and 28 bytes smaller than XZ-9 (1,176 B). It remains larger than the best baseline, bzip2-9. The exact table in `Phase_7/RESULTS_7_1.md` is authoritative; the codec did not beat the strongest tested baseline. Training diagnostics showed the same outcome: 3,497 B for the best numeric codec versus 3,209 B bzip2-9 and 3,388 B XZ-9. All tested streams reconstructed the exact full QID/PID/QID triples.

**Decision:** retain the exact numerical codec as a candidate but do not promote it as a compression method. This result covers only three identifier fields, not evidence, excerpts, labels, qualifiers, provenance or a complete capsule. No dictionary/residual model or PBM end-to-end carrier test was performed. See `Phase_7/RESULTS_7_1.md`.


### LS-1.5 — Candidate-contrastive lexical evidence

The LS-1.4 frozen comparison showed LS-1.3's higher coverage came with lower selective accuracy, especially on polysemous targets. LS-1.5 isolates a hypothesis: context terms shared by every candidate sense are non-discriminative and should contribute zero; unique context terms should contribute more. Repeated terms are deduplicated. LS-1.3 grammatical-role hypotheses remain diagnostic only and are not used as score weights. Candidate sets are constrained to the exact POS stratum in the frozen benchmark. The method and thresholds are fixed before the run; the LS-1.4 dataset is not modified. Results are pending Actions and no accuracy improvement is claimed in advance.



### LS-1.7 — Primary machine-derived lexical benchmark

**Status: implementation scaffold and deterministic fixture tests added; live source acquisition and benchmark freeze pending.**

The phase uses two separately maintained source families: Wikidata Lexemes structured data (CC0) and Simple English Wiktionary extracted by Wiktextract (upstream CC BY-SA 4.0/GFDL). The benchmark labels are generated mechanically from explicit sense identifiers: two distinct usage examples assigned to one sense form a positive pair; examples assigned to different senses of the same lemma/POS form a negative pair. No human pair annotation, adjudication, or LLM-generated labels are used. This does not imply that upstream lexical entries were created without human contributors.

A global deterministic lemma hash assigns each lemma to one of train/validation/test before pair generation (80/10/10). This prevents the same lemma or its senses from crossing splits and keeps the test partition independent of development-time sampling. Pair selection is deterministic and class-balanced per lemma. Exact and high-overlap cross-source example text is excluded from the primary benchmark candidate and recorded as overlap evidence.

**Critical limitation:** distinct publishing systems do not prove independent underlying lexical evidence. The source overlap audit is required, and the LS methods' dependence on OEWN remains a potential lexical-inventory familiarity confound. Report each source separately; do not treat a pooled score as proof of cross-source generalization.

The implementation includes source registry/license declarations, Wikidata SPARQL acquisition, Simple English Wiktionary/Wiktextract acquisition, normalization, sense-ID pair generation, deterministic split assignment, overlap filtering, a fail-closed freeze gate, and standard-library unittest fixtures. The external workflow is opt-in so pull-request CI does not download changing external datasets. No live dataset size, source contribution, freeze hash, or method accuracy is claimed until the external workflow completes successfully.

**Exit conditions:** (1) both licensed source families contribute sufficient polysemous lemmas and examples; (2) exact and near-duplicate cross-source overlaps are reported and excluded; (3) all source/example/sense IDs and archive hashes are preserved; (4) all three splits are non-empty with zero lemma leakage; (5) benchmark labels are mechanically verified against sense IDs; (6) LS-1.2/1.3/1.5 and simple baselines are evaluated on the same untouched test IDs, separately per source and POS, with coverage, selective accuracy, all-instance accuracy, confidence intervals, and paired comparisons. If Wikidata usage-example yield or source independence is inadequate, record the negative result and choose another source rather than silently weakening the criteria.

### LS-1.6 — Independent lexical-semantic benchmark and generalization evaluation

**Status: secondary external-reference evaluation complete; machine-labelled primary benchmark pending.**

The official WiC v1.0 and MCL-WiC English-English source adapters were validated against the actual upstream archives. WiC contributes 7,466 pairs (5,428 train, 638 validation, 1,400 test); MCL-WiC contributes 10,000 (8,000 train, 1,000 validation, 1,000 test). The combined candidate contains 17,466 pairs (13,428 train, 1,638 validation, 2,400 test), with source-provided splits preserved. Its canonical JSONL SHA-256 is `786c4d646e66a9719253485c2c3fb55c06a59d2173c2e92fd66ccd2b34fa28c8`. The duplicate audit found one exact duplicate group within WiC training, no near-duplicate pairs at the 0.90 threshold, and no cross-split leakage.

**Label provenance limitation:** WiC and MCL-WiC are upstream human-annotated datasets. The project uses them only as fixed external references and performs no human annotation, adjudication, or participant study. They are not machine-labelled and cannot satisfy the primary benchmark requirement. A separate machine-labelled benchmark must be built from independent licensed machine-readable sources (for example, explicit sense-linked example statements in Wikidata and structured Wiktionary extracts), with overlap and source-provenance audits. Do not merge human-annotated reference scores into the machine-labelled primary headline score.

The phase implementation includes archive importers, canonical JSONL validation, source/archive SHA-256 manifests, a registry-bound freeze gate, exact and high-overlap duplicate checks, development-only majority baselines, source/domain/lemma/POS metrics, Wilson intervals, paired exact McNemar tests, and LS-1.2/1.3/1.5 pairwise sense-equality prediction with explicit abstention when either sense is unselected or a target span cannot be aligned to the model tokenizer. The complete frozen reference results are recorded in [Phase_LS1_6/EXTERNAL_REFERENCE_RESULTS.md](../Phase_LS1_6/EXTERNAL_REFERENCE_RESULTS.md): LS-1.2, LS-1.3, and LS-1.5 all substantially underperform the 50% global-majority baseline; LS-1.3 is best among the methods at 20.17% all-instance accuracy and 36.54% coverage. LS-1.5 does not significantly differ from LS-1.2 (McNemar p=0.50).

**Exit conditions:** (1) freeze at least two independent licensed machine-labelled sources; (2) prove no exact/near-duplicate leakage across splits and sources; (3) evaluate LS-1.2, LS-1.3, LS-1.5 and simple baselines on identical untouched test IDs; (4) report coverage, selective accuracy, all-instance accuracy, source/domain/POS/lemma strata, confidence intervals, and paired comparisons; (5) keep the human-annotated WiC/MCL-WiC reference results separate. No general semantic-understanding claim is permitted from binary same/different discrimination alone.

### LS-1.5 result — 31 December 2026

LS-1.5 added candidate-contrastive lexical scoring: candidate-shared context terms receive zero weight, unique context terms receive maximum weight, repeated context terms are deduplicated, and LS-1.3 role hypotheses remain diagnostic only. The method was run on the unchanged 800-instance LS-1.4 dataset. GitHub Actions run 52913033854 passed 90 standard-library unittest tests and completed the pinned resource import, audit, benchmark generation, LS-1.2/LS-1.3 comparison, LS-1.5 evaluation, Phase 3 sidecar and artifact upload.

Overall LS-1.5 selected 86/800 (10.75%), 69 correct and 17 incorrect; selective accuracy 80.23%, all-instance accuracy 8.63%. This includes 51 single-sense cases with only one POS-specific candidate, so it is not a pure contextual-WSD measure. On polysemous cases, LS-1.5 selected 35/400 (8.75%), 18 correct/17 incorrect (51.43% selective accuracy; 4.50% all-instance accuracy). LS-1.2 selected 40/400 (40.00% selective accuracy; 4.00% all-instance accuracy); LS-1.3 selected 139/400 (30.22%; 10.50%). LS-1.5 is more selective, with higher observed polysemous selective accuracy but lower coverage. Wilson intervals overlap and no paired significance test was performed. This is an intrinsic OEWN-derived pilot, not independent semantic validation. See [LS-1.5 results](../Phase_LS1_5/RESULTS.md).


## LS-1.9 — DANTE schema mapping and sense-example extraction

- The LS-1.8 DANTE snapshot inspection observed `Entry/DEnt/HwdGp/HWD`, `DEnt/FwkSenCnt`, `FwkSenCnt/POS`, `FwkSenCnt/MEANING`, and `EX` elements nested below `ExCnt` within a sense container.
- No explicit sense/example ID attributes were observed. LS-1.9 generates reproducible project-local IDs from the source SHA-256 and structural ordinals; these are not upstream DANTE IDs.
- The extractor retains example XML paths and explicit `<b>` spans, preserves duplicates for later leakage audits, and rejects senses without exactly one non-empty headword, POS code, and meaning.
- Pull-request CI uses standard-library unittest fixtures. Push-to-main workflow acquires the DANTE Git LFS object, runs extraction, and uploads JSONL plus source/license provenance.
- **Status:** 5/5 LS-1.9 fixture tests passed; repository-wide CI passed 46/46 unittest suites and 140/140 hard tests. Full extraction, production edge-case review, duplicate/leakage audit, and benchmark qualification remain pending.


## LS-1.10 — Three-source machine-derived benchmark integration

- Combines the LS-1.7 Wikidata Lexemes and Simple English Wiktionary/Wiktextract records with LS-1.9 DANTE examples while retaining source-family, license, source snapshot hashes, and attribution.
- The pinned DANTE extraction contains 501,127 examples. Its production audit found 4,718 exact strings reused across distinct sense contexts (12,102 records) and 13,765 explicit placeholder/template records. The audit found no duplicate example IDs, empty normalized examples, or invalid marked-span offsets.
- Candidate construction collapses same-sense exact copies, removes exact strings shared across distinct contexts, excludes explicit templates from the primary usage-context candidate, and checks high-overlap cross-source pairs. High-frequency shingles are bounded and reported; within-source near-duplicate leakage across different lemmas remains a limitation.
- Lemmas are assigned globally to one deterministic 80/10/10 split across all sources. Pair labels are derived only from explicit sense identifiers. Reports remain source-stratified.
- Freeze requires each source to contribute both labels in every split, at least 30 test pairs per label, and at least 10 distinct test lemmas. The gate writes not_frozen when any source lacks sufficient held-out yield.
- **Status:** LS-1.10 production acquisition and candidate build completed successfully (Actions run 53147688956). The three-source freeze gate correctly returned `candidate_not_frozen`: DANTE and Simple English Wiktionary independently met the held-out gates; Wikidata did not. LS-1.11 now implements a source-qualified primary benchmark with underqualified sources retained separately. No three-source freeze or semantic-accuracy claim is made.


## LS-1.13 — Cross-source generalization and lexical stress evaluation

LS-1.13 consumes the frozen LS-1.11 primary benchmark and the actual LS-1.12 prediction files. It does not generate or alter gold labels, train a new model, or tune methods on the test set.

The implemented evaluator reports per-source zero-shot results, rare source-sense pairs (at most five training-pair occurrences for either sense), lemmas with multiple training sense IDs, high lexical-overlap different-sense pairs, and low lexical-overlap same-sense pairs. Stress slices are selected deterministically using token-set Jaccard similarity and stable ID tie-breaking. Every prediction file must cover exactly the LS-1.11 test IDs; benchmark and prediction hashes are recorded.

**Important gap:** the LS-1.11 benchmark contains source-family and POS fields, but no licensed, source-attributed semantic-domain labels. POS and source family are not substituted for domains. Cross-domain generalization and syntactic-construction ambiguity are therefore explicitly unavailable in the current production data. Adding them requires a separately qualified licensed dataset with documented domain labels and provenance.

No human annotation, adjudication, LLM-generated labels, or human studies are used. See [LS-1.13 implementation](../Phase_LS1_13/README.md).


## LS-1.14 — Typed semantic connections and deterministic retrieval

LS-1.14 exposes the typed pointer relations already present in the pinned OEWN 2026 SQLite resource. It resolves a lemma and optional POS to all recorded synset senses, keeps those senses separate, and supports deterministic one-to-three-hop traversal with relation-type filters, cycle prevention, stable ordering, and explicit result limits. Returned paths retain relation symbols, relation names, source and target synset IDs, target POS, target members, and gloss.

The production report records the resource and database hashes, counts by relation type, dangling relation targets, and a deterministic sample of exact pointer-retrieval probes. The probe checks structural retrieval against edges from the same OEWN resource; it is not an independent semantic-accuracy benchmark. Multi-hop paths are navigational evidence, not automatically valid transitive entailments. No relation is inferred beyond the source pointers.

The relation graph supplies candidate typed structures for later mathematical or nature-image path representations, but LS-1.14 does not encode forest images or demonstrate a visual storage advantage. See [LS-1.14 implementation](../Phase_LS1_14/README.md).


## LS-1.15 — Integrated lexical-semantic evaluation

LS-1.15 joins the frozen LS-1.11 benchmark, unchanged LS-1.12 predictions (LS-1.2/1.3/1.5), and the pinned OEWN semantic graph from LS-1.14. For each held-out pair it inspects predicted synset identity, direct typed relation presence, and directed reachability within three recorded edges. It reports availability and source/POS strata while preserving prediction and input hashes. Graph features remain diagnostic: no new classifier, test-set tuning, label changes, or semantic-accuracy claim is introduced. OEWN paths are resource-internal navigation evidence, not independent gold semantics or transitive entailments. Production results remain pending until the workflow succeeds and its artifact is inspected.

## LS-1.17 — Grammatical roles and argument structure

LS-1.17 adds deterministic Penn-POS/local-order extraction of clause segments, predicate frames, candidate subjects and objects, passive patients, passive by-phrase agents, prepositional objects, and local modal/negation scope over the pinned SemCor snapshot. All role labels are explicitly heuristic candidates with rule provenance and source spans. This is a structural representation experiment, not a parser or semantic-role accuracy evaluation; no gold argument labels are available. Implementation and fixture tests are pending CI; production extraction is triggered after merge. See [Phase LS-1.17](../Phase_LS1_17/README.md).
