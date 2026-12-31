# Research Gates, Acceptance, and Integrity Rules

## 1. Five separate scorecards

| Dimension | Operational measure | What is not sufficient |
|---|---|---|
| Knowledge-field fidelity | Exact comparison between selected machine-readable source fields and the canonical records produced by a declared mapping | Capsule serialize/decode equality |
| Exact decoding | Byte-for-byte text reconstruction or exact canonical-object reconstruction by an independent decoder | A successful encoder run |
| Automatic reuse efficiency | Held-out template coverage, residual rate, model growth, marginal bits per new item, and amortized total cost | Counting repeated strings or carrying review items forward |
| Storage efficiency | Full encoded cost against equivalent information under declared XZ, Zstandard, and grammar baselines | Payload-only savings |
| Visual usefulness | Measured improvement on a named task over IDs, graphs, or synthetic alternatives | Generating a PBM or detecting geometric lines |

A scorecard may be pass, partial, fail, or not measured. Do not collapse them into one accuracy or compression score.

## 2. Phase completion gate

A phase is not complete merely because its folder exists, tests pass, or a command exits successfully. Verify:
1. Declared inputs, exact file paths, schema versions, and checksums.
2. Phase-specific tests under standard-library `unittest`.
3. Actual execution against those inputs.
4. Generated files are parseable, deterministic where required, and consistent with reports.
5. Input and output hashes are recomputed from actual bytes.
6. Unsupported, residual, ambiguous, and truncated cases are listed.
7. Conclusions do not exceed what the tests/data establish.

Distinguish CI-observed results, repository artifacts, and user-reported outcomes.

## 3. Deterministic validation without human or LLM gates

The active project workflow does not require or use human annotation, manual adjudication, human correction loops, LLMs, embeddings, or neural models.

Where a field-level reference is necessary, prefer machine-readable structured sources whose relevant fields can be extracted and compared deterministically. That verifies the declared transformation and field preservation only. It does not establish that a source is true or that a system understands arbitrary prose.

For free-form text, exact reconstruction is a reliable test of losslessness for the text stream. It is not a semantic interpretation score.

## 4. Required distinctions

- Structural validity is not source truth.
- Source support is not automatically logical entailment.
- Different URLs do not prove source independence.
- Same-author agreement is not independent accuracy; do not use annotation agreement as a gate.
- A development-rule match is not general prose understanding.
- Geometric line detection is not object recognition.
- Pixel components are not semantic graph nodes.
- PBM byte recovery is not natural-image knowledge recovery.
- An injective encoding is not necessarily compact.
- A small payload excluding its model, schema, dictionary, or required decoder resources is not a fair compression result.
- Exact canonical round-trip does not test source-to-capsule fidelity.

## 5. Pattern-learning experiment reporting

Every pattern-learning run must record:
- Corpus name/version/license and exact input hash.
- Train/held-out split policy and split hashes.
- Tokenization and normalization rules.
- Pattern learner/version and parameters.
- Held-out coverage, raw residual rate, and exact reconstruction result.
- Number/size of learned patterns and how they grow with training data.
- Model, dictionary, slot, residual, schema, header, and shared-resource bytes.
- Total and amortized cost, with the sharing population stated.
- XZ/Zstandard/grammar baseline versions and settings.
- Runtime and peak memory.
- Domain boundaries and known failure cases.

Do not compare `xz(full) - xz(train)` with a held-out template payload as though it were the standalone held-out XZ size.

## 6. Compression accounting

Report equivalent information on both sides. For semantic/structured compression, distinguish review commentary from the represented claims and fields; do not remove data from one side but leave it on the other.

At minimum report raw bytes, compressed baseline bytes, payload, learned model, code tables, dictionaries, metadata, references, residuals, and decoder assumptions. State whether each shared component is transmitted, preinstalled, or amortized across a declared number of files.

Use a grammar-based baseline (for example Re-Pair or Sequitur) when claiming that automatic pattern reuse provides an advantage over generic compression.

## 7. Provenance and source integrity

Hash the bytes actually declared by the manifest. Identify whether the digest covers a full source, snapshot, excerpt bundle, evidence span, or canonical record. Preserve revisions as new snapshots. A digest proves byte identity, not truth or independence.

## 8. Visual experiment reporting

Every visual report states whether input is synthetic or natural, its exact provenance, whether sidecar/model data reaches the analyser, the measurements vs hypotheses, thresholds and caps, and whether a decoder actually reconstructs the source structure.

For 0.3R, the current cap flag must be corrected to count omitted unsuppressed candidates before any completeness statement is allowed. Its rounded endpoints are not exact codec coordinates.

## 9. Stop/go discipline

Before implementation, state the question, baseline, inputs, outputs, tests, cost accounting, and abandonment condition. Keep O–R frozen unless a new geometry experiment has a specific, predeclared objective. If the expected advantage is absent, preserve the negative result and stop or narrow the claim.

## 9. Lexical-semantic evaluation diversification

The LS evaluation protocol separates dataset construction from model development and keeps task definitions explicit.

- Maintain distinct development, validation and held-out test partitions. Assign whole source documents—not individual sentences or mentions—to splits using a recorded deterministic seed/hash rule.
- Randomize examples reproducibly within declared source, domain, ambiguity, length and other relevant strata. Record seeds, source revision IDs, licences, attributions, dataset hashes and sampling rules.
- Audit exact duplicates, near-duplicate contexts, document leakage and overlap with earlier phase datasets. A detector's zero findings do not prove that semantic/paraphrase leakage is impossible; report the detector and its limitations.
- Use independent sources where possible. Cross-source evaluation is stronger evidence than repeatedly reusing one source, but source differences and label definitions must be retained rather than collapsed.
- Keep task types separate. Word-sense disambiguation (WSD) and entity disambiguation are not interchangeable; a Wikipedia link target is not a WordNet synset label.
- Machine-inherited labels must identify their upstream editorial or structured-source origin. They are weak labels unless the source contract supports a stronger claim. No human annotation/adjudication, LLM labels, embeddings or neural extractors are required.
- Report coverage, abstention, selective and all-instance accuracy, source/domain/ambiguity/length breakdowns, confidence intervals, baselines and paired comparisons where the prediction design supports them.
- Do not tune thresholds or features against the held-out set. Preserve historical benchmarks as development evidence once repeatedly consulted; do not call them untouched final tests.

### LS-1.4 and LS-EVAL-1 application

The 800-example OEWN benchmark is intrinsic WSD evidence derived from the same lexical resource used by LS-1.2–LS-1.6. Its quoted example spans are removed from candidate glosses, but broader source overlap and construction bias remain.

The 2,897-example Wikipedia benchmark is a separate weakly labelled entity-disambiguation task. It has 26 revision-pinned pages, 447 ambiguous candidate sets, 204 held-out examples and 10 domains. It has not yet been used to score a model and cannot directly re-score the OEWN WSD systems.

Before LS-1.7, obtain an independent licensed WSD-compatible source, freeze document-level splits and evaluate the existing systems without tuning on the held-out set. If no suitable source is available, report the limitation rather than substituting an incompatible task.

