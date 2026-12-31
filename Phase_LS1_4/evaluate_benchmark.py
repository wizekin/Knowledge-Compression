"""Evaluate LS-1.2 and LS-1.3 on the same frozen machine-labelled examples."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "Phase_LS1"))
sys.path.insert(0, str(ROOT / "Phase_LS1_2"))
sys.path.insert(0, str(ROOT / "Phase_LS1_3"))

from lexicon import Lexicon
from contextual_wsd import analyze_contextual_senses
from compositional_context import analyze_compositional_context

FORMAT = "KC-LS12-LS13-BENCHMARK-RESULT"
VERSION = "1.1.1"
EXAMPLE_SPAN_RE = re.compile(r'"[^"]*"')


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class CachedLexicon:
    """Memoize lexical lookups and remove source examples from sense glosses.

    The target examples are quoted inside their parent synset gloss. Removing
    all quoted spans from candidate gloss signatures prevents direct test-text
    leakage while preserving the definition and same-synset member terms.
    """
    def __init__(self, lexicon):
        self._lexicon = lexicon
        self._lookup_cache = {}
        self._lemma_cache = {}

    def lookup(self, surface: str, pos: str | None = None) -> dict:
        key = (surface, pos)
        if key not in self._lookup_cache:
            raw = self._lexicon.lookup(surface, pos=pos)
            result = dict(raw)
            senses = []
            for sense in raw.get("senses", []):
                item = dict(sense)
                item["definition_gloss"] = EXAMPLE_SPAN_RE.sub(
                    " ", item.get("definition_gloss", "")
                ).strip()
                senses.append(item)
            result["senses"] = senses
            self._lookup_cache[key] = result
        return self._lookup_cache[key]

    def lemmatize(self, surface: str, pos: str | None = None) -> list[dict]:
        key = (surface, pos)
        if key not in self._lemma_cache:
            self._lemma_cache[key] = self._lexicon.lemmatize(surface, pos=pos)
        return self._lemma_cache[key]

    def metadata(self) -> dict:
        return self._lexicon.metadata()


def _load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSONL at line {line_number}: {exc}") from exc
    if not rows:
        raise ValueError("Benchmark contains no instances")
    return rows


def _decision(result: dict, selected_status: str) -> tuple[str | None, str]:
    if result is None:
        return None, "missing"
    status = result.get("status", "missing")
    if status != selected_status:
        return None, status
    ranked = result.get("ranked_senses", [])
    return (ranked[0].get("synset_id") if ranked else None), status


def _wilson_interval(successes: int, total: int, z: float = 1.96):
    if total == 0:
        return None
    p = successes / total
    z2 = z * z
    denominator = 1.0 + z2 / total
    center = (p + z2 / (2.0 * total)) / denominator
    radius = (
        z * math.sqrt((p * (1.0 - p) + z2 / (4.0 * total)) / total)
        / denominator
    )
    return [max(0.0, center - radius), min(1.0, center + radius)]


def _metrics(rows: list[dict]) -> dict:
    total = len(rows)
    selected = [x for x in rows if x["predicted_synset_id"] is not None]
    correct = sum(x["predicted_synset_id"] == x["gold_synset_id"] for x in selected)
    correct_all = sum(
        x["predicted_synset_id"] is not None
        and x["predicted_synset_id"] == x["gold_synset_id"] for x in rows
    )
    return {
        "instances": total,
        "selected": len(selected),
        "abstained_or_unavailable": total - len(selected),
        "coverage": len(selected) / total if total else 0.0,
        "correct_selected": correct,
        "selective_accuracy": correct / len(selected) if selected else None,
        "accuracy_all_instances_abstentions_count_wrong": correct_all / total if total else 0.0,
        "incorrect_selected": len(selected) - correct,
        "coverage_wilson_95_ci": _wilson_interval(len(selected), total),
        "selective_accuracy_wilson_95_ci": _wilson_interval(correct, len(selected)),
        "accuracy_all_instances_wilson_95_ci": _wilson_interval(correct_all, total),
    }


def _paired_comparison(ls12_rows: list[dict], ls13_rows: list[dict]) -> dict:
    left = {row["id"]: row for row in ls12_rows}
    right = {row["id"]: row for row in ls13_rows}
    if set(left) != set(right):
        raise ValueError("Paired systems were not evaluated on identical instance IDs")
    both_selected = ls12_only = ls13_only = neither = 0
    both_agree = both_disagree = 0
    both_correct = ls12_only_correct = ls13_only_correct = neither_correct = 0
    for identifier in sorted(left):
        a, b = left[identifier], right[identifier]
        a_selected = a["predicted_synset_id"] is not None
        b_selected = b["predicted_synset_id"] is not None
        a_correct = a["predicted_synset_id"] == a["gold_synset_id"]
        b_correct = b["predicted_synset_id"] == b["gold_synset_id"]
        if a_selected and b_selected:
            both_selected += 1
            if a["predicted_synset_id"] == b["predicted_synset_id"]:
                both_agree += 1
            else:
                both_disagree += 1
        elif a_selected:
            ls12_only += 1
        elif b_selected:
            ls13_only += 1
        else:
            neither += 1
        if a_correct and b_correct:
            both_correct += 1
        elif a_correct:
            ls12_only_correct += 1
        elif b_correct:
            ls13_only_correct += 1
        else:
            neither_correct += 1
    return {
        "same_instance_count": len(left),
        "selection_table": {
            "both_selected": both_selected,
            "ls_1_2_only_selected": ls12_only,
            "ls_1_3_only_selected": ls13_only,
            "neither_selected": neither,
        },
        "prediction_agreement_when_both_selected": {
            "both_selected": both_selected,
            "same_synset_prediction": both_agree,
            "different_synset_prediction": both_disagree,
            "agreement_rate": both_agree / both_selected if both_selected else None,
        },
        "correctness_comparison": {
            "both_correct": both_correct,
            "ls_1_2_only_correct": ls12_only_correct,
            "ls_1_3_only_correct": ls13_only_correct,
            "neither_correct": neither_correct,
            "correct_selection_delta_ls_1_3_minus_ls_1_2": (
                ls13_only_correct - ls12_only_correct
            ),
        },
    }


def _group_metrics(rows: list[dict], key: str) -> dict:
    groups = defaultdict(list)
    for row in rows:
        groups[str(row.get(key, "unknown"))].append(row)
    return {name: _metrics(groups[name]) for name in sorted(groups)}


def evaluate(database_path: str | Path, benchmark_path: str | Path,
             output_path: str | Path) -> dict:
    database_path, benchmark_path, output_path = (
        Path(database_path), Path(benchmark_path), Path(output_path)
    )
    instances = _load_jsonl(benchmark_path)
    results = {"ls_1_2": [], "ls_1_3": []}
    errors = {"ls_1_2": [], "ls_1_3": []}
    # Many target occurrences can share one source example. Analyze each exact
    # example only once, then reuse the span-indexed decisions for all targets.
    analysis_cache: dict[str, tuple[dict, dict]] = {}
    sense_cache: dict[tuple[str, str], list] = {}

    with Lexicon(database_path) as base_lexicon:
        lexicon = CachedLexicon(base_lexicon)
        for item in instances:
            text = item["text"]
            start, end = item["target_char_start"], item["target_char_end"]
            surface = item["target_surface"]
            if text[start:end] != surface:
                raise ValueError(f"Frozen target span mismatch for instance {item['id']}")

            sense_key = (surface, item["pos"])
            if sense_key not in sense_cache:
                sense_cache[sense_key] = lexicon.lookup(surface, pos=item["pos"]).get("senses", [])
            senses = sense_cache[sense_key]
            candidate_ids = {s["synset_id"] for s in senses}
            if item.get("candidate_sense_count") != len(senses):
                raise ValueError(f"Frozen candidate count mismatch for instance {item['id']}")
            if item["gold_synset_id"] not in candidate_ids:
                raise ValueError(
                    f"Gold sense missing from lexicon candidates for {item['id']}: "
                    f"{item['gold_synset_id']}"
                )
            ambiguity = "polysemous" if len(candidate_ids) > 1 else "single_sense"
            if text not in analysis_cache:
                contextual = analyze_contextual_senses(text, lexicon)
                compositional = analyze_compositional_context(text, lexicon)
                contextual_by_span = {
                    (x["char_start"], x["char_end"]): x
                    for x in contextual["results"]
                }
                compositional_by_span = {
                    (token["char_start"], token["char_end"]): token
                    for sentence in compositional["sentences"]
                    for token in sentence["tokens"]
                }
                analysis_cache[text] = (contextual_by_span, compositional_by_span)
            contextual_by_span, compositional_by_span = analysis_cache[text]
            c_result = contextual_by_span.get((start, end))
            c_prediction, c_status = _decision(c_result, "selected_by_lexical_overlap")
            g_result = compositional_by_span.get((start, end))
            g_prediction, g_status = _decision(g_result, "selected_by_role_weighted_overlap")
            role_names = sorted({r["role"] for r in (g_result or {}).get("grammatical_roles", [])})
            role_group = "+".join(role_names) if role_names else "no_target_role_hypothesis"

            common = {
                "id": item["id"],
                "gold_synset_id": item["gold_synset_id"],
                "pos": item["pos"],
                "ambiguity": ambiguity,
                "candidate_sense_count": len(candidate_ids),
                "target_role_hypotheses": role_group,
            }
            for system, prediction, status in (
                ("ls_1_2", c_prediction, c_status),
                ("ls_1_3", g_prediction, g_status),
            ):
                row = {**common, "predicted_synset_id": prediction, "status": status}
                results[system].append(row)
                if prediction != item["gold_synset_id"]:
                    if len(errors[system]) < 100:
                        errors[system].append({
                            **row,
                            "text": text,
                            "target_surface": surface,
                            "target_char_start": start,
                        })

    output = {
        "format": FORMAT,
        "version": VERSION,
        "status": "completed",
        "benchmark": {
            "path": benchmark_path.name,
            "sha256": _sha256(benchmark_path),
            "instances": len(instances),
        },
        "lexicon_database_sha256": _sha256(database_path),
        "sense_signature_policy": (
            "All double-quoted example spans are removed from candidate sense glosses "
            "before either system scores them; definition text and same-synset members remain."
        ),
        "systems": {
            "ls_1_2": {
                "method": "unweighted Lesk-style sentence-context gloss/member overlap",
                "metrics": _metrics(results["ls_1_2"]),
                "by_pos": _group_metrics(results["ls_1_2"], "pos"),
                "by_ambiguity": _group_metrics(results["ls_1_2"], "ambiguity"),
                "by_target_role_hypotheses": _group_metrics(results["ls_1_2"], "target_role_hypotheses"),
                "errors_sample_max_100": errors["ls_1_2"],
            },
            "ls_1_3": {
                "method": "shallow grammatical-role hypotheses plus role-weighted gloss/member overlap",
                "metrics": _metrics(results["ls_1_3"]),
                "by_pos": _group_metrics(results["ls_1_3"], "pos"),
                "by_ambiguity": _group_metrics(results["ls_1_3"], "ambiguity"),
                "by_target_role_hypotheses": _group_metrics(results["ls_1_3"], "target_role_hypotheses"),
                "errors_sample_max_100": errors["ls_1_3"],
            },
        },
        "comparison": {
            "same_instances_and_gold_labels": True,
            "human_annotation_by_this_project": False,
            "human_adjudication_by_this_project": False,
            "upstream_resource_is_editorially_curated": True,
            "statistical_significance_test": False,
            "paired_results": _paired_comparison(results["ls_1_2"], results["ls_1_3"]),
            "interpretation": (
                "Intrinsic performance on source-derived OEWN examples only. "
                "Do not interpret as broad natural-language WSD accuracy."
            ),
        },
        "limitations": [
            "The benchmark examples and gold labels come from OEWN itself, not an independent corpus.",
            "Labels are inherited from the synset to which the source attaches each quoted example.",
            "No human annotation or adjudication was performed by this project; OEWN's source example-to-synset links are inherited from an editorially curated resource.",
            "No independent semantic validation was performed.",
            "Accuracy is conditional on this benchmark's construction and candidate-sense availability.",
            "Role strata are the LS-1.3 system's own hypotheses, not independently labelled grammatical gold.",
            "No confidence calibration or statistical significance test is performed.",
        ],
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(output, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8"
    )
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare LS-1.2 and LS-1.3 on the frozen benchmark.")
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = evaluate(args.database, args.benchmark, args.output)
    print(json.dumps({
        "status": result["status"],
        "benchmark": result["benchmark"],
        "ls_1_2": result["systems"]["ls_1_2"]["metrics"],
        "ls_1_3": result["systems"]["ls_1_3"]["metrics"],
    }, indent=2))


if __name__ == "__main__":
    main()
