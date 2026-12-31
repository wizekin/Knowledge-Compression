# Comparative Assessment of Knowledge Compression Review Recommendations

> **Current-status note (31 December 2026):** This document records an earlier review of the repository and its then-current roadmap; it is not the current phase-status authority. The lexical-semantic track has since advanced through LS-1.6 and LS-EVAL-1 on the consolidated `phase-ls-eval-foundation` branch. PRs #11–#16 remain open and unmerged. Use [the authoritative roadmap](ROADMAP.md), [phase index](PHASES/README.md), and [current LS track overview](LEXICAL-SEMANTIC-TRACK.md) for current status and evidence.

**Assessment date:** 30 December 2026  
**Sources:** Library file Knowledge compression review.txt (123,244 bytes; 1,986 lines) and templates.py (2,993 bytes).  
**Repository snapshot:** main, commit 2e00992c47d8d91330bab835252b1bccba2d1038.  
**Status:** Step 1 complete. This assessment records decisions; it does not implement a phase or change the roadmap.

## 1. Executive decision

The review contains useful findings, but its recommendations are optional proposals, not a replacement specification. Its successive passes also revise or contradict one another. The right response is to weigh each proposal against current code, evidence, dependencies, cost, and the original goal.

**The best next implementation step is a minimal Phase 0.3S canonical schema and validator—not E001 as the new critical path.**

Keep the knowledge-first Knowledge Capsule architecture. Formalize the current object before extending it. Then establish bounded source provenance and measure knowledge-pattern reuse against complete-cost baselines. Keep templates.py as a comparator, not the project's primary research direction. Defer the present geometry/path proposal until it encodes information not derivable from the graph or supports a defined natural-image task.

Keep the original four research dimensions: knowledge fidelity, learning efficiency, visual usefulness, and storage efficiency. Exact decoding, provenance, and corruption detection are mandatory technical gates, not additional top-level research scorecards.

This conclusion reverses the earlier E001-first recommendation in the preliminary Review Alignment. That earlier recommendation accepted one review proposal too quickly. This comparative assessment supersedes it wherever the two disagree.

## 2. Resolving contradictions in the review

The file contains several review passes:
- One recommends replacing 0.3S–0.3X with R1–R6 and moving the meaning/provenance model later.
- Later passes recommend keeping S/T, adding a parser to S, moving knowledge-pattern reuse ahead of geometry, and retaining W/X.
- Some passages put pattern discovery before the meaning model; others recognize that knowledge-pattern reuse requires a stable canonical object.
- One passage suggests merging acquisition into pattern discovery; another treats them as different transformations.
- The final pass revises an earlier pessimistic storage conclusion but calls its lean shared-registry result a preliminary signal.
- The text includes both E001-first and freeze-S–X recommendations, even though text-line templates are not a canonical knowledge phase.

Do not select one whole review pass. Keep findings that fix demonstrated weaknesses, adapt proposals that improve dependencies, and reject proposals that undermine the canonical model or add complexity without evidence.

## 3. Recommendation decision matrix

| Proposal | Decision | Reason |
|---|---|---|
| Replace S–X with R1–R6 | **Reject as replacement** | Useful experiment outline, but postpones the canonical knowledge object and provenance. |
| Test automatic pattern discovery earlier | **Adopt principle; adapt order** | Measure knowledge-pattern reuse after S/T and before geometry. |
| Make E001 the immediate critical path | **Defer / optional comparator** | templates.py handles surface patterns among equal-token-count lines; it does not test natural-image patterns or canonical knowledge reuse. |
| R1: frozen corpora, split, XZ/Zstandard | **Adopt inside 0.3V and text comparisons** | Hashes, license, split policy, and declared settings are needed; no separate phase is required. |
| R2: templates and exact decoding | **Adapt** | Exact reconstruction is a hard gate, but compare the current learner with variable-length and grammar methods. |
| R3: nested patterns and marginal-cost curve | **Adopt conditionally** | Useful after simple reuse is measurable; measure model growth, residuals, marginal bits. |
| R4: second domain | **Adopt as later generalization test** | Useful after a first-domain baseline; log success is not prose or image success. |
| R5: visual symbols for learned patterns | **Defer** | Needs stable patterns and an exact decoder; a drawing is not a codec. |
| R6: postpone meaning/provenance | **Reject** | The Knowledge Capsule is central and needed to define knowledge-pattern reuse. Defer only optional Forest/image navigation. |
| 0.3S next | **Adopt** | No shared, formal, versioned schema currently exists. |
| Parser/conformance skeleton in S | **Adopt** | Early schema reality check; W remains the full independent decoder. |
| Make S the full Phase 1 architecture | **Reject** | Overbuilds the Phase 0 gate; S should formalize the current subset. |
| 0.3T snapshots/locators | **Adopt, bounded** | Store actual bytes or explicit excerpt bundles with exact digest scope and locators; no crawler. |
| URL plus hash is enough | **Reject** | A digest must identify the actual bytes and its scope. |
| Move knowledge reuse before geometry | **Adopt** | Knowledge patterns do not depend on Hough/path analysis. |
| Split 0.3V into V-K and V-G | **Adapt** | Keep one 0.3V knowledge-pattern benchmark. Geometry remains optional; avoid premature phase-ID proliferation. |
| Run current 0.3U from O/R output | **Defer** | O's positions are derived from graph topology; encoding x/y alone may add no information. |
| Treat Hough output as authoritative | **Reject** | R detects geometric candidates, including text strokes/panel edges, and caps at 80 peaks. It does not establish semantic relations or complete inventory. |
| Early parser in S, full decoder in W | **Adopt** | Strong resolution of decoder-timing conflict. |
| Integrated 0.3X gate | **Adopt and strengthen** | Decide separately on representation, decoding, reuse, storage, visualization; not-measured is not pass. |
| Positive storage win required for all architecture work | **Reject as too broad** | A schema can be useful even if compression loses; compression and image-carrier claims still need their own evidence. |
| Merge Main Phase 3 acquisition into Phase 4 pattern discovery | **Reject** | Acquisition makes records from sources; pattern discovery finds reuse among records. They are distinct transformations. |
| Redesign Main Phases 1/2 after S/T | **Reject duplication** | They should expand accepted S/T prototypes, not repeat them. |
| Defer visual language until patterns are useful | **Adopt** | Visual grammar should represent stable canonical types/patterns. |
| Keep natural-image/Forest work conditional | **Adopt; preserve long-term objective** | Continue only with a named task, binding cost, robustness checks, decoder, and simple baselines. Natural images remain part of the original ambition. |
| Move Phase 7 codec to the beginning and discard UNFs | **Reject blanket change; adapt** | Existing codec is a baseline. Unique Number Formulas may be candidates, not presumed compression. Compare bit lengths with field-aware/entropy methods. |
| Replace strict proposition keys with resolver | **Adopt conservatively** | Normalize typed values, but never silently merge near-matches. Return exact, normalized-equivalent, conflicting, compatible-unresolved, or unsupported. |
| Add confidence scores to all records | **Reject unless calibrated** | Arbitrary numbers are not evidence; use explicit epistemic states/provenance. |
| Add typed numeric values and decimals | **Adopt** | Phase 0 rejects floats and embeds quantities in labels. Use exact decimal/scaled integer + unit + qualifiers; no silent float conversion. |
| Add checksum to wire format | **Adopt in new version** | KC-P0-NUMERIC-1 has no embedded checksum. Add corruption detection in a new version/envelope, preserving old decoding. |
| Create large shared package before S | **Adapt** | Extract only primitives with multiple consumers: canonical serialization, hashing, typed validation, PBM parsing. |
| Use Wikidata, PROV-O, Nanopublications, HDT as prior art | **Adopt as references/baselines, not dependencies** | They inform structured statements, provenance, and compact graph storage, but do not replace project goals. |
| Compare pattern reuse only with XZ | **Reject** | Include an applicable grammar baseline such as Re-Pair or Sequitur, plus XZ/Zstandard. |
| Add neural language-model compressor baseline | **Exclude** | Conflicts with the chosen no-LLM/no-neural method and is not necessary. |
| Human annotation, adjudication, correction ledgers, user studies | **Reject / excluded** | Use machine-readable fields, exact reconstruction, machine-run tasks, residuals, and automatic error metrics. |
| Replace selected-phase CI with indiscriminate all-phase loop | **Reject** | Historical folders lack consistent manifests/import paths; blanket loop can obscure which phase ran. |
| Add PR/code-change CI | **Adopt** | Current workflow has no PR trigger; ordinary code/test changes do not trigger the phase workflow. |
| Commit generated outputs directly to main | **Adapt** | Output promotion should be explicit and tied to tested commit and input hashes. The current output-only bot commit does not retrigger this workflow because path filters match manifests only; the review's self-trigger-loop diagnosis is inaccurate. Race/provenance gaps remain. |
| Fix shell interpolation and input/manifest metadata | **Adopt** | Dispatch input is interpolated before validation; metadata omits declared input hashes and manifest/command identity. |
| Branch per experiment | **Adopt as process practice** | Easier inspection/revert, but not a research acceptance criterion. |
| Reduce Documentation Hub to five files | **Reject** | User wants detailed documentation. Keep one front door and one active roadmap; reduce duplicated status, not useful content. |
| Add worked example/local commands | **Adopt when docs are revised** | Input → canonical record → decoded output helps readers. Include Python/Pillow requirements and commands; not a blocker for S. |
| Treat passing tests as semantic success | **Reject** | Current tests mainly establish structure. Preserve evidence grades and do not promote development agreement into semantic validation. |

## 4. Direct inspection of the implementation

### Phase 0 is a curated prototype

Phase_0/build_phase0.py contains literal source, concept, predicate, evidence, and claim records. Its source objects explicitly say only selected evidence excerpts/paraphrase bundles are captured, not full source snapshots.

Several distinctions are present but not fully typed:
- 100 MW, 200 MW, 300 MW, and approximately 120 km are concept labels rather than numeric value + unit + approximation fields.
- “Offtake not publicly secured at FID” is a status concept label; the claim has an epistemic-scope qualifier but no explicit polarity field.
- CL008/CL009 glosses say “part of” the network, but their qualifiers are empty.
- Some information in CL004/CL005 can be derived through related project claims. It would be too strong to say that the entire capsule lacks this information; the issue is that the relationship is implicit across claims rather than explicit in that particular claim.
- CL023's gloss mentions 2027 while CL006 separately represents planned 300 MW effective by 2027. This is a granularity/alignment issue, not proof that the date is absent.

**Decision:** S should define typed values and explicit graph semantics, then test which source fields are explicit, graph-derivable, or absent. Do not label every gloss/slot mismatch as confirmed semantic loss.

### Phase 0 query checks use IDs, not resolved answers

Phase_0/run_phase0.py displays hard-coded answers while pass conditions often compare hard-coded concept/claim IDs. Changing a label while retaining its ID could leave a stale displayed answer while the test passes.

**Decision:** resolve answers from decoded data and compare them with a separate expected fixture. Add mutation tests for labels, quantities, dates, and polarity.

### Numeric codec

Phase_0/encode_phase0.py supports null, booleans, integers, strings, lists, and dictionaries; floats are rejected. A zigzag helper is defined but unused. KC-P0-NUMERIC-1 has no embedded checksum.

**Decision:** typed decimal support belongs in S and a later wire-format contract. Do not silently change the historical format. Add integrity detection in a new version/envelope and preserve old decoding.

### Phase 0.3E qualifier defect

Phase_0_3E/run_phase03e.py inserts mapped slots only while iterating over regex capture groups. Fixed mappings not represented by named capture groups (such as modality=will or quantity_operator=up_to) are omitted.

The exact count of 13 values across 10 records cited by the review was not independently recalculated here; the defect mechanism is confirmed.

**Decision:** do not treat the historical 0.3E output as qualifier-complete. If corrected, create an explicit new revision with tests and updated downstream hashes; do not silently overwrite history.

### Phase 0.3O geometry is derived

Phase_0_3O/phase03o_visual_spec.py computes weak components, topological layers, ranks, then:
- x = 120 + layer * 190
- y = 110 + component * 190 + rank * 68

Those positions are derivable from the graph and layout algorithm.

**Decision:** encoding those coordinates alone is not justified. A future U experiment must encode non-derivable geometry or serve a defined natural-image task.

### Phase 0.3R cap reporting

Phase_0_3R/phase03r_detect_lines.py stops after selecting max_peaks and sets peak_limit_reached when selected count reaches the cap. It does not count eligible omitted candidates. Endpoints are rounded to two decimals.

**Decision:** keep O–R frozen. Correct cap accounting only if a downstream consumer needs completeness. Rounded Hough coordinates are not exact codec geometry.

### Phase 0.3N defaults

Its CLI defaults use Windows-style relative paths. The current manifest passes explicit paths and bypasses them. Low-priority portability fix when touched, not a reason to delay S.

### GitHub Actions

The current workflow:
- runs on manual dispatch or pushes changing phase manifests;
- has no pull-request trigger and does not run on code/test-only changes;
- expects one changed manifest per push;
- uses contents: write and commits selected-phase outputs;
- records log/output hashes but not declared inputs or manifest/command identity;
- interpolates the dispatch phase in shell before validation;
- uses a push concurrency key based on commit SHA rather than a per-phase lock.

The output-only bot commit does not trigger itself under current path filters because those filters match manifests only. The review's loop diagnosis is inaccurate. However, runs from different commits can race and the committed output is not accompanied by full tested-input metadata.

**Decision:** retain one-phase execution; add read-only PR validation for changed code/tests/manifests; pass dispatch input through an environment variable; serialize execution by phase; record manifest/command and input hashes; and promote generated outputs explicitly.

### Review claims not independently reproduced

Still reviewer-reported:
- 14/15 local phase suites passing and 0.3G import failure;
- 193-test all-phase total;
- 75.5% string-table / 48% prose byte breakdown;
- lean registry result of 1,904 B versus 2,480 B;
- LogHub percentages and 26% prose-template coverage;
- exact missing qualifier count;
- exact share of Hough votes due to a particular line.

Phase 0 and 0.2 sizes are valid for their committed artifacts/settings, not universal evidence that all structured representations lose. The lean-registry result is worth reproducing, not accepting without the supporting files and commands.

## 5. Appropriate role for templates.py

The script tokenizes words/separators, groups only equal-token-count lines, greedily turns differing positions into single-token wildcards, stores unmatched lines verbatim, and decodes template IDs plus slot columns.

A synthetic smoke test confirmed that three same-shape training lines yield one template and two matching held-out lines reconstruct exactly. A longer line remains a raw residual. This is a constructed fixture, not a real-corpus performance result.

Limitations:
1. Equal token count is required.
2. Wildcards capture a single token, not variable-length/multiword spans.
3. Greedy clustering is order-dependent.
4. Exact whole-line repetition is mixed with generalized templates.
5. XZ(full) - XZ(train) is not the independent held-out compressed size.
6. Held-out payload cost omits the learned model.
7. Full-corpus templates are trained on the same input they encode.
8. Model-cost serialization settings differ.
9. Assertions are used for reconstruction.
10. Malformed slot/model/resource errors are not formally specified.
11. It is a UTF-8 text codec, not arbitrary bytes.
12. Input corpora/hashes/logs required to reproduce the old table are absent.

**Decision:** keep it as a simple baseline comparator, not an accepted compressor or mandatory E001 gate. It may be included in a later 0.3V benchmark. Variable-length slots and grammar induction can be additional variants, with all model/residual/dictionary/header/sharing costs counted.

The review's thresholds (10% on logs, 50% prose coverage, 5% saving) are suggestions, not evidence-derived requirements. Set practical thresholds after the target corpus and baseline variance are measured; always publish raw totals.

## 6. Fair experimental accounting

Keep three experiments separate:
1. **Exact text compression:** byte-identical input/output including encoding and line endings.
2. **Structured knowledge encoding:** same selected machine-readable fields and metadata on both sides, with mapping and omissions declared.
3. **Natural-image representation/carrier:** state whether the image is transmitted, pre-shared, or part of a codebook; count bindings, metadata, residuals, and decoder requirements.

Every pattern result should report raw bytes, XZ, Zstandard, one relevant grammar baseline, full model/dictionary/schema/header size, references, slot values, residuals, sharing population, total/amortized cost, held-out coverage, exact reconstruction, runtime, and memory.

Do not estimate standalone held-out XZ as XZ(full) - XZ(train). Compress held-out bytes independently or implement a clearly specified shared-dictionary protocol.

## 7. Four research scorecards

| Scorecard | Deterministic measure |
|---|---|
| **Knowledge fidelity** | Compare selected machine-readable source fields with canonical fields under a declared mapping; list unmapped fields |
| **Learning efficiency** | Training-size curves, model/pattern growth, held-out coverage, residuals, marginal bits per new record, break-even |
| **Visual usefulness** | Machine-run retrieval/addressing/robustness task versus graph IDs, hashes, synthetic markers, and simple alternatives |
| **Storage efficiency** | Full-cost comparison against equivalent information using XZ, Zstandard, and applicable grammar/structured-data methods |

Exact decoding, provenance verification, and corruption checks are mandatory technical gates below these scorecards, not extra research dimensions. Serializer round-trip proves fidelity to the supplied object, not source-to-capsule fidelity.

For arbitrary prose, semantic correctness remains unmeasured without a deterministic machine-readable reference. Do not substitute human annotation or LLMs.

## 8. Prior art: references, not dependencies

- **Wikidata:** a small frozen JSON subset can provide deterministic statement/qualifier/reference fixtures. Official documentation recommends JSON and notes that “truthy” RDF exports omit qualifiers and references. Do not start with the huge full dump. [Database download](https://www.wikidata.org/wiki/Wikidata:Database_download) · [Qualifiers](https://www.wikidata.org/wiki/Help:Qualifiers/en).
- **PROV-O:** a W3C vocabulary/reference for provenance relations, not necessarily the internal schema. [W3C PROV-O](https://www.w3.org/TR/prov-o/).
- **Nanopublications:** assertion, provenance, publication-info, and head graphs provide a useful claim/provenance model, not a requirement to convert to RDF. [Guidelines](https://nanopub.net/docs/guidelines/).
- **RDF HDT:** compact graph format separating header, dictionary, triples; useful prior art/baseline, not a drop-in Knowledge Capsule. [HDT overview](https://www.rdfhdt.org/what-is-hdt/) · [Binary format](https://www.rdfhdt.org/hdt-binary-format/).
- **Sequitur and Re-Pair:** established grammar induction/compression and appropriate baselines for custom pattern learners. [Sequitur](https://arxiv.org/abs/cs/9709102) · [Re-Pair](https://arxiv.org/abs/1704.08558).

## 9. Selected next-step order

This is the recommended direction after Step 1. It is not an implementation result and has not changed the active roadmap.

1. **0.3S — minimal canonical schema and parser/validator.** Define Phase 0/0.2 record types, namespaces, typed references/roles, quantities/units, polarity, uncertainty, modality, time/scope, unresolved states, deterministic serialization, stable errors, migration fixtures, and mutation tests for existing query/qualifier defects.
2. **0.3T — bounded source snapshots and locators.** Store actual small source bytes or explicit excerpt bundles, digest scope, encoding, offsets, and locators; no crawler.
3. **0.3V — knowledge-pattern/full-cost benchmark.** Test repeated canonical claims/subgraphs and registry reuse over frozen structured-source samples. Include templates.py only as an optional text comparator. Compare XZ, Zstandard, a grammar method, and HDT where appropriate.
4. **0.3W — independent decoder/conformance.** Verify canonical equality, typed values, references, corruption, and compatibility through a separate implementation.
5. **0.3X — integrated Phase 0 gate.** Report four dimensions separately and make track-specific continue/stop decisions.
6. **0.3U — deferred.** Re-open only if it encodes geometry/features not derivable from the graph or has a defined natural-image task with decoder and cost baseline.

Main Phases 1/2 should expand accepted S/T models. Main Phase 3 acquisition remains separate from Phase 4 pattern discovery. Phase 5 waits for useful patterns and exact visual decoding. Phase 6 remains conditional but preserves the natural-image ambition. Phase 7 keeps Unique Number Formulas as candidates and requires measured bit savings against field-aware/entropy methods.

## 10. Exclusions

The active method excludes human annotation, adjudication, manual correction loops, human-participant usability studies, LLMs, embeddings, and neural extractors. Machine-readable structured-source checks, exact decoders, automatic pattern learning, corruption tests, and machine-run retrieval/robustness tasks remain available.

## 11. Step 1 conclusion

**The better next step is 0.3S, not an E001-first detour.** The schema is the current dependency bottleneck. After that, source provenance and knowledge-pattern reuse can be measured against a stable object. templates.py remains a comparator, not the project's primary path. Geometry, visual symbols, and natural-image experiments should proceed only when they encode non-derivable information and have a defined task and decoder.

No roadmap or implementation change is implied by this assessment. Step 2 should decide whether to update the roadmap and implement only the selected next phase.
