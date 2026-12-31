"""Run LS-1.2/1.3/1.5 on the sealed LS-1.6 test instances.

A pair is predicted SAME only when both target occurrences are selected and
resolve to the same synset ID; DIFFERENT when both are selected but differ.
If either occurrence abstains or has no lexical candidate, the pair abstains.
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for folder in ("Phase_LS1", "Phase_LS1_2", "Phase_LS1_3", "Phase_LS1_4", "Phase_LS1_5"):
    sys.path.insert(0, str(ROOT / folder))

from lexicon import Lexicon
from evaluate_benchmark import CachedLexicon, _load_jsonl
from contextual_wsd import analyze_contextual_senses
from compositional_context import analyze_compositional_context
from contrastive_wsd import analyze_contrastive_senses


POS_CODES = {"noun": "n", "verb": "v", "adjective": "a", "adverb": "r",
             "n": "n", "v": "v", "a": "a", "r": "r"}


def pair_decision(first: dict | None, second: dict | None,
                  selected_status: str) -> tuple[bool | None, str | None, str | None]:
    def selected(result):
        if result is None or result.get("status") != selected_status:
            return None
        ranked = result.get("ranked_senses", [])
        return ranked[0].get("synset_id") if ranked else None
    a, b = selected(first), selected(second)
    if a is None or b is None:
        return None, a, b
    return a == b, a, b


def _by_span(results: list[dict]) -> dict:
    return {(row["char_start"], row["char_end"]): row for row in results}


def _sentence_targets(sentence: str, start: int, end: int, pos: str,
                      method: str, lexicon, cache: dict) -> dict | None:
    key = (sentence, start, end, pos) if method in ("ls12", "ls15") else sentence
    if key not in cache:
        pos_hint = {(start, end): POS_CODES.get(pos)} if method in ("ls12", "ls15") else None
        if method == "ls12":
            analysis = analyze_contextual_senses(sentence, lexicon, pos_hint)
            cache[key] = _by_span(analysis["results"])
        elif method == "ls13":
            analysis = analyze_compositional_context(sentence, lexicon)
            cache[key] = _by_span([token for sent in analysis["sentences"]
                                   for token in sent["tokens"]])
        elif method == "ls15":
            analysis = analyze_contrastive_senses(sentence, lexicon, pos_hint)
            cache[key] = _by_span(analysis["results"])
        else:
            raise ValueError(f"Unknown system {method}")
    return cache[key].get((start, end))


def predict(database: Path, benchmark: Path, output_dir: Path) -> dict:
    rows = _load_jsonl(benchmark)
    test_rows = [row for row in rows if row.get("split") == "test"]
    if not test_rows:
        raise ValueError("Benchmark has no sealed test rows")
    caches = {"ls12": {}, "ls13": {}, "ls15": {}}
    predictions = {name: [] for name in caches}
    with Lexicon(database) as base:
        lexicon = CachedLexicon(base)
        for row in test_rows:
            required = ("target1_start", "target1_end", "target2_start", "target2_end")
            if any(key not in row for key in required):
                raise ValueError(f"{row['id']}: target spans are required for LS prediction")
            pos = str(row.get("pos", ""))
            spans = ((row["sentence1"], row["target1_start"], row["target1_end"]),
                     (row["sentence2"], row["target2_start"], row["target2_end"]))
            results = {}
            for method in caches:
                targets = []
                for sentence, start, end in spans:
                    result = _sentence_targets(sentence, start, end, pos,
                                               method, lexicon, caches[method])
                    if result is None:
                        # If the source span does not align exactly with this
                        # method's tokenizer, do not guess which sub-token is
                        # the target. Preserve the case as an explicit abstention.
                        result = {"status": "abstained_target_span_not_tokenized",
                                  "ranked_senses": []}
                    targets.append(result)
                selected_status = {
                    "ls12": "selected_by_lexical_overlap",
                    "ls13": "selected_by_role_weighted_overlap",
                    "ls15": "selected_by_contrastive_evidence",
                }[method]
                prediction, sense1, sense2 = pair_decision(
                    targets[0], targets[1], selected_status)
                predictions[method].append({
                    "id": row["id"], "prediction": prediction,
                    "target1_sense_id": sense1, "target2_sense_id": sense2,
                    "target1_status": targets[0].get("status"),
                    "target2_status": targets[1].get("status"),
                })
    output_dir.mkdir(parents=True, exist_ok=True)
    for name, values in predictions.items():
        with (output_dir / f"{name}.jsonl").open("w", encoding="utf-8", newline="\n") as stream:
            for item in values:
                stream.write(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n")
    return {"status": "completed", "test_instances": len(test_rows),
            "systems": {name: {"predictions": len(values),
                               "abstentions": sum(v["prediction"] is None for v in values),
                               "output": f"{name}.jsonl"}
                       for name, values in predictions.items()}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(predict(args.database, args.benchmark, args.output_dir), indent=2))


if __name__ == "__main__":
    main()
