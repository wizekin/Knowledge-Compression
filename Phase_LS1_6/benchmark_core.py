"""Frozen, source-aware evaluation primitives for LS-1.6.

Input rows are normalized records with: id, source, domain, split, lemma,
sentence1, sentence2, label. Labels are booleans or explicit True/False strings.
No model training or human annotation occurs in this module.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

FORMAT = "KC-LS16-BENCHMARK"
VERSION = "1.0.0"
SPLITS = {"train", "development", "validation", "test"}
_WS = re.compile(r"\s+")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: str | Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalize_text(value: str) -> str:
    return _WS.sub(" ", value.casefold()).strip()


def parse_label(value) -> bool:
    if isinstance(value, bool):
        return value
    if value in (1, "1", "true", "True", "T", "same", "SAME"):
        return True
    if value in (0, "0", "false", "False", "F", "different", "DIFFERENT"):
        return False
    raise ValueError(f"Unsupported binary label: {value!r}")


def load_jsonl(path: str | Path) -> list[dict]:
    rows = []
    with Path(path).open("r", encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{number}: invalid JSON: {exc}") from exc
    return rows


def canonicalize(rows: Iterable[dict]) -> list[dict]:
    output, seen_ids = [], set()
    required = ("id", "source", "domain", "split", "lemma", "sentence1", "sentence2", "label")
    for index, raw in enumerate(rows):
        missing = [key for key in required if key not in raw]
        if missing:
            raise ValueError(f"Row {index} missing required fields: {missing}")
        row = {key: raw[key] for key in required}
        row["id"] = str(row["id"])
        row["source"] = str(row["source"]).strip()
        row["domain"] = str(row["domain"]).strip()
        row["split"] = str(row["split"]).lower()
        row["lemma"] = normalize_text(str(row["lemma"]))
        row["sentence1"] = str(row["sentence1"]).strip()
        row["sentence2"] = str(row["sentence2"]).strip()
        row["label"] = parse_label(row["label"])
        if "pos" in raw and raw["pos"] is not None:
            row["pos"] = str(raw["pos"]).strip().lower()
        for surface_key in ("target1_surface", "target2_surface"):
            if surface_key in raw:
                row[surface_key] = str(raw[surface_key])
        if not all((row["id"], row["source"], row["domain"], row["lemma"],
                    row["sentence1"], row["sentence2"])):
            raise ValueError(f"Row {index} contains an empty required value")
        if row["split"] not in SPLITS:
            raise ValueError(f"Row {index} has unsupported split {row['split']!r}")
        if row["id"] in seen_ids:
            raise ValueError(f"Duplicate instance id: {row['id']}")
        seen_ids.add(row["id"])
        # Optional target spans must be complete, valid character offsets.
        for suffix, sentence_key in (("1", "sentence1"), ("2", "sentence2")):
            start_key, end_key = f"target{suffix}_start", f"target{suffix}_end"
            if start_key in raw or end_key in raw:
                if start_key not in raw or end_key not in raw:
                    raise ValueError(f"Incomplete target span for instance {row['id']}")
                start, end = raw[start_key], raw[end_key]
                if not isinstance(start, int) or not isinstance(end, int):
                    raise ValueError(f"Non-integer target span for instance {row['id']}")
                if start < 0 or end <= start or end > len(row[sentence_key]):
                    raise ValueError(f"Out-of-range target span for instance {row['id']}")
                row[start_key], row[end_key] = start, end
        output.append(row)
    if not output:
        raise ValueError("No benchmark instances supplied")
    return output


def _pair_fingerprint(row: dict) -> str:
    a, b = normalize_text(row["sentence1"]), normalize_text(row["sentence2"])
    pair = sorted((a, b))
    return sha256_bytes((row["lemma"] + "\n" + pair[0] + "\n" + pair[1]).encode("utf-8"))


def _shingles(row: dict, width: int = 5) -> set[tuple[str, ...]]:
    pair = sorted((normalize_text(row["sentence1"]), normalize_text(row["sentence2"])))
    tokens = (pair[0] + " " + pair[1]).split()
    if len(tokens) < width:
        return {tuple(tokens)} if tokens else set()
    return {tuple(tokens[i:i + width]) for i in range(len(tokens) - width + 1)}


def audit_duplicates(rows: list[dict], near_threshold: float = 0.90) -> dict:
    """Detect exact duplicate pairs and high-overlap pairs sharing a target lemma."""
    exact = defaultdict(list)
    by_lemma = defaultdict(list)
    for index, row in enumerate(rows):
        exact[_pair_fingerprint(row)].append(index)
        by_lemma[row["lemma"]].append(index)
    exact_groups = []
    for fingerprint, indexes in exact.items():
        if len(indexes) > 1:
            exact_groups.append({
                "fingerprint": fingerprint,
                "instances": [rows[i]["id"] for i in indexes],
                "splits": sorted({rows[i]["split"] for i in indexes}),
                "sources": sorted({rows[i]["source"] for i in indexes}),
            })
    if any(len(group["splits"]) > 1 for group in exact_groups):
        raise ValueError("Exact duplicate leakage detected across benchmark splits")
    # Candidate generation by lemma avoids quadratic comparisons across unrelated words.
    near_pairs = []
    for lemma, indexes in by_lemma.items():
        shingle_sets = {i: _shingles(rows[i]) for i in indexes}
        inverted = defaultdict(set)
        for i, shingles in shingle_sets.items():
            for shingle in shingles:
                inverted[shingle].add(i)
        candidates = set()
        for members in inverted.values():
            if len(members) > 1:
                ordered = sorted(members)
                for p, left in enumerate(ordered):
                    for right in ordered[p + 1:]:
                        candidates.add((left, right))
        for left, right in sorted(candidates):
            if _pair_fingerprint(rows[left]) == _pair_fingerprint(rows[right]):
                continue
            a, b = shingle_sets[left], shingle_sets[right]
            union = len(a | b)
            similarity = len(a & b) / union if union else 1.0
            if similarity >= near_threshold:
                near_pairs.append({
                    "lemma": lemma, "left_id": rows[left]["id"],
                    "right_id": rows[right]["id"], "jaccard": similarity,
                    "left_split": rows[left]["split"], "right_split": rows[right]["split"],
                })
    cross_split_near = [p for p in near_pairs if p["left_split"] != p["right_split"]]
    if cross_split_near:
        raise ValueError("Near-duplicate leakage detected across benchmark splits")
    return {"exact_duplicate_groups": exact_groups, "near_duplicate_pairs": near_pairs,
            "near_duplicate_threshold": near_threshold,
            "cross_split_leakage": False}


def _wilson(successes: int, total: int, z: float = 1.96):
    if total == 0:
        return None
    p, z2 = successes / total, z * z
    den = 1 + z2 / total
    center = (p + z2 / (2 * total)) / den
    radius = z * math.sqrt((p * (1-p) + z2 / (4 * total)) / total) / den
    return [max(0.0, center-radius), min(1.0, center+radius)]


def parse_prediction(value):
    if value is None or value == "abstain":
        return None
    return parse_label(value)


def classification_metrics(gold: list[bool], predicted: list[bool | None]) -> dict:
    if len(gold) != len(predicted) or not gold:
        raise ValueError("Gold and prediction arrays must be non-empty and equal length")
    selected = [(g, p) for g, p in zip(gold, predicted) if p is not None]
    tp = sum(g and p for g, p in selected)
    tn = sum((not g) and (not p) for g, p in selected)
    fp = sum((not g) and p for g, p in selected)
    fn = sum(g and (not p) for g, p in selected)
    n, covered = len(gold), len(selected)
    correct = tp + tn
    accuracy = correct / n
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    tnr = tn / (tn + fp) if tn + fp else 0.0
    return {"instances": n, "selected": covered, "abstained": n - covered,
            "coverage": covered / n, "correct": correct, "correct_selected": correct,
            "selective_accuracy": correct / covered if covered else None,
            "accuracy": accuracy, "accuracy_abstentions_count_wrong": accuracy,
            "accuracy_wilson_95_ci": _wilson(correct, n),
            "selective_accuracy_wilson_95_ci": _wilson(correct, covered),
            "balanced_accuracy_on_selected": (recall + tnr) / 2 if covered else None,
            "precision_positive_same": precision, "recall_positive_same": recall,
            "f1_positive_same": f1, "true_same": sum(gold),
            "true_different": n - sum(gold), "tp": tp, "tn": tn, "fp": fp, "fn": fn}




def _exact_binomial_two_sided(k: int, n: int) -> float:
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(0, min(k, n-k) + 1)) / (2 ** n)
    return min(1.0, 2 * tail)


def paired_comparison(gold: list[bool], first: list[bool | None], second: list[bool | None]) -> dict:
    if not (len(gold) == len(first) == len(second)) or not gold:
        raise ValueError("Paired arrays must be non-empty and equal length")
    first_correct = [a == g for a, g in zip(first, gold)]
    second_correct = [b == g for b, g in zip(second, gold)]
    first_only = sum(a and not b for a, b in zip(first_correct, second_correct))
    second_only = sum(b and not a for a, b in zip(first_correct, second_correct))
    return {"instances": len(gold), "first_only_correct": first_only,
            "second_only_correct": second_only,
            "accuracy_difference_second_minus_first":
                sum(second_correct) / len(gold) - sum(first_correct) / len(gold),
            "mcnemar_exact_two_sided_p": _exact_binomial_two_sided(
                min(first_only, second_only), first_only + second_only),
            "test": "exact two-sided McNemar test (binomial conditional on discordant pairs)"}


def build_report(rows: list[dict], prediction_maps: dict[str, dict[str, bool | None]]) -> dict:
    rows = canonicalize(rows)
    audit = audit_duplicates(rows)
    development = [r for r in rows if r["split"] in ("train", "development", "validation")]
    test = [r for r in rows if r["split"] == "test"]
    if not development or not test:
        raise ValueError("A development/train set and a sealed test set are both required")
    global_majority = Counter(r["label"] for r in development).most_common(1)[0][0]
    per_lemma = defaultdict(Counter)
    for row in development:
        per_lemma[row["lemma"]][row["label"]] += 1
    baseline_global = [global_majority] * len(test)
    baseline_lemma = [
        (per_lemma[r["lemma"]].most_common(1)[0][0]
         if r["lemma"] in per_lemma else global_majority) for r in test
    ]
    gold = [r["label"] for r in test]
    systems = {
        "development_majority": baseline_global,
        "development_lemma_majority": baseline_lemma,
    }
    for name, mapping in prediction_maps.items():
        if set(mapping) != {r["id"] for r in test}:
            missing = sorted({r["id"] for r in test} - set(mapping))
            extra = sorted(set(mapping) - {r["id"] for r in test})
            raise ValueError(f"Prediction ID mismatch for {name}: missing={missing[:5]}, extra={extra[:5]}")
        systems[name] = [parse_prediction(mapping[r["id"]]) for r in test]
    metrics = {name: classification_metrics(gold, predictions)
               for name, predictions in systems.items()}
    source_groups = defaultdict(list)
    domain_groups = defaultdict(list)
    lemma_groups = defaultdict(list)
    pos_groups = defaultdict(list)
    for index, row in enumerate(test):
        source_groups[row["source"]].append(index)
        domain_groups[row["domain"]].append(index)
        lemma_groups[row["lemma"]].append(index)
        pos_groups[row.get("pos", "unspecified")].append(index)
    def grouped(groups):
        return {key: {name: classification_metrics([gold[i] for i in indexes],
                    [values[i] for i in indexes]) for name, values in systems.items()}
                for key, indexes in sorted(groups.items())}
    comparisons = {}
    model_names = [name for name in systems if name not in
                   ("development_majority", "development_lemma_majority")]
    for model in model_names:
        comparisons[model + "_vs_global_majority"] = paired_comparison(
            gold, systems["development_majority"], systems[model])
        comparisons[model + "_vs_lemma_majority"] = paired_comparison(
            gold, systems["development_lemma_majority"], systems[model])
    for left_index, first in enumerate(model_names):
        for second in model_names[left_index + 1:]:
            comparisons[first + "_vs_" + second] = paired_comparison(
                gold, systems[first], systems[second])
    return {"format": FORMAT, "version": VERSION, "status": "evaluated",
            "counts": {"all_instances": len(rows), "development_train_validation": len(development),
                       "sealed_test": len(test)},
            "test_metrics": metrics, "by_source": grouped(source_groups),
            "by_domain": grouped(domain_groups), "by_lemma": grouped(lemma_groups),
            "by_pos": grouped(pos_groups),
            "paired_comparisons": comparisons, "duplicate_audit": audit,
            "baseline_policy": "Majority labels are estimated from train/development/validation only.",
            "interpretation_limit": "Binary same/different contextual-meaning discrimination is not identical to fine-grained WordNet WSD."}
