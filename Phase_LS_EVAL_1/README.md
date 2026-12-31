# LS-EVAL-1 — Diversified Evaluation Foundation

## Purpose
Create a reproducible evaluation system before further LS model development. This phase preserves LS-1.2 through LS-1.6 and does not claim that any model improved.

## Protocol
- Assign whole source documents to development/validation/held-out test using a recorded SHA-256 seed rule (70/15/15).
- Randomize within source × domain × split × ambiguity × length strata using a recorded seed and stable instance IDs.
- Record exact input hashes, license, attribution, revision, label origin/method, split policy and frozen dataset hash.
- Audit exact duplicates, token 5-gram near-duplicates, document leakage, and optional prior-phase dataset overlap.
- Emit leave-one-source-out fold definitions when multiple sources exist; a fold plan is not a completed evaluation.
- Report metrics by source, domain, ambiguity, length and split; include coverage, abstention, selective/all-instance accuracy, Wilson 95% intervals, a deterministic uniform-random candidate baseline and exact paired McNemar comparison.
- Machine-inherited labels are weak labels. No project human annotation/adjudication, LLM labels, embeddings or neural extractors.

## Source/task separation
- OEWN 2026: retain the existing 800-case LS-1.4 benchmark as historical intrinsic development evidence only; it is not independent of LS-1.2–LS-1.6.
- English Wikipedia: capture exact article revisions and derive weak entity-disambiguation labels from internal link destinations. This is a separate entity-disambiguation task, not WordNet WSD. Link destinations inherit editorial choices.
- Wikidata: registered as a CC0 structured-data candidate track; its adapter is not yet implemented and must not be mixed into contextual WSD scores.

## Commands
    python -m unittest discover -s Phase_LS_EVAL_1/tests -v
    python Phase_LS_EVAL_1/capture_wikipedia.py --config Phase_LS_EVAL_1/config/wikipedia_pages.json --output Phase_LS_EVAL_1/output/wikipedia/snapshots.jsonl
    python Phase_LS_EVAL_1/wikipedia_link_adapter.py --snapshots Phase_LS_EVAL_1/output/wikipedia/snapshots.jsonl --output Phase_LS_EVAL_1/output/wikipedia/records.jsonl
    python Phase_LS_EVAL_1/benchmark_foundation.py --input Phase_LS_EVAL_1/output/wikipedia/records.jsonl --output-dir Phase_LS_EVAL_1/output/frozen_benchmark --seed 20261231 --max-per-stratum 100 --min-ambiguous 1 --min-held-out 1 --min-domains 3

Use repeated --prior-dataset arguments to check cross-phase overlap. A prior manifest alone cannot prove non-overlap. Prediction JSONL rows contain id and prediction (or null for abstention); use evaluate_predictions.py to produce the report.

## Freeze and limitations
The first capture resolves titles to current revisions, so it is time-dependent. The initial pull-request capture uploaded the exact raw snapshot, derived records, benchmark and manifests as an artifact. Future pull-request runs execute deterministic tests only; a new capture requires an explicit workflow dispatch with capture_wikipedia enabled. The snapshot and capture manifest are the frozen source inputs. Reuse that artifact rather than recapturing when reproducing a benchmark.

The Wikipedia track is entity disambiguation, not WSD, and cannot directly re-score LS-1.2–LS-1.6. An independent WSD-compatible corpus/adapter remains required. The page list is only a seed list; capture is rejected if the resulting sample lacks at least one ambiguous case, one held-out example or three domains. Weak link labels are not ground truth. The registered Wikidata track is not implemented. Near-duplicate detection cannot prove absence of paraphrase leakage.

## Project connection
This is an evidence-quality gate before representing meaning as reusable mathematical structures and eventual natural-image carriers. It does not encode/decode PBM or establish visual usefulness, semantic understanding or compression advantage.
