# Research Gates, Acceptance, and Integrity Rules

## Four independent scorecards

| Dimension | Measure | Evidence examples |
|---|---|---|
| Knowledge fidelity | Preservation of claims, roles, qualifiers, provenance, and context | Canonical equality, queries, negative fixtures, reference checks |
| Learning efficiency | Reduction in correction/review effort without more errors | Corrections per document, unresolved cases, false interpretations, approved rules |
| Visual usefulness | Improvement in a named task | Retrieval time, comparison errors, recognition stability, navigation performance |
| Storage efficiency | Complete cost against equivalent information | Stream bytes/bits, compression baseline, dictionaries, schemas, metadata, residuals |

Use pass, partial, fail, or not measured. Do not collapse these into one accuracy or compression score.

## Phase completion gate

A phase is not complete merely because its folder exists, tests pass, or a script exits successfully. Inspect:

1. Inputs, exact file paths, schema versions, and source hashes.
2. Phase-specific tests under the standard-library unittest policy.
3. Actual execution against declared inputs.
4. Outputs for parseability, determinism, and consistency with the report.
5. Hashes and references recomputed from actual bytes.
6. Unresolved, unsupported, and truncated cases.
7. Conclusions limited to what data and tests establish.

Distinguish CI-observed results from historical or user-reported results.

## Required distinctions

- Structural validity is not semantic correctness.
- Source support is not automatically source truth.
- Different URLs do not prove source independence.
- Same-author annotation agreement is not independent accuracy.
- A development rule match is not general language understanding.
- Geometric line detection is not object recognition.
- Pixel components are not semantic graph nodes.
- PBM byte recovery is not natural-image knowledge recovery.
- Injective encoding is not necessarily compact.
- A payload excluding dictionaries or decoder resources is not a fair compression result.

## Visual experiment reporting

Every visual report states whether the input is synthetic or natural; exact input provenance; whether sidecar/source-model data reaches the analyser; which outputs are measurements versus hypotheses; thresholds/caps/truncation; and whether the original structure is actually decoded.

For 0.3R, the configured Hough cap was reached. The 80 selected peaks and 79 peaks with segments are not an exhaustive inventory.

## Compression accounting

Report original bytes, equivalent baseline, payload bytes, shared schema/dictionary/codebook, metadata, references, residuals, decoder-resource assumptions, compression settings, version, and exact decoded equality. Include raw and compressed baselines.

## Provenance

Hash the actual bytes identified by the manifest. State whether the digest covers a whole source, snapshot, excerpt bundle, evidence span, or canonical record. A digest proves identity of hashed bytes, not source accuracy or independence.

## Independent annotation

Independent human annotation is not a required gate. Use automated structural/provenance alternatives and label their limits honestly. If an accuracy claim requires a separate oracle, document its creation and independence; never manufacture independence through automated relabelling.

## Stop/go discipline

Before implementation, state the problem, expected advantage, baseline, inputs, outputs, tests, and abandonment condition. If the advantage is not observed, record the negative result and modify or stop that branch.
