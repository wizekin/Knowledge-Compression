"""Integrated evaluation of lexical predictions and typed OEWN relation retrieval.

This phase joins the frozen LS-1.11 test labels, unchanged LS-1.12 predictions,
and LS-1.14 OEWN graph. It measures agreement and graph connectivity as
separate signals; it does not treat WordNet paths as gold semantic labels.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

import sys

# Support both package imports (unit tests) and direct script execution (CI).
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
if str(REPOSITORY_ROOT) not in sys.path:
    sys.path.insert(0, str(REPOSITORY_ROOT))

from Phase_LS1_14.build_semantic_network import (
    MAX_DEPTH, RELATION_NAMES, retrieve_from_synset, sha256_file,
)

FORMAT = "KC-LS115-INTEGRATED-LEXICAL-SEMANTIC-EVALUATION"
SYSTEMS = ("ls12", "ls13", "ls15")


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as stream:
        for number, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                value = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{number}: invalid JSON") from exc
            if not isinstance(value, dict):
                raise ValueError(f"{path}:{number}: expected object")
            rows.append(value)
    if not rows:
        raise ValueError(f"empty JSONL: {path}")
    return rows


def validate_inputs(benchmark: Path, qualification: Path,
                    predictions_dir: Path) -> tuple[list[dict], dict, dict]:
    report = json.loads(qualification.read_text(encoding="utf-8"))
    if report.get("format") != "KC-LS111-SOURCE-QUALIFIED-BENCHMARK":
        raise ValueError("unexpected LS-1.11 qualification report")
    primary = report.get("primary_benchmark", {})
    if report.get("status") != "frozen" or primary.get("sha256") != sha256_file(benchmark):
        raise ValueError("LS-1.11 benchmark is not frozen or hash does not match")
    rows = load_jsonl(benchmark)
    ids = set()
    for row in rows:
        if row.get("split") == "test":
            identifier = str(row.get("id", ""))
            if not identifier or identifier in ids:
                raise ValueError("missing or duplicate test benchmark ID")
            ids.add(identifier)
            if not isinstance(row.get("label"), bool):
                raise ValueError(f"invalid gold label: {identifier}")
    if not ids:
        raise ValueError("no held-out test rows")
    predictions = {}
    for system in SYSTEMS:
        values = load_jsonl(predictions_dir / f"{system}.jsonl")
        actual = [str(item.get("id", "")) for item in values]
        if len(actual) != len(set(actual)) or set(actual) != ids:
            raise ValueError(f"{system} predictions do not exactly cover test IDs")
        lookup = {str(item["id"]): item for item in values}
        for row in rows:
            if row.get("split") != "test":
                continue
            item = lookup[str(row["id"])]
            if item.get("gold") is not row["label"]:
                raise ValueError(f"{system} gold-label mismatch: {row['id']}")
            for field in ("source", "lemma", "pos"):
                if str(item.get(field)) != str(row.get(field)):
                    raise ValueError(f"{system} {field} mismatch: {row['id']}")
            for field in ("target1_sense_id", "target2_sense_id"):
                value = item.get(field)
                if value is not None and not isinstance(value, str):
                    raise ValueError(f"invalid {field}: {row['id']}")
        predictions[system] = lookup
    return [row for row in rows if row.get("split") == "test"], report, predictions


def graph_features(connection: sqlite3.Connection, left: str | None,
                   right: str | None, cache: dict | None = None) -> dict:
    key = (left, right)
    if cache is not None and key in cache:
        return cache[key]
    if not left or not right:
        result = {"available": False, "same_synset": None,
                  "direct_relation": None, "reachable_within_three_hops": None,
                  "relation_types": [], "minimum_path_depth": None}
    else:
        exists = connection.execute(
            "SELECT 1 FROM synsets WHERE synset_id = ?", (left,)
        ).fetchone()
        target_exists = connection.execute(
            "SELECT 1 FROM synsets WHERE synset_id = ?", (right,)
        ).fetchone()
        if exists is None or target_exists is None:
            result = {"available": False, "same_synset": left == right,
                      "direct_relation": None, "reachable_within_three_hops": None,
                      "relation_types": [], "minimum_path_depth": None}
        elif left == right:
            result = {"available": True, "same_synset": True, "direct_relation": False,
                      "reachable_within_three_hops": True, "relation_types": [],
                      "minimum_path_depth": 0, "path_relation_symbols": []}
        else:
            direct = connection.execute(
                "SELECT symbol FROM relations WHERE source_synset_id = ? AND target_synset_id = ? ORDER BY symbol",
                (left, right),
            ).fetchall()
            frontier = [(left, ())]
            seen = {left}
            paths = []
            for depth in range(1, MAX_DEPTH + 1):
                next_frontier = []
                for node, symbols in frontier:
                    edges = connection.execute(
                        "SELECT symbol, target_synset_id FROM relations WHERE source_synset_id = ? ORDER BY symbol, target_synset_id",
                        (node,),
                    ).fetchall()
                    for edge in edges:
                        target = edge["target_synset_id"]
                        path_symbols = symbols + (edge["symbol"],)
                        if target == right:
                            paths.append(path_symbols)
                        elif target not in seen:
                            seen.add(target)
                            next_frontier.append((target, path_symbols))
                if paths:
                    break
                frontier = next_frontier
                if not frontier:
                    break
            result = {
                "available": True, "same_synset": False,
                "direct_relation": bool(direct),
                "reachable_within_three_hops": bool(paths),
                "relation_types": sorted({RELATION_NAMES.get(row["symbol"], "unknown") for row in direct}),
                "path_relation_symbols": sorted({symbol for path in paths for symbol in path}),
                "minimum_path_depth": len(paths[0]) if paths else None,
            }
    if cache is not None:
        cache[key] = result
    return result

def summarize(rows: list[dict]) -> dict:
    total = len(rows)
    available = [row for row in rows if row["graph"]["available"]]
    def count(key):
        return sum(row["graph"].get(key) is True for row in available)
    same = [row for row in available if row["graph"]["same_synset"] is True]
    different = [row for row in available if row["graph"]["same_synset"] is False]
    def rate(values, key):
        return (sum(item["graph"].get(key) is True for item in values) / len(values)
                if values else None)
    return {
        "instances": total, "graph_available": len(available),
        "graph_availability": len(available) / total if total else 0.0,
        "same_predicted_synset": count("same_synset"),
        "direct_relation_count": count("direct_relation"),
        "reachable_within_three_hops_count": count("reachable_within_three_hops"),
        "direct_relation_rate_among_distinct_synsets": rate(different, "direct_relation"),
        "three_hop_reachability_rate_among_distinct_synsets": rate(different, "reachable_within_three_hops"),
        "same_synset_by_gold_label": {
            str(label).lower(): sum(r["graph"]["same_synset"] is True for r in available if r["gold"] is label)
            for label in (True, False)
        },
        "direct_relation_by_gold_label": {
            str(label).lower(): sum(r["graph"]["direct_relation"] is True for r in available if r["gold"] is label)
            for label in (True, False)
        },
    }


def evaluate(benchmark: Path, qualification: Path, predictions_dir: Path,
             database: Path, output_dir: Path) -> dict:
    test_rows, qualification_report, predictions = validate_inputs(
        benchmark, qualification, predictions_dir
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    per_system = {}
    all_records = []
    with sqlite3.connect(str(database)) as connection:
        connection.row_factory = sqlite3.Row
        metadata = {r["key"]: r["value"] for r in connection.execute(
            "SELECT key, value FROM metadata ORDER BY key")}
        if not metadata.get("resource", "").startswith("Open English WordNet 2026"):
            raise ValueError("LS-1.15 requires the pinned Open English WordNet 2026 database")
        required = {"synsets", "relations"}
        present = {r["name"] for r in connection.execute(
            "SELECT name FROM sqlite_master WHERE type='table'")}
        if not required.issubset(present):
            raise ValueError("OEWN database is missing required graph tables")
        graph_cache = {}
        for system in SYSTEMS:
            records = []
            for row in test_rows:
                prediction = predictions[system][str(row["id"])]
                graph = graph_features(connection, prediction.get("target1_sense_id"),
                                       prediction.get("target2_sense_id"), graph_cache)
                record = {
                    "id": str(row["id"]), "source": row["source"], "pos": row["pos"],
                    "gold": row["label"], "lexical_prediction": prediction.get("prediction"),
                    "prediction_status": prediction.get("status"),
                    "target1_sense_id": prediction.get("target1_sense_id"),
                    "target2_sense_id": prediction.get("target2_sense_id"),
                    "graph": graph,
                }
                records.append(record)
            path = output_dir / f"{system}_integrated.jsonl"
            with path.open("w", encoding="utf-8", newline="\n") as stream:
                for record in records:
                    stream.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
            per_system[system] = {
                "lexical_prediction_coverage": sum(r["lexical_prediction"] is not None for r in records) / len(records),
                "graph_features": summarize(records),
                "by_source": {
                    source: summarize([r for r in records if r["source"] == source])
                    for source in sorted({r["source"] for r in records})
                },
                "by_pos": {
                    pos: summarize([r for r in records if str(r["pos"]) == pos])
                    for pos in sorted({str(r["pos"]) for r in records})
                },
                "records_sha256": sha256_file(path),
            }
            all_records.extend(records)
    report = {
        "format": FORMAT, "version": "1.0.0", "status": "completed",
        "task": "integrated analysis of LS-1.12 lexical predictions and LS-1.14 typed OEWN graph connectivity",
        "benchmark": {"sha256": sha256_file(benchmark), "test_instances": len(test_rows),
                      "sources": qualification_report["primary_benchmark"]["sources"]},
        "prediction_inputs": {
            system: {"sha256": sha256_file(predictions_dir / f"{system}.jsonl")}
            for system in SYSTEMS
        },
        "oewn_database_sha256": sha256_file(database),
        "graph_feature_cache_entries": len(graph_cache),
        "oewn_resource": metadata.get("resource"),
        "systems": per_system,
        "interpretation": {
            "same_synset": "Equality of the two LS-1.12 predicted OEWN synset IDs; not independent source-sense alignment.",
            "direct_relation": "At least one recorded directed OEWN relation from the first predicted synset to the second.",
            "three_hop_reachability": "A directed path of at most three recorded OEWN edges; navigation evidence only.",
            "gold_label": "Unchanged LS-1.11 source-specific sense-ID equality label.",
            "no_fusion_claim": "Graph features are diagnostic and are not combined into a new classifier or used to alter predictions.",
        },
        "limitations": [
            "This is an integrated diagnostic of existing outputs, not a new semantic-accuracy benchmark or trained fusion model.",
            "OEWN graph connectivity is resource-internal evidence and does not independently validate source-specific sense labels.",
            "A missing graph path does not imply semantic unrelatedness; OEWN is incomplete and relations are typed/directed.",
            "A multi-hop path is not automatically transitive entailment.",
            "The primary benchmark measures binary same/different source-sense discrimination, not broad prose understanding.",
            "No human annotation, adjudication, participant study, LLM label generation, embeddings, or neural model is used.",
            "Semantic-domain and grammatical-construction labels remain unavailable in the frozen primary benchmark.",
        ],
    }
    (output_dir / "integrated_report.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8")
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--benchmark", type=Path, required=True)
    parser.add_argument("--qualification-report", type=Path, required=True)
    parser.add_argument("--predictions-dir", type=Path, required=True)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    report = evaluate(args.benchmark, args.qualification_report, args.predictions_dir,
                      args.database, args.output_dir)
    print(json.dumps({"status": report["status"], "benchmark": report["benchmark"],
                      "systems": {k: v["graph_features"] for k, v in report["systems"].items()}},
                     indent=2))


if __name__ == "__main__":
    main()
