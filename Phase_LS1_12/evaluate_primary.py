"""Evaluate LS methods on the frozen LS-1.11 source-qualified primary benchmark.

The task is binary same/different source-sense discrimination. The LS systems
predict OEWN synset identities; equality of their two predictions yields SAME.
This is cross-inventory transfer, not direct source-sense ID alignment.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from collections import Counter, defaultdict, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for folder in ("Phase_LS1", "Phase_LS1_2", "Phase_LS1_3", "Phase_LS1_4", "Phase_LS1_5", "Phase_LS1_6"):
    sys.path.insert(0, str(ROOT / folder))

from lexicon import Lexicon, tokenize, normalize_lemma
from contextual_wsd import analyze_contextual_senses
from compositional_context import analyze_compositional_context
from contrastive_wsd import analyze_contrastive_senses
from predict_ls16 import pair_decision, target_result_or_abstain, POS_CODES

SYSTEMS = {
    "ls12": "selected_by_lexical_overlap",
    "ls13": "selected_by_role_weighted_overlap",
    "ls15": "selected_by_contrastive_evidence",
}
FORMAT = "KC-LS112-PRIMARY-BENCHMARK-EVALUATION"
VERSION = "1.0.0"

EXAMPLE_SPAN_RE = re.compile(r'"[^"]*"')

# Normalize source POS vocabulary to the four POS tags supported by OEWN.
# Unknown labels deliberately become None (unconstrained lookup), never an
# invalid value passed into Lexicon.lemmatize().
POS_ALIASES = {
    "noun": "n", "n": "n",
    "verb": "v", "v": "v",
    "adjective": "a", "adj": "a", "adjective satellite": "a", "a": "a",
    "adverb": "r", "adv": "r", "r": "r",
}


def normalize_pos(value: str | None) -> str | None:
    if value is None:
        return None
    key = re.sub(r"\\s+", " ", str(value).casefold().strip()).rstrip(".")
    return POS_ALIASES.get(key)


class BoundedCachedLexicon:
    """Bounded memoization wrapper; also removes quoted source examples from glosses."""
    def __init__(self, lexicon, max_entries: int = 100000):
        self._lexicon = lexicon
        self._max_entries = max_entries
        self._lookup_cache = OrderedDict()
        self._lemma_cache = OrderedDict()

    def _cached(self, cache, key, loader):
        if key in cache:
            cache.move_to_end(key)
            return cache[key]
        value = loader()
        cache[key] = value
        if len(cache) > self._max_entries:
            cache.popitem(last=False)
        return value

    def lookup(self, surface: str, pos: str | None = None) -> dict:
        key = (surface, pos)
        def load():
            raw = self._lexicon.lookup(surface, pos=pos)
            result = dict(raw)
            result["senses"] = [
                {**sense, "definition_gloss": EXAMPLE_SPAN_RE.sub(
                    " ", sense.get("definition_gloss", "")
                ).strip()}
                for sense in raw.get("senses", [])
            ]
            return result
        return self._cached(self._lookup_cache, key, load)

    def lemmatize(self, surface: str, pos: str | None = None) -> list[dict]:
        return self._cached(
            self._lemma_cache, (surface, pos),
            lambda: self._lexicon.lemmatize(surface, pos=pos),
        )

    def metadata(self) -> dict:
        return self._lexicon.metadata()


def target_analysis(sentence: str, start: int, end: int, pos: str,
                    method: str, lexicon, cache: OrderedDict,
                    max_entries: int = 50000):
    key = (sentence, start, end, pos)
    if key in cache:
        cache.move_to_end(key)
        return cache[key]
    pos_hint = {(start, end): normalize_pos(pos)}
    if method == "ls12":
        analysis = analyze_contextual_senses(sentence, lexicon, pos_hint)
        result = next((r for r in analysis["results"]
                       if (r["char_start"], r["char_end"]) == (start, end)), None)
    elif method == "ls13":
        analysis = analyze_compositional_context(sentence, lexicon)
        result = next((token for sent in analysis["sentences"] for token in sent["tokens"]
                       if (token["char_start"], token["char_end"]) == (start, end)), None)
    elif method == "ls15":
        analysis = analyze_contrastive_senses(sentence, lexicon, pos_hint)
        result = next((r for r in analysis["results"]
                       if (r["char_start"], r["char_end"]) == (start, end)), None)
    else:
        raise ValueError(f"Unknown system: {method}")
    cache[key] = result
    if len(cache) > max_entries:
        cache.popitem(last=False)
    return result


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with Path(path).open(encoding="utf-8") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_no}: invalid JSON") from exc
            if not isinstance(row, dict):
                raise ValueError(f"{path}:{line_no}: row must be an object")
            rows.append(row)
    if not rows:
        raise ValueError(f"{path}: empty JSONL")
    return rows


def validate_primary(benchmark: Path, qualification_report: Path) -> tuple[list[dict], dict]:
    report = json.loads(qualification_report.read_text(encoding="utf-8"))
    if report.get("format") != "KC-LS111-SOURCE-QUALIFIED-BENCHMARK":
        raise ValueError("Unexpected LS-1.11 qualification report format")
    if report.get("status") != "frozen" or report.get("qualified") is not True:
        raise ValueError("LS-1.11 primary benchmark is not frozen and qualified")
    primary = report.get("primary_benchmark", {})
    actual_hash = sha256_file(benchmark)
    if actual_hash != primary.get("sha256"):
        raise ValueError("Primary benchmark SHA-256 does not match qualification report")
    expected_sources = set(primary.get("sources", []))
    if len(expected_sources) < 2:
        raise ValueError("Primary benchmark must contain at least two qualifying sources")
    if set(primary.get("source_specific_licenses", {})) != expected_sources:
        raise ValueError("Source-specific license registry is incomplete")
    source_report = report.get("source_report", {})
    for source in expected_sources:
        if not source_report.get(source, {}).get("qualified"):
            raise ValueError(f"primary source is not marked qualified: {source}")
    rows = load_jsonl(benchmark)
    if primary.get("rows") != len(rows):
        raise ValueError("Primary benchmark row count does not match qualification report")
    ids, lemma_splits, source_counts = set(), {}, Counter()
    for index, row in enumerate(rows, 1):
        required = ("id", "source", "license", "split", "lemma", "pos",
                    "sentence1", "sentence2", "label", "sense_ids")
        missing = [key for key in required if key not in row]
        if missing:
            raise ValueError(f"row {index} missing fields: {missing}")
        if row["id"] in ids:
            raise ValueError(f"duplicate benchmark id: {row['id']}")
        ids.add(row["id"])
        if row["source"] not in expected_sources:
            raise ValueError(f"unqualified source in primary benchmark: {row['source']}")
        if row["license"] != primary["source_specific_licenses"][row["source"]]:
            raise ValueError(f"row license mismatch: {row['id']}")
        if row["split"] not in ("train", "validation", "test"):
            raise ValueError(f"invalid split: {row['id']}")
        if not isinstance(row["label"], bool):
            raise ValueError(f"label must be boolean: {row['id']}")
        senses = row["sense_ids"]
        if not isinstance(senses, list) or len(senses) != 2:
            raise ValueError(f"two source sense IDs required: {row['id']}")
        if row["label"] != (senses[0] == senses[1]):
            raise ValueError(f"label/sense ID mismatch: {row['id']}")
        if not str(row["sentence1"]).strip() or not str(row["sentence2"]).strip():
            raise ValueError(f"empty sentence: {row['id']}")
        if str(row["sentence1"]).strip().casefold() == str(row["sentence2"]).strip().casefold():
            raise ValueError(f"identical paired sentences: {row['id']}")
        lemma = str(row["lemma"]).casefold()
        previous = lemma_splits.setdefault(lemma, row["split"])
        if previous != row["split"]:
            raise ValueError(f"lemma split leakage: {lemma}")
        source_counts[(row["source"], row["split"])] += 1
    for source in expected_sources:
        for split in ("train", "validation", "test"):
            if source_counts[(source, split)] == 0:
                raise ValueError(f"{source} has no {split} rows")
    return rows, report


def resolve_target(sentence: str, lemma: str, pos: str, lexicon) -> tuple[tuple[int, int] | None, str]:
    """Resolve only a unique lexical target occurrence; never guess among repeats."""
    target = normalize_lemma(lemma)
    pos_code = normalize_pos(pos)
    unconstrained_pos = pos_code is None
    matches = []
    for token in tokenize(sentence):
        if token.get("kind") != "word":
            continue
        surface = token["text"]
        forms = {normalize_lemma(surface)}
        try:
            forms.update(normalize_lemma(item["lemma"])
                         for item in lexicon.lemmatize(surface, pos=pos_code))
        except (KeyError, TypeError, AttributeError):
            pass
        if target in forms:
            matches.append((token["start"], token["end"]))
    if len(matches) == 1:
        return matches[0], ("unique_target_pos_unconstrained"
                            if unconstrained_pos else "unique_target")
    if not matches:
        return None, "target_not_found"
    return None, "ambiguous_repeated_target"


def predict(benchmark_rows: list[dict], database: Path) -> tuple[dict, dict]:
    test_rows = [row for row in benchmark_rows if row["split"] == "test"]
    if not test_rows:
        raise ValueError("Primary benchmark contains no test rows")
    predictions = {name: [] for name in SYSTEMS}
    resolution = {name: Counter() for name in ("sentence1", "sentence2")}
    with Lexicon(database) as base:
        lexicon = BoundedCachedLexicon(base)
        caches = {name: OrderedDict() for name in SYSTEMS}
        span_cache = {}
        for row in test_rows:
            targets = []
            for field, sentence in (("sentence1", row["sentence1"]),
                                    ("sentence2", row["sentence2"])):
                span_key = (sentence, row["lemma"], row["pos"])
                if span_key not in span_cache:
                    span_cache[span_key] = resolve_target(
                        sentence, row["lemma"], row["pos"], lexicon
                    )
                span, status = span_cache[span_key]
                resolution[field][status] += 1
                if span is None:
                    targets.append(None)
                else:
                    targets.append((sentence, span[0], span[1]))
            for name, selected_status in SYSTEMS.items():
                results = []
                for target in targets:
                    if target is None:
                        results.append(None)
                        continue
                    sentence, start, end = target
                    result = target_analysis(sentence, start, end, row["pos"],
                                             name, lexicon, caches[name])
                    results.append(target_result_or_abstain(result))
                if None in results:
                    decision, sense1, sense2 = None, None, None
                    status = "abstained_target_resolution"
                else:
                    decision, sense1, sense2 = pair_decision(
                        results[0], results[1], selected_status)
                    status = "selected" if decision is not None else "abstained_or_unavailable"
                predictions[name].append({
                    "id": row["id"], "gold": row["label"], "prediction": decision,
                    "source": row["source"], "pos": row["pos"], "lemma": row["lemma"],
                    "status": status, "target1_sense_id": sense1, "target2_sense_id": sense2,
                })
    return predictions, {key: dict(value) for key, value in resolution.items()}


def wilson(successes: int, total: int, z: float = 1.96):
    if total == 0:
        return None
    p = successes / total
    z2 = z * z
    den = 1 + z2 / total
    center = (p + z2 / (2 * total)) / den
    radius = z * math.sqrt((p * (1 - p) + z2 / (4 * total)) / total) / den
    return [max(0.0, center - radius), min(1.0, center + radius)]


def metrics(rows: list[dict]) -> dict:
    total = len(rows)
    selected = [row for row in rows if row["prediction"] is not None]
    correct_selected = sum(row["prediction"] == row["gold"] for row in selected)
    correct_all = sum(row["prediction"] is not None and row["prediction"] == row["gold"] for row in rows)
    tp = sum(row["gold"] is True and row["prediction"] is True for row in rows)
    tn = sum(row["gold"] is False and row["prediction"] is False for row in rows)
    positives = sum(row["gold"] is True for row in rows)
    negatives = total - positives
    fp, fn = negatives - tn, positives - tp
    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / positives if positives else None
    specificity = tn / negatives if negatives else None
    f1 = (2 * precision * recall / (precision + recall)
          if precision is not None and recall is not None and precision + recall else None)
    return {
        "instances": total, "selected": len(selected), "abstentions": total - len(selected),
        "coverage": len(selected) / total if total else 0.0,
        "coverage_wilson_95_ci": wilson(len(selected), total),
        "correct_selected": correct_selected,
        "selective_accuracy": correct_selected / len(selected) if selected else None,
        "selective_accuracy_wilson_95_ci": wilson(correct_selected, len(selected)),
        "correct_all_abstentions_wrong": correct_all,
        "accuracy_all_abstentions_wrong": correct_all / total if total else 0.0,
        "accuracy_all_wilson_95_ci": wilson(correct_all, total),
        "positive_support": positives, "negative_support": negatives,
        "true_positive": tp, "true_negative": tn, "false_positive": fp, "false_negative": fn,
        "precision": precision, "recall": recall, "specificity": specificity, "f1": f1,
        "balanced_accuracy_abstentions_wrong": (
            (recall + specificity) / 2 if recall is not None and specificity is not None else None
        ),
    }


def majority_label(rows: list[dict]) -> bool:
    positives = sum(row["label"] is True for row in rows)
    negatives = sum(row["label"] is False for row in rows)
    return positives > negatives  # deterministic tie-break: False


def make_baselines(rows: list[dict], predictions: dict) -> dict:
    validation = [row for row in rows if row["split"] == "validation"]
    test = [row for row in rows if row["split"] == "test"]
    global_label = majority_label(validation)
    per_source = {source: majority_label([r for r in validation if r["source"] == source])
                  for source in sorted({r["source"] for r in rows})}
    baselines = {
        "validation_global_majority": [
            {"id": row["id"], "gold": row["label"], "prediction": global_label,
             "source": row["source"], "pos": row["pos"], "lemma": row["lemma"], "status": "selected"}
            for row in test
        ],
        "validation_source_majority": [
            {"id": row["id"], "gold": row["label"], "prediction": per_source[row["source"]],
             "source": row["source"], "pos": row["pos"], "lemma": row["lemma"], "status": "selected"}
            for row in test
        ],
    }
    return {"validation_global_label": global_label, "validation_source_labels": per_source,
            "predictions": baselines}


def mcnemar_exact(left: list[dict], right: list[dict]) -> dict:
    a, b = {r["id"]: r for r in left}, {r["id"]: r for r in right}
    if set(a) != set(b):
        raise ValueError("Paired comparisons require identical test IDs")
    left_only = right_only = 0
    for identifier in a:
        ac = a[identifier]["prediction"] is not None and a[identifier]["prediction"] == a[identifier]["gold"]
        bc = b[identifier]["prediction"] is not None and b[identifier]["prediction"] == b[identifier]["gold"]
        if ac and not bc:
            left_only += 1
        elif bc and not ac:
            right_only += 1
    n = left_only + right_only
    if n == 0:
        log_p = 0.0
    else:
        # Stable log-space binomial tail:
        # p = 2 * sum(C(n, i) / 2**n, i=0..min(b,c)).
        k = min(left_only, right_only)
        log_term = (math.lgamma(n + 1) - math.lgamma(k + 1)
                    - math.lgamma(n - k + 1) - n * math.log(2.0))
        log_sum = log_term
        for i in range(k, 0, -1):
            log_term += math.log(i) - math.log(n - i + 1)
            high = max(log_sum, log_term)
            low = min(log_sum, log_term)
            log_sum = high + math.log1p(math.exp(low - high))
        log_p = min(0.0, log_sum + math.log(2.0))
    p = math.exp(log_p) if log_p > -745.0 else 0.0
    return {"left_correct_only": left_only, "right_correct_only": right_only,
            "discordant_pairs": n, "two_sided_exact_p": p,
            "two_sided_exact_p_log10": log_p / math.log(10.0),
            "abstentions_count_incorrect": True}


def grouped(rows: list[dict], key: str) -> dict:
    groups = defaultdict(list)
    for row in rows:
        groups[str(row[key])].append(row)
    return {name: metrics(values) for name, values in sorted(groups.items())}


def evaluate(benchmark: Path, qualification_report: Path, database: Path, output_dir: Path) -> dict:
    rows, qualification = validate_primary(benchmark, qualification_report)
    predictions, resolution = predict(rows, database)
    baseline = make_baselines(rows, predictions)
    all_predictions = {**predictions, **baseline["predictions"]}
    output_dir.mkdir(parents=True, exist_ok=True)
    prediction_hashes = {}
    for name, values in all_predictions.items():
        path = output_dir / f"{name}.jsonl"
        with path.open("w", encoding="utf-8", newline="\n") as stream:
            for item in values:
                stream.write(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n")
        prediction_hashes[name] = sha256_file(path)
    test_rows = [r for r in rows if r["split"] == "test"]
    report = {
        "format": FORMAT, "version": VERSION, "status": "completed",
        "task": "binary same/different source-sense discrimination",
        "benchmark": {"filename": benchmark.name, "sha256": sha256_file(benchmark),
                      "test_instances": len(test_rows),
                      "sources": qualification["primary_benchmark"]["sources"]},
        "lexicon_database_sha256": sha256_file(database),
        "systems": {name: {
            "overall": metrics(values), "by_source": grouped(values, "source"),
            "by_pos": grouped(values, "pos"),
            "by_label": grouped(values, "gold"),
        } for name, values in predictions.items()},
        "baselines": {
            "estimated_only_from_validation": True,
            "global_majority_label": baseline["validation_global_label"],
            "source_majority_labels": baseline["validation_source_labels"],
            "systems": {name: {"overall": metrics(values), "by_source": grouped(values, "source"),
                               "by_pos": grouped(values, "pos")}
                        for name, values in baseline["predictions"].items()},
        },
        "paired_exact_mcnemar": {
            f"{left}_vs_{right}": mcnemar_exact(all_predictions[left], all_predictions[right])
            for i, left in enumerate(all_predictions) for right in list(all_predictions)[i + 1:]
        },
        "target_resolution": resolution,
        "prediction_file_sha256": prediction_hashes,
        "split_policy": "Official LS-1.11 train/validation/test assignments are preserved; only validation labels set majority baselines; no test tuning.",
        "limitations": [
            "Predicted OEWN synset identity equality is compared with source-specific sense-ID equality; there is no direct cross-inventory sense-ID alignment.",
            "This is binary same/different-sense transfer, not fine-grained source-sense prediction or broad semantic understanding.",
            "Distinct source families do not prove independent underlying evidence.",
            "No human annotation, adjudication, or LLM-generated labels are used by this phase.",
            "Target occurrences are resolved only when exactly one lemma-compatible token exists; unresolved or repeated targets count as abstentions.",
            "The benchmark has source and POS strata; it does not provide independently verified semantic-domain labels or ambiguity strata.",
            "Confidence intervals quantify binomial sampling uncertainty, not source-construction or label-validity uncertainty.",
        ],
    }
    (output_dir / "evaluation_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--qualification-report", type=Path, required=True)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    result = evaluate(args.benchmark, args.qualification_report, args.database, args.output_dir)
    print(json.dumps({"status": result["status"], "benchmark": result["benchmark"],
                      "systems": {k: v["overall"] for k, v in result["systems"].items()},
                      "baselines": result["baselines"]["systems"]}, indent=2))


if __name__ == "__main__":
    main()
