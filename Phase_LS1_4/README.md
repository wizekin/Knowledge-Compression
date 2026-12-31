# LS-1.4 — Frozen licensed machine-labelled WSD benchmark

## Purpose

Compare the existing LS-1.2 and LS-1.3 sense-ranking heuristics on exactly the same reproducible examples. This is a benchmark-construction and evaluation phase; it does not change either algorithm.

## Source and licence

- Resource: Open English WordNet 2026 core, release \`2026-edition\`.
- Exact source archive SHA-256: \`8a53511788bc8c93192bb4abb27a9a0bc257cebe09bfece2a1f6b364d350fb20\`.
- Source release: https://github.com/globalwordnet/english-wordnet/releases/tag/2026-edition
- Licence: CC BY 4.0, with the underlying Princeton WordNet licence also applying.
- Required attribution: Princeton WordNet and the Open English WordNet Team.
- Source project explicitly describes OEWN as a curated lexical network and documents its licence. See the source README and licence linked above.

The existing LS-1 import verifies the exact archive digest before creating the SQLite database. The benchmark builder refuses a database whose source hash or resource identity differs from the pinned release.

## How the labels are assigned

This benchmark uses **machine-assigned, source-derived weak labels**, not human annotations:

1. Extract each double-quoted example span from a synset's WNDB gloss.
2. Find single-token lemma members of that same synset that occur in the example.
3. Keep an occurrence only if LS-1's lexicon lookup for the surface token includes the parent synset.
4. Assign that parent synset ID as the gold label.
5. Generate a stable instance ID from the source synset, exact example, target lemma and target character offset; sort by that ID.
6. Keep up to 100 instances in each part-of-speech × ambiguity stratum (single-sense/polysemous), selected by ascending stable ID, to bound evaluation cost while preserving deterministic balance. The manifest records both the eligible pre-sampling count and the final frozen count.

Thus, the example-to-sense relationship is inherited from the resource's own example-to-synset association. It is not independently adjudicated. The builder writes a JSONL dataset and a manifest containing the exact dataset SHA-256, source digest, counts and selection rules. Re-running against the same pinned source and code produces the same frozen dataset.

No human annotation, correction, adjudication or LLM-generated labels are used.

## Evaluation protocol

- Run LS-1.2 and LS-1.3 on the same instance text and exact target character span.
- **Prevent direct example leakage:** before scoring, remove all double-quoted example spans from every candidate sense gloss. Retain the definition text and same-synset members. The benchmark targets are extracted from those quoted spans, so leaving them in the candidate gloss would expose the test sentence verbatim to the gold sense. This is a benchmark-only input wrapper; the LS-1.2 and LS-1.3 scoring rules, weights and thresholds remain unchanged.
- Keep both systems' current thresholds and weights unchanged; no tuning on this benchmark.
- Report total examples, selected decisions, coverage, abstention count, selective accuracy and accuracy with abstentions counted wrong, with Wilson 95% intervals.
- Report paired selection/decision counts and prediction agreement between LS-1.2 and LS-1.3; no significance test is claimed.
- Break down by POS, single-sense/polysemous target and LS-1.3's predicted target-role hypotheses.
- Include up to 100 error/abstention records per system for diagnosis.
- Use the same source database and gold labels for both systems.

The role breakdown is a diagnostic stratum based on LS-1.3's own hypotheses; it is not independent grammatical gold. The final sample is capped at 100 instances per POS × ambiguity stratum (at most 800 total), selected deterministically by instance ID.

## Important limitations

This is an intrinsic benchmark derived from OEWN itself, not an independently authored natural-language corpus. The gloss definitions used by the systems and the examples/labels come from the same resource, so source overlap and construction bias are expected. A quoted example may be short, artificial, dated or unrepresentative. The labels only express the source's synset attachment, not an independently established interpretation of the example in all contexts.

The benchmark therefore tests controlled behavior against machine-inherited lexical-resource labels, with direct quoted-example leakage removed from candidate gloss signatures. It cannot establish broad real-world WSD accuracy, semantic understanding, compositional correctness or human agreement. A separate Wikipedia entity-disambiguation benchmark was later frozen in [LS-EVAL-1](../Phase_LS_EVAL_1/README.md), but it is a different task and is not substituted for WSD. A stronger external WSD evaluation still requires a separately licensed, WSD-compatible corpus with machine labels of known provenance.

## Run

From repository root, after building the pinned LS-1 database:

\`\`\`bash
python -m unittest discover -s Phase_LS1_4/tests -v
python Phase_LS1_4/build_benchmark.py --database Phase_LS1_1/output/lexicon.sqlite --output-dir Phase_LS1_4/output
python Phase_LS1_4/evaluate_benchmark.py --database Phase_LS1_1/output/lexicon.sqlite --benchmark Phase_LS1_4/output/benchmark.jsonl --output Phase_LS1_4/output/evaluation.json
\`\`\`

The GitHub Actions workflow builds the exact pinned database, creates the frozen dataset and manifest, runs both systems, and uploads the benchmark and evaluation outputs as a run-specific artifact.

## Connection to the natural-image carrier objective

A reliable lexical-semantic benchmark is upstream of the project's visual-carrier goal: if different word senses and predicate roles cannot be distinguished consistently, mapping them to mathematical patterns or image structures risks encoding the wrong knowledge. This phase measures only lexical sense selection. It does not encode the benchmark into PBM or natural images, decode images, or demonstrate visual usefulness.
