"""Evaluate LS-1.5 on the unchanged LS-1.4 frozen benchmark."""
from __future__ import annotations
import argparse, hashlib, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for folder in ("Phase_LS1", "Phase_LS1_2", "Phase_LS1_3", "Phase_LS1_4", "Phase_LS1_5"):
    sys.path.insert(0, str(ROOT / folder))
from lexicon import Lexicon
from evaluate_benchmark import CachedLexicon, _load_jsonl, _metrics, _group_metrics
from contrastive_wsd import analyze_contrastive_senses
FORMAT, VERSION = "KC-LS15-FROZEN-BENCHMARK-RESULT", "1.0.0"
EXPECTED_BENCHMARK_SHA256 = "4fdfa28e1ef83a9ef26c08ae47c5165d26dbd73d2a2eced9c9e4cc6a2c0a1f24"

def validate_frozen_benchmark(path):
    actual = _sha256(path)
    if actual != EXPECTED_BENCHMARK_SHA256:
        raise ValueError("Frozen LS-1.4 benchmark digest mismatch: " + actual)
    return actual

def _sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def evaluate(database, benchmark, output):
    database, benchmark, output = Path(database), Path(benchmark), Path(output)
    validate_frozen_benchmark(benchmark)
    instances = _load_jsonl(benchmark)
    predictions, errors, cache, pos_hints = [], [], {}, {}
    for item in instances:
        pos_hints.setdefault(item["text"], {})[(item["target_char_start"], item["target_char_end"])] = item["pos"]
    with Lexicon(database) as base:
        lexicon = CachedLexicon(base)
        for item in instances:
            text = item["text"]
            start, end = item["target_char_start"], item["target_char_end"]
            if text[start:end] != item["target_surface"]:
                raise ValueError("Frozen target span mismatch: " + item["id"])
            if text not in cache:
                analysis = analyze_contrastive_senses(text, lexicon, pos_hints[text])
                cache[text] = {(r["char_start"], r["char_end"]): r for r in analysis["results"]}
            result = cache[text].get((start, end))
            if result is None:
                raise ValueError("LS-1.5 omitted target: " + item["id"])
            if len(result["ranked_senses"]) != item["candidate_sense_count"]:
                raise ValueError("Candidate-sense count mismatch: " + item["id"])
            predicted = None
            if result["status"] == "selected_by_contrastive_evidence" and result["ranked_senses"]:
                predicted = result["ranked_senses"][0]["synset_id"]
            row = {"id": item["id"], "gold_synset_id": item["gold_synset_id"],
                   "predicted_synset_id": predicted, "pos": item["pos"],
                   "ambiguity": "polysemous" if item["candidate_sense_count"] > 1 else "single_sense",
                   "candidate_sense_count": item["candidate_sense_count"],
                   "target_role_hypotheses": "+".join(sorted(r["role"] for r in result["grammatical_roles"])) or "no_target_role_hypothesis",
                   "status": result["status"], "top_score": result["top_score"], "score_margin": result["score_margin"]}
            predictions.append(row)
            if predicted != item["gold_synset_id"] and len(errors) < 200:
                errors.append({**row, "text": text, "target_surface": item["target_surface"],
                               "target_char_start": start, "ranked_senses": result["ranked_senses"][:10]})
    report = {"format": FORMAT, "version": VERSION, "status": "completed",
              "benchmark": {"filename": benchmark.name, "sha256": _sha256(benchmark), "instances": len(instances)},
              "lexicon_database_sha256": _sha256(database),
              "method": "Candidate-contrastive lexical overlap; roles diagnostic only",
              "metrics": _metrics(predictions), "by_pos": _group_metrics(predictions, "pos"),
              "by_ambiguity": _group_metrics(predictions, "ambiguity"),
              "by_target_role_hypotheses": _group_metrics(predictions, "target_role_hypotheses"),
              "errors_or_abstentions_sample_max_200": errors,
              "limitations": ["OEWN-derived benchmark, not independent natural-language evaluation.",
                              "Labels inherit source synset-example associations; no project human annotation.",
                              "Heuristic scores are not calibrated probabilities."]}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    return report

def main():
    parser = argparse.ArgumentParser(description="Evaluate LS-1.5 on frozen LS-1.4 benchmark.")
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = evaluate(args.database, args.benchmark, args.output)
    print(json.dumps({"status": result["status"], "benchmark": result["benchmark"], "metrics": result["metrics"]}, indent=2))

if __name__ == "__main__":
    main()
