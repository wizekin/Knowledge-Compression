"""Build source-held-out and adversarial lexical-semantic slices from frozen LS-1.11 data.

This phase never creates semantic gold labels. Gold labels remain source sense-ID
identity from LS-1.11. Stress slices are selected using surface overlap and
training-split sense frequencies only; all prediction metrics use frozen LS-1.12
prediction files.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from Phase_LS1_12.evaluate_primary import (
    grouped, load_jsonl, metrics, mcnemar_exact, sha256_file, validate_primary,
)

FORMAT = "KC-LS113-GENERALIZATION-EVALUATION"
VERSION = "1.0.0"
SYSTEMS = (
    "ls12", "ls13", "ls15",
    "validation_global_majority", "validation_source_majority",
)
RARE_SENSE_MAX_TRAIN_PAIRS = 5
STRESS_SLICE_FRACTION = 0.10
TOKEN_RE = re.compile(r"[a-z0-9]+(?:['’][a-z0-9]+)?", re.I)


def normalized_tokens(text: str) -> set[str]:
    return {token.casefold().replace("’", "'") for token in TOKEN_RE.findall(text)}


def jaccard(left: str, right: str) -> float:
    a, b = normalized_tokens(left), normalized_tokens(right)
    union = a | b
    return len(a & b) / len(union) if union else 1.0


def stable_tail(rows: list[dict], *, largest: bool, fraction: float) -> list[dict]:
    if not rows:
        return []
    count = max(1, math.ceil(len(rows) * fraction))
    ranked = sorted(
        rows,
        key=lambda row: (
            -row["surface_jaccard"] if largest else row["surface_jaccard"],
            hashlib.sha256(str(row["id"]).encode("utf-8")).hexdigest(),
        ),
    )
    return ranked[:count]


def build_slices(rows: list[dict], seed: str = "KC-LS113-stress-slices-v1") -> dict[str, list[dict]]:
    """Return deterministic test-ID slices; labels are never modified."""
    train = [row for row in rows if row["split"] == "train"]
    test = [row for row in rows if row["split"] == "test"]
    sense_frequency: Counter[tuple[str, str, str]] = Counter()
    lemma_senses: dict[tuple[str, str], set[str]] = defaultdict(set)
    for row in train:
        source, lemma = row["source"], str(row["lemma"]).casefold()
        for sense in set(map(str, row["sense_ids"])):
            sense_frequency[(source, lemma, sense)] += 1
            lemma_senses[(source, lemma)].add(str(sense))

    enriched = []
    for row in test:
        item = dict(row)
        item["surface_jaccard"] = jaccard(row["sentence1"], row["sentence2"])
        source, lemma = row["source"], str(row["lemma"]).casefold()
        frequencies = [
            sense_frequency[(source, lemma, str(sense))]
            for sense in row["sense_ids"]
        ]
        item["training_sense_pair_frequency"] = frequencies
        item["training_sense_inventory_size"] = len(lemma_senses[(source, lemma)])
        enriched.append(item)

    negative = [r for r in enriched if r["label"] is False]
    positive = [r for r in enriched if r["label"] is True]
    slices: dict[str, list[dict]] = {
        "all_test": enriched,
        "rare_sense": [
            r for r in enriched
            if min(r["training_sense_pair_frequency"]) <= RARE_SENSE_MAX_TRAIN_PAIRS
        ],
        "polysemous_lemma": [
            r for r in enriched if r["training_sense_inventory_size"] > 1
        ],
        "high_overlap_different_sense": stable_tail(
            negative, largest=True, fraction=STRESS_SLICE_FRACTION
        ),
        "low_overlap_same_sense": stable_tail(
            positive, largest=False, fraction=STRESS_SLICE_FRACTION
        ),
    }
    for source in sorted({r["source"] for r in enriched}):
        slices[f"source_held_out__{source}"] = [
            r for r in enriched if r["source"] == source
        ]
    # A seed is recorded to make future randomized extensions versionable. Current
    # selection is deterministic by IDs and requires no random sampling.
    _ = seed
    return slices


def read_predictions(directory: Path, expected_ids: set[str]) -> dict[str, list[dict]]:
    predictions = {}
    for name in SYSTEMS:
        path = directory / f"{name}.jsonl"
        if not path.is_file():
            raise ValueError(f"Missing LS-1.12 prediction file: {path}")
        values = load_jsonl(path)
        actual_ids = [str(row.get("id", "")) for row in values]
        if len(actual_ids) != len(set(actual_ids)):
            raise ValueError(f"Duplicate prediction IDs in {path}")
        if set(actual_ids) != expected_ids:
            raise ValueError(f"Prediction IDs do not exactly match LS-1.11 test IDs: {name}")
        predictions[name] = values
    return predictions


def validate_prediction_rows(predictions: dict[str, list[dict]],
                            test_rows: list[dict]) -> None:
    benchmark_by_id = {str(row["id"]): row for row in test_rows}
    for system, values in predictions.items():
        for prediction in values:
            source_row = benchmark_by_id[str(prediction["id"])]
            if prediction.get("gold") is not source_row["label"]:
                raise ValueError(f"Prediction gold label mismatch: {system}/{prediction['id']}")
            for field in ("source", "lemma", "pos"):
                if str(prediction.get(field)) != str(source_row[field]):
                    raise ValueError(f"Prediction {field} mismatch: {system}/{prediction['id']}")
            value = prediction.get("prediction")
            if value is not True and value is not False and value is not None:
                raise ValueError(f"Invalid prediction value: {system}/{prediction['id']}")


def evaluate_slices(benchmark: Path, qualification_report: Path,
                    predictions_dir: Path, output_dir: Path,
                    seed: str = "KC-LS113-stress-slices-v1") -> dict:
    rows, qualification = validate_primary(benchmark, qualification_report)
    test_rows = [row for row in rows if row["split"] == "test"]
    test_ids = {str(row["id"]) for row in test_rows}
    predictions = read_predictions(predictions_dir, test_ids)
    validate_prediction_rows(predictions, test_rows)
    slices = build_slices(rows, seed)
    by_id = {
        name: {str(row["id"]): row for row in values}
        for name, values in predictions.items()
    }

    slice_reports = {}
    slice_membership = {}
    for slice_name, members in slices.items():
        ids = {str(row["id"]) for row in members}
        slice_membership[slice_name] = sorted(ids)
        system_reports = {}
        for system in SYSTEMS:
            selected = [row for row in predictions[system] if str(row["id"]) in ids]
            system_reports[system] = metrics(selected) if selected else {
                "instances": 0, "selected": 0, "abstentions": 0,
                "coverage": None, "selective_accuracy": None,
                "accuracy_all_abstentions_wrong": None,
            }
        paired = {}
        for i, left in enumerate(SYSTEMS):
            for right in SYSTEMS[i + 1:]:
                left_rows = [by_id[left][identifier] for identifier in sorted(ids)]
                right_rows = [by_id[right][identifier] for identifier in sorted(ids)]
                if ids:
                    paired[f"{left}_vs_{right}"] = mcnemar_exact(left_rows, right_rows)
        source_metrics = {
            system: {
                source: metrics([row for row in predictions[system]
                                 if str(row["id"]) in ids and row["source"] == source])
                for source in sorted({r["source"] for r in members})
            }
            for system in SYSTEMS
        }
        pos_metrics = {
            system: {
                pos: metrics([row for row in predictions[system]
                              if str(row["id"]) in ids and str(row["pos"]) == pos])
                for pos in sorted({str(r["pos"]) for r in members})
            }
            for system in SYSTEMS
        }
        slice_reports[slice_name] = {
            "instances": len(ids),
            "label_counts": {
                "same_sense": sum(r["label"] is True for r in members),
                "different_sense": sum(r["label"] is False for r in members),
            },
            "systems": system_reports,
            "by_source": source_metrics,
            "by_pos": pos_metrics,
            "paired_exact_mcnemar": paired,
        }

    report = {
        "format": FORMAT,
        "version": VERSION,
        "status": "completed_with_domain_gap",
        "benchmark": {
            "filename": benchmark.name,
            "sha256": sha256_file(benchmark),
            "test_instances": len(test_rows),
            "sources": qualification["primary_benchmark"]["sources"],
        },
        "prediction_inputs": {
            name: {"filename": f"{name}.jsonl",
                   "sha256": sha256_file(predictions_dir / f"{name}.jsonl")}
            for name in SYSTEMS
        },
        "slice_policy": {
            "rare_sense_maximum_training_pair_frequency": RARE_SENSE_MAX_TRAIN_PAIRS,
            "stress_slice_fraction": STRESS_SLICE_FRACTION,
            "stress_selection": "high token-set Jaccard among different-sense pairs; low token-set Jaccard among same-sense pairs; stable SHA-256 ID tie-break",
            "seed": seed,
            "gold_labels": "unchanged LS-1.11 source sense-ID equality labels",
            "no_test_tuning": True,
        },
        "slices": slice_reports,
        "slice_membership_sha256": {
            name: hashlib.sha256("\n".join(ids).encode("utf-8")).hexdigest()
            for name, ids in slice_membership.items()
        },
        "domain_evaluation": {
            "status": "not_available",
            "reason": (
                "LS-1.11 primary benchmark contains no licensed, source-attributed "
                "domain metadata. POS and source family are not relabelled as semantic domains."
            ),
        },
        "interpretation_limits": [
            "Source-held-out slices are zero-shot transfer evaluations; the evaluated LS methods are not trained on benchmark sources.",
            "High-overlap different-sense and low-overlap same-sense subsets are lexical-overlap stress tests, not newly authored adversarial examples.",
            "Rare-sense frequency is a benchmark training-pair count, not a publisher's true sense frequency.",
            "Polysemous-lemma status is derived from distinct source sense IDs in training rows; it does not identify grammatical construction ambiguity.",
            "No independently licensed domain labels are present, so cross-domain generalization is not measured in this run.",
            "No gold labels are generated, modified, or inferred by this phase; no human annotation, adjudication, or LLM-generated labels are used.",
            "Metrics are conditional on LS-1.11's machine-labelled source-sense task and retain its cross-inventory limitations.",
        ],
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "generalization_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (output_dir / "slice_membership.json").write_text(
        json.dumps(slice_membership, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--qualification-report", type=Path, required=True)
    parser.add_argument("--predictions-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--seed", default="KC-LS113-stress-slices-v1")
    args = parser.parse_args()
    report = evaluate_slices(args.benchmark, args.qualification_report,
                             args.predictions_dir, args.output_dir, args.seed)
    print(json.dumps({
        "status": report["status"],
        "benchmark": report["benchmark"],
        "domain_evaluation": report["domain_evaluation"],
        "slices": {name: value["instances"] for name, value in report["slices"].items()},
    }, indent=2))


if __name__ == "__main__":
    main()
