# LS-EVAL-1 — Implementation and Benchmark Results

**Status:** implementation and first frozen external benchmark completed. The benchmark is weakly labelled entity disambiguation, not WordNet WSD.

## Automated validation

- GitHub Actions run 52919562889: compileall passed and **19/19 standard-library unittest tests passed**.
- The capture, adapter, benchmark freeze, adequacy gates and artifact upload all passed in the same run.
- Full lexical regression run 52919562902: **115 tests passed** across Phase 3, LS-1.1–LS-1.6, LS-EVAL-1 and LS-1. The pinned OEWN download/import/audit, historical frozen WSD benchmark rebuild, LS-1.2/1.3/1.5/1.6 evaluations and Phase 3 integration also passed.
- Two additional consolidated PR validation runs, 52923743749 and 52923885213, both succeeded after documentation updates. Each passed **115/115 tests** and completed the pinned OEWN import/audit, benchmark rebuild, LS-1.2/1.3/1.5/1.6 evaluation, Phase 3 integration and artifact upload. The later integrated lexical artifact is ID `18312733093` (ZIP digest `ded6667861a8973299359c19ea4eeb805d5e9844a5760eb05969657826c6573f`, retained through 31 March 2027); this is the integrated lexical package, not the frozen Wikipedia capture artifact listed below. LS-EVAL-1's standalone test workflow run 52923743804 also passed compileall and 19/19 tests.
- No pytest, human annotation/adjudication, LLM labels, embeddings or neural extractors were used.

## Frozen source snapshot

- Source: English Wikipedia article revisions and internal-link destinations.
- 26 distinct page revisions captured; no configured pages were reported missing.
- Capture timestamp: 2026-12-31T06:57:05.882441+00:00.
- Snapshot SHA-256: b923e72aed856eeed60b3e5a6eac32402dc15b328d6c506b4c8227c9c7c0a075.
- Snapshot size: 2,177,485 bytes.
- License: CC BY-SA 4.0; page title, revision ID, revision URL and attribution are included per example.
- The source links are inherited editorial choices transformed into weak machine labels. They are not independent human gold.

## Extraction and frozen benchmark

- 6,529 internal-link mentions extracted.
- 965 non-prose/markup contexts filtered.
- 5,564 prose-context candidate records retained by the adapter.
- Stratified cap: at most 100 per source × domain × split × ambiguity × length stratum.
- Final frozen benchmark: **2,897 examples**.
- Ambiguous/polysemous candidate sets: **447** (15.4%); single-candidate cases: 2,450.
- Domains: **10** — astronomy 199, biology 542, chemistry 257, computer science 453, economics 213, engineering 213, geography 207, geology 134, music 244, technology 435.
- Document-level splits: development 2,226; validation 467; held-out test 204. The 70/15/15 rule is applied to source documents, so record proportions need not equal those percentages.
- Benchmark SHA-256: da499bd8d2211deae192e02c0045d72c16525da5a3a6c1145932177537ba76d2.
- Benchmark JSONL size: 3,383,280 bytes.
- Adapter records SHA-256: 1fcd0500e990c007054a1c422b3e2e12a7d435041187890c8212433d5a6d7f8b.

## Integrity audit

- Document split leaks: **0**.
- Exact normalized contexts shared across splits: **0**.
- Near-duplicate pairs at Jaccard ≥ 0.85: **0**.
- Identical target-instance duplicates removed: **0** in the final build.
- The manifest reports 678 same-context groups. These are generally distinct target mentions occurring in the same sentence; the target span and candidate/gold labels distinguish them, so they are not automatically treated as duplicate instances.
- The adequacy gates passed: at least one ambiguous case, one held-out example and three domains; observed 447, 204 and 10 respectively.

## Artifact

- GitHub Actions run: 52919562889.
- Artifact ID: 18310418635.
- Artifact name: ls-eval-1-wikipedia-frozen.
- ZIP SHA-256: f22b73eb1564893a6048066680c664f9f5a0c60bfd1ea6734f4182fb7ab239fe.
- ZIP size: 2,237,867 bytes.
- GitHub artifact retention expiry: 2027-03-31.
- The artifact contains the pinned source snapshot, capture manifest, derived adapter records, frozen benchmark JSONL and benchmark manifest.

## Interpretation and limitations

1. This is a single-source Wikipedia entity-disambiguation benchmark. The leave-one-source-out fold list is empty because only one compatible source is present; no cross-source generalization has been measured.
2. It is **not** a WordNet-compatible WSD benchmark and must not be used to directly re-score LS-1.2, LS-1.3, LS-1.5 or LS-1.6. An independent WSD-compatible source/adapter remains a gate before those comparisons and before LS-1.7.
3. Labels are inherited from Wikipedia's editorial internal links. The adapter does not create human annotations or independently verify link correctness.
4. The configured page set is a bounded seed corpus, not a representative sample of all English. Domain balance is descriptive and not population-representative.
5. The random-candidate baseline and metric evaluator are implemented, but no system prediction file has been evaluated on this benchmark; therefore no model accuracy or improvement is claimed.
6. Near-duplicate detection uses token 5-gram Jaccard and suppresses very high-frequency shingles; it cannot prove the absence of semantic/paraphrase leakage.
7. The benchmark is a machine-only evaluation artifact. It provides no human usability evidence and no evidence of natural-image encoding/decoding or compression advantage.

## Decision

LS-EVAL-1 establishes the evaluation machinery and one frozen, licensed, machine-labelled external task. Keep the existing OEWN benchmark as historical intrinsic WSD evidence. Before LS-1.7, add an independent WSD-compatible corpus and run source-separated evaluations; do not conflate entity disambiguation with word-sense disambiguation.
