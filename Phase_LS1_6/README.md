# LS-1.6 — Independent Lexical-Semantic Benchmark and Generalization Evaluation

## Benchmark-label policy

**Important:** WiC v1.0 and MCL-WiC contain upstream human-curated/manual labels. This phase does not create or adjudicate any labels, and all evaluation is fully automated, but these two sources are **not machine-labelled**. Their frozen result is a secondary external-reference benchmark, not the primary machine-labelled benchmark required by the project's evaluation policy. The source registry and frozen manifest mark them accordingly. A separate primary benchmark must use labels deterministically derived from independent machine-readable sense associations (with source provenance and overlap audits) before LS-1.6 can pass its full exit criteria.

## Research question

Do the LS-1 lexical methods generalize to independently curated contextual-meaning data, rather than only the OEWN-derived example/synset associations used in LS-1.4 and LS-1.5?

This phase separates binary Word-in-Context (WiC) discrimination from fine-grained WordNet WSD. A same/different-sense decision is useful evidence about contextual lexical meaning, but it is not a substitute for exact sense identification.

## Source selection and provenance

Candidate external sources selected for independent evaluation:

1. **WiC v1.0 (English)** — expert-curated binary same/different-meaning pairs, with official train/dev/test files and gold labels for test. License: CC BY-NC 4.0. Project page: https://pilehvar.github.io/wic/ . Dataset package: https://pilehvar.github.io/wic/package/WiC_dataset.zip . Paper: Pilehvar & Camacho-Collados (NAACL 2019), https://aclanthology.org/N19-1128/ .
2. **MCL-WiC (SemEval-2021 Task 2)** — English-English slice of a multilingual/cross-lingual benchmark explicitly designed not to depend on a fixed sense inventory. License: CC BY-NC 4.0. Official repository: https://github.com/SapienzaNLP/mcl-wic . Dataset archive: https://raw.githubusercontent.com/SapienzaNLP/mcl-wic/master/SemEval-2021_MCL-WiC_all-datasets.zip . Gold test labels: https://raw.githubusercontent.com/SapienzaNLP/mcl-wic/master/SemEval-2021_MCL-WiC_test-gold-data.zip . Paper: Martelli et al. (SemEval 2021), https://aclanthology.org/2021.semeval-1.3/ .

WiC provides expert-curated binary labels and official train/dev/test splits. MCL-WiC is explicitly inventory-independent and manually annotated upstream; its English-English task includes train/dev/test, with sentence pairs drawn from both the United Nations Parallel Corpus and Wikipedia, and labels justified using reputable dictionaries. Its target lexemes were selected with BabelNet. These sources are independent of the project's OEWN example-to-synset benchmark in annotation/task framing, but they are not asserted to be fully independent of all lexical resources or one another. The exact upstream archive hashes, split names, and license notices are computed by the importers and recorded in the manifest before the benchmark is frozen. Do not silently substitute a mirror or newer revision.

GrainWiC is not a primary independent source for this phase: its fine-grained subset is explicitly constructed from WordNet 3.1, and its coarse subset derives from CoarseWSD-20. It may be added later as a separately reported corroboration stratum, never merged into an “independent” headline score.

## Canonical input

The builder accepts normalized UTF-8 JSONL. Each row must contain:

```json
{"id":"wic-train-000001","source":"WiC-v1.0","domain":"general","split":"train","lemma":"bank","sentence1":"...","sentence2":"...","label":false}
```

Allowed split values: `train`, `development`, `validation`, `test`. Labels must be explicit booleans or unambiguous True/False values. Preserve official source split assignments; do not move, sample, or shuffle official test rows. Each row needs a globally unique ID. Optional target spans use `target1_start`, `target1_end`, `target2_start`, and `target2_end` character offsets.

Source-specific download/normalization adapters are deliberately separate from the canonical benchmark engine. Do not label raw data as normalized until its official schema and target offsets have been validated. The initial implementation provides official WiC v1.0 and MCL-WiC English-English archive adapters, deterministic canonicalization, archive and normalized-file hashes, split integrity checks, duplicate/leakage audit, metric computation, and paired tests. External LS model predictions and the final frozen benchmark are still pending.

## Build and evaluate

Download the official WiC v1.0 package and MCL-WiC `all-datasets` and `test-gold-data` archives from the URLs above. Keep the original archives unchanged and outside the Git repository; the importers record SHA-256 digests.

```powershell
python -m unittest discover -s Phase_LS1_6/tests -v
python Phase_LS1_6/import_wic.py --archive data/WiC_dataset.zip --output data/WiC.normalized.jsonl
python Phase_LS1_6/import_mcl_wic.py --data-archive data/MCL-WiC_all-datasets.zip --gold-archive data/MCL-WiC_test-gold-data.zip --output data/MCL-WiC.en-en.normalized.jsonl
python Phase_LS1_6/build_benchmark.py --input data/WiC.normalized.jsonl --input data/MCL-WiC.en-en.normalized.jsonl --source-registry Phase_LS1_6/source_registry.json --source-provenance data/WiC.normalized.jsonl.provenance.json --source-provenance data/MCL-WiC.en-en.normalized.jsonl.provenance.json --output Phase_LS1_6/output/benchmark.jsonl --manifest Phase_LS1_6/output/manifest.json
python Phase_LS1_6/freeze_benchmark.py --benchmark Phase_LS1_6/output/benchmark.jsonl --manifest Phase_LS1_6/output/manifest.json --source-registry Phase_LS1_6/source_registry.json --output Phase_LS1_6/output/frozen_manifest.json
python Phase_LS1_6/predict_ls16.py --database Phase_LS1_1/output/lexicon.sqlite --benchmark Phase_LS1_6/output/benchmark.jsonl --output-dir Phase_LS1_6/output/predictions
python Phase_LS1_6/evaluate_predictions.py --benchmark Phase_LS1_6/output/benchmark.jsonl --predictions Phase_LS1_6/output/predictions/ls12.jsonl --predictions Phase_LS1_6/output/predictions/ls13.jsonl --predictions Phase_LS1_6/output/predictions/ls15.jsonl --output Phase_LS1_6/output/evaluation.json
```

Prediction JSONL rows contain `id` and `prediction` (boolean or `null` for abstention). Every system must predict exactly the sealed test IDs; missing and extra predictions fail closed.

## Evaluation policy

- Development/train/validation labels may be used to select thresholds or majority baselines. Test labels may not be used for tuning.
- Preserve official test splits. Record exact source archive and normalized-file SHA-256 hashes, license, source version, conversion script version, seed (if any), and split counts.
- Detect exact duplicate sentence pairs across sources and splits. Detect high-overlap near duplicates sharing the same target lemma. Any cross-split leakage is a hard failure, not a warning to ignore.
- Report overall and per-source, per-domain, and per-lemma results. Report accuracy with Wilson 95% intervals, balanced accuracy, precision/recall/F1, and class counts.
- Compare each system with development-estimated global-majority and per-lemma-majority baselines. Use exact two-sided McNemar tests for paired correctness differences, including every LS-method pair; abstentions count as incorrect for all-instance paired testing.
- Report sources separately. Do not hide source-specific failure in a pooled average.
- No project human annotation, human adjudication, or human usability claim. Labels are inherited from the cited upstream datasets and must be described as such.
- A result on binary WiC is not a claim of full semantic understanding, general compositional semantics, factual truth, or fine-grained WSD accuracy.

## Current status

The official WiC and MCL-WiC archives were downloaded and normalized in CI. The combined external-reference candidate contains 17,466 pairs: 13,428 train, 1,638 validation, and 2,400 test. The normalized benchmark SHA-256 is `786c4d646e66a9719253485c2c3fb55c06a59d2173c2e92fd66ccd2b34fa28c8`; the audit found one exact duplicate group within WiC training, no near-duplicate pairs at the configured 0.90 threshold, and no cross-split leakage. The source registry marks both datasets as upstream human-annotated, so this frozen set is a secondary external reference, not the machine-labelled primary benchmark required by the project policy. The first end-to-end prediction attempt exposed source-span/tokenizer mismatches; the runner now converts these cases to explicit abstentions instead of guessing. Re-run and inspect the resulting model metrics before making any external generalization claim.
