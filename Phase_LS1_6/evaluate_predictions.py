"""Evaluate frozen LS-1.6 predictions against source-provided test labels."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
from benchmark_core import load_jsonl, canonicalize, build_report, sha256_file


def evaluate(benchmark_path: Path, prediction_files: list[Path], output_path: Path) -> dict:
    rows = canonicalize(load_jsonl(benchmark_path))
    prediction_maps = {}
    prediction_hashes = {}
    for path in prediction_files:
        name = path.stem
        if name in prediction_maps:
            raise ValueError(f"Duplicate system name: {name}")
        mapping = {}
        for row in load_jsonl(path):
            if "id" not in row or "prediction" not in row:
                raise ValueError(f"{path.name}: each prediction needs id and prediction")
            identifier = str(row["id"])
            if identifier in mapping:
                raise ValueError(f"{path.name}: duplicate prediction id {identifier}")
            mapping[identifier] = row["prediction"]
        prediction_maps[name] = mapping
        prediction_hashes[name] = sha256_file(path)
    report = build_report(rows, prediction_maps)
    report["benchmark"] = {"filename": benchmark_path.name,
                           "sha256": sha256_file(benchmark_path)}
    report["prediction_files_sha256"] = prediction_hashes
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2, ensure_ascii=False,
                                      sort_keys=True) + "\n", encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--predictions", type=Path, action="append", required=True,
                        help="One JSONL file per system; each row has id and prediction.")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = evaluate(args.benchmark, args.predictions, args.output)
    print(json.dumps({"status": result["status"], "counts": result["counts"],
                      "test_metrics": result["test_metrics"],
                      "paired_comparisons": result["paired_comparisons"]}, indent=2))


if __name__ == "__main__":
    main()
