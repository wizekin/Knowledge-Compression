# LS-1.11 — Source-qualified primary benchmark

## Research question

Can the LS-1.10 three-source candidate support a defensible primary machine-labelled benchmark when one source fails the predeclared held-out yield gates?

## Evidence motivating the phase

The completed LS-1.10 production run (Actions run 53147688956) produced 874,850 candidate pairs:

| Source | Candidate pairs | Held-out test lemmas | Positive test pairs | Negative test pairs | Decision |
|---|---:|---:|---:|---:|---|
| DANTE | 864,354 | 1,776 | 41,428 | 41,428 | Qualifies |
| Simple English Wiktionary/Wiktextract | 10,402 | 140 | 519 | 519 | Qualifies |
| Wikidata Lexemes | 94 | 1 | 1 | 1 | Supplementary only |

The original LS-1.10 three-source freeze gate correctly returned candidate_not_frozen. LS-1.11 does not lower that gate. It applies the same minimums independently and freezes a narrower primary benchmark only from sources that meet them.

## Post-merge production result — 1 January 2027

Production Actions run 53154059966 completed successfully. Artifact `LS-1.11-source-qualified-benchmark` (artifact ID 18407464625; archive SHA-256 `c2d337f3e1cbfce34f66d2e01025cccb3cbb1ebbdf40ff0eb38a136e538c19f9`) contains the rebuilt candidate, qualification report, primary benchmark, supplementary Wikidata rows, source snapshots, and license evidence.

The actual primary benchmark is frozen with 874,756 rows and SHA-256 `4312cdec5feeb6f2856af22a88d616ce55a430387617df24cc6f3e783870673e`. It contains exactly the two independently qualifying sources:

| Source | Primary pairs | Test pairs | Positive / negative test | Test lemmas | Decision |
|---|---:|---:|---:|---:|---|
| DANTE | 864,354 | 82,856 | 41,428 / 41,428 | 1,776 | Primary |
| Simple English Wiktionary/Wiktextract | 10,402 | 1,038 | 519 / 519 | 140 | Primary |
| Wikidata Lexemes | 0 | 0 | — | — | Supplementary only |

Wikidata's 94 candidate pairs (one positive and one negative test pair, one test lemma) are retained in `ls111/supplementary/wikidata-lexemes.jsonl` and excluded from the primary. The original LS-1.10 three-source candidate remains `candidate_not_frozen`; LS-1.11 does not relax its gates.

Independent artifact inspection recomputed the primary SHA-256 and all 874,756 rows. It found no duplicate pair IDs, label/sense-ID mismatches, label-method mismatches, missing two-item evidence/source-record references, identical sentence pairs, or cross-split lemma leakage. Per-source train/validation/test labels and the required held-out pair/lemma minimums were present. Source-specific license metadata is preserved: DANTE CC-BY-4.0; Wiktionary CC-BY-SA-4.0 and GFDL terms. This is an artifact-integrity and qualification result, not semantic-performance evidence.

## Method

1. Verify the LS-1.10 candidate SHA-256, candidate manifest format/status, exact source-registry SHA-256, and normalized-source provenance hash.
2. Stream-validate every candidate row: unique pair IDs, registered source family and source-specific license, binary label agreement with the two explicit sense IDs, evidence/source-record links, and non-empty distinct sentences.
3. Verify that each lemma appears in exactly one split across all sources.
4. Recompute source-by-split positive/negative pair counts and distinct lemma counts from actual candidate rows.
5. Include every source independently meeting the existing LS-1.10 gates: both labels in train/validation/test, at least 30 held-out pairs per label, and at least 10 held-out test lemmas.
6. Require at least two qualifying source families. If fewer qualify, fail closed.
7. Keep all underqualified source rows in separate supplementary JSONL files, excluded from primary evaluation and pooled scores.
8. Preserve source-specific licenses and attribution; no blanket aggregate license.

## Scope and interpretation

The primary benchmark is expected to contain DANTE and Simple English Wiktionary if the production counts reproduce. Wikidata Lexemes remains separate because its observed snapshot is too small for this task's declared test minimums. This is not a claim that Wikidata is generally poor; it is a statement about this snapshot and this task's usable pair yield.

The task remains source-inventory same/different-sense discrimination. It does not establish broad semantic understanding, compositional interpretation, or independence of all underlying lexicographic evidence. DANTE sense IDs remain project-generated structural IDs.

## Outputs

- primary benchmark JSONL containing only independently qualifying sources;
- separate supplementary JSONL for every underqualified source;
- qualification report with per-source counts, gate decisions, hashes, provenance, split policy, and limitations.

## Local validation

```bash
python -m py_compile Phase_LS1_11/*.py
python -m unittest discover -s Phase_LS1_11/tests -v
```

All tests use standard-library unittest; pytest is not used. LS-1.11 Actions run 53151576846 passed 8/8 fixture tests. Repository-wide run 53151576840 passed 48/48 unittest suites, compiled 162 Python files, validated 36 manifests, and passed 140/140 frozen hard tests. Pull-request CI runs fixtures only. The production workflow reacquires source snapshots, rebuilds the LS-1.10 candidate, and runs the LS-1.11 qualification step after merge.
