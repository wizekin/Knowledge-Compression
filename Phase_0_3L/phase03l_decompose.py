
#!/usr/bin/env python3
"""Phase 0.3L: Semantic Graph Decomposition.

Standard-library-only transformation of a validated Phase 0.3J graph
into traceable semantic components, candidate landmarks, and paths.

This is structural preparation, not semantic verification or image encoding.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


PHASE = "0.3L"
IMPLEMENTATION = "deterministic_semantic_graph_decomposition"
SCHEMA_VERSION = "0.3L-1"

ENTITY_KEYS = {
    "subject", "actor", "agent", "object", "patient", "owner",
    "operator", "operators", "organization", "organisation",
    "company", "facility", "plant", "person", "customer",
    "commodity", "origin_entity", "destination_entity",
}

LOCATION_KEYS = {
    "origin", "destination", "location", "place", "site",
    "facility_location", "route_origin", "route_destination",
}

QUANTITY_KEYS = {
    "quantity", "distance", "total_route_distance",
    "converted_distance", "newly_constructed_distance",
    "capacity", "amount", "volume", "rate",
}

TIME_KEYS = {
    "time", "date", "year", "period", "deadline",
    "start_time", "end_time",
}

QUALIFIER_OPERATORS = {
    "APPROX", "GT", "GTE", "LT", "LTE",
    "STARTING_FROM", "END_OF_YEAR", "MID_YEAR", "CONDITION",
}


def load_json(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return value


def canonical_json(value: Any) -> str:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def canonical_hash(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def graph_digest_is_valid(graph: dict[str, Any]) -> bool:
    stored = graph.get("graph_sha256")
    if not isinstance(stored, str):
        return False
    payload = dict(graph)
    payload.pop("graph_sha256", None)
    return canonical_hash(payload) == stored


def flatten_slots(
    value: Any,
    path: tuple[str, ...] = (),
) -> list[dict[str, Any]]:
    """Flatten nested dictionaries/lists without changing leaf values."""
    leaves: list[dict[str, Any]] = []

    if isinstance(value, dict):
        for key, child in value.items():
            leaves.extend(flatten_slots(child, path + (str(key),)))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            leaves.extend(flatten_slots(child, path + (f"[{index}]",)))
    else:
        leaves.append({
            "path": ".".join(path),
            "key": path[-1] if path else "",
            "value": value,
        })

    return leaves


def classify_slot_key(key: str) -> str:
    """Classify only from the explicit slot key, never from its value."""
    normalized = key.strip().lower().replace("-", "_").replace(" ", "_")

    if normalized in LOCATION_KEYS:
        return "LOCATION_ROLE"
    if normalized in ENTITY_KEYS:
        return "ENTITY_ROLE"
    if normalized in QUANTITY_KEYS:
        return "QUANTITY_ATTRIBUTE"
    if normalized in TIME_KEYS:
        return "TIME_ATTRIBUTE"
    if normalized in {"action", "predicate", "relation", "event"}:
        return "ACTION_ATTRIBUTE"
    if normalized.endswith("_unit") or normalized in {"unit", "unit2", "unit3"}:
        return "UNIT_ATTRIBUTE"
    return "OTHER_ATTRIBUTE"


def node_index(graph: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    result: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for node in graph.get("nodes", []):
        if isinstance(node, dict):
            result[str(node.get("type", ""))].append(node)
    return result


def validate_inputs(
    graph: dict[str, Any],
    validation: dict[str, Any],
) -> list[str]:
    errors: list[str] = []

    if graph.get("phase") != "0.3J":
        errors.append("Graph phase must be 0.3J.")

    if graph.get("schema_version") != "0.3J-1":
        errors.append("Graph schema_version must be 0.3J-1.")

    if validation.get("phase") != "0.3K":
        errors.append("Validation report phase must be 0.3K.")

    saved_report_hash = validation.get("report_sha256")
    validation_body = dict(validation)
    validation_body.pop("report_sha256", None)
    if not isinstance(saved_report_hash, str) or canonical_hash(validation_body) != saved_report_hash:
        errors.append("Phase 0.3K validation report digest is missing or invalid.")

    if validation.get("validation_result") != "STRUCTURAL_VALIDATION_PASS":
        errors.append(
            "Phase 0.3K validation_result must equal "
            "STRUCTURAL_VALIDATION_PASS."
        )

    counts = validation.get("counts")
    if not isinstance(counts, dict):
        errors.append("Phase 0.3K report must contain a counts object.")
    elif counts.get("errors") != 0:
        errors.append("Phase 0.3K must report exactly zero structural errors.")

    graph_hash = graph.get("source_corpus_sha256")
    validation_hash = validation.get("source_corpus_sha256")
    if not graph_hash or graph_hash != validation_hash:
        errors.append("Source corpus SHA-256 does not match between J and K.")

    if not graph_digest_is_valid(graph):
        errors.append("Phase 0.3J graph digest is missing or invalid.")
    validated_graph_hash = validation.get("graph_sha256") or validation.get("input_graph_sha256")
    if not isinstance(validated_graph_hash, str) or validated_graph_hash != graph.get("graph_sha256"):
        errors.append("Phase 0.3K report does not bind this exact Phase 0.3J graph digest.")

    nodes = graph.get("nodes")
    if not isinstance(nodes, list):
        errors.append("Graph nodes must be a list.")
        return errors

    ids = [
        node.get("id")
        for node in nodes
        if isinstance(node, dict)
    ]
    if len(ids) != len(nodes):
        errors.append("Every graph node must be a JSON object.")
    if any(not isinstance(node_id, str) or not node_id for node_id in ids):
        errors.append("Every graph node must have a non-empty string ID.")
    if len(ids) != len(set(ids)):
        errors.append("Graph node IDs must be unique.")

    return errors


def build_sentence_indexes(
    graph: dict[str, Any],
) -> tuple[dict[str, dict[str, Any]], dict[str, list[dict[str, Any]]]]:
    sentences: dict[str, dict[str, Any]] = {}
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)

    for node in graph.get("nodes", []):
        if not isinstance(node, dict):
            continue
        sentence_id = node.get("sentence_id")
        if not isinstance(sentence_id, str):
            continue
        grouped[sentence_id].append(node)
        if node.get("type") == "source_sentence":
            sentences[sentence_id] = node

    return sentences, grouped


def decompose_proposition(
    proposition: dict[str, Any],
    sentence: dict[str, Any] | None,
    related_nodes: list[dict[str, Any]],
) -> dict[str, Any]:
    sentence_id = proposition.get("sentence_id")
    slots = proposition.get("slots", {})
    if not isinstance(slots, dict):
        slots = {}

    leaves = flatten_slots(slots)
    components: list[dict[str, Any]] = []
    landmarks: list[dict[str, Any]] = []

    for index, leaf in enumerate(leaves):
        role = classify_slot_key(leaf["key"])
        component = {
            "component_id": f"component:{sentence_id}:{index}",
            "slot_path": leaf["path"],
            "slot_key": leaf["key"],
            "role_class": role,
            "value": leaf["value"],
        }
        components.append(component)

        if role in {"ENTITY_ROLE", "LOCATION_ROLE"} and leaf["value"] not in (None, ""):
            landmarks.append({
                "landmark_id": f"landmark:{sentence_id}:{index}",
                "source_component_id": component["component_id"],
                "slot_path": leaf["path"],
                "landmark_role": role,
                "value": leaf["value"],
                "status": "CANDIDATE_LANDMARK_FROM_EXPLICIT_SLOT",
            })

    origin_values = [
        item["value"] for item in leaves
        if item["key"].lower() == "origin" and item["value"] not in (None, "")
    ]
    destination_values = [
        item["value"] for item in leaves
        if item["key"].lower() == "destination" and item["value"] not in (None, "")
    ]

    candidate_path = None
    if origin_values or destination_values:
        if origin_values and destination_values:
            candidate_path = {
                "status": "CANDIDATE_DIRECTED_PATH",
                "direction": "origin_to_destination",
                "origin_values": origin_values,
                "destination_values": destination_values,
                "basis": "EXPLICIT_ORIGIN_AND_DESTINATION_SLOT_KEYS",
            }
        else:
            candidate_path = {
                "status": "INCOMPLETE_PATH",
                "direction": None,
                "origin_values": origin_values,
                "destination_values": destination_values,
                "missing_endpoint": (
                    "destination" if origin_values else "origin"
                ),
                "basis": "ONLY_ONE_EXPLICIT_ENDPOINT_SLOT_FOUND",
            }

    evidence_ids = sorted(
        node["id"] for node in related_nodes
        if node.get("type") == "source_text_span"
        and isinstance(node.get("id"), str)
    )
    qualifier_ids = sorted(
        node["id"] for node in related_nodes
        if node.get("type") == "qualifier_constraint"
        and isinstance(node.get("id"), str)
    )
    context_ids = sorted(
        node["id"] for node in related_nodes
        if node.get("type") == "context_reference"
        and isinstance(node.get("id"), str)
    )
    derived_check_ids = sorted(
        node["id"] for node in related_nodes
        if node.get("type") == "derived_consistency_check"
        and isinstance(node.get("id"), str)
    )

    qualifiers = []
    for node in related_nodes:
        if node.get("type") != "qualifier_constraint":
            continue
        qualifiers.append({
            "node_id": node.get("id"),
            "path": node.get("path"),
            "operator": node.get("operator"),
            "source_phrase": node.get("source_phrase"),
            "numeric_threshold": node.get("numeric_threshold"),
            "numeric_limit": node.get("numeric_limit"),
            "unit": node.get("unit"),
            "period": node.get("period"),
            "epistemic_status": node.get("epistemic_status"),
        })

    return {
        "sentence_id": sentence_id,
        "source_sentence": sentence.get("text") if sentence else None,
        "proposition_node_id": proposition.get("id"),
        "predicate": proposition.get("predicate"),
        "frame_id": proposition.get("frame_id"),
        "epistemic_status": proposition.get("epistemic_status"),
        "original_slots": slots,
        "components": components,
        "candidate_landmarks": landmarks,
        "candidate_path": candidate_path,
        "qualifiers": qualifiers,
        "evidence_span_ids": evidence_ids,
        "context_reference_ids": context_ids,
        "derived_check_ids": derived_check_ids,
    }


def build_decomposition(graph: dict[str, Any]) -> dict[str, Any]:
    sentences, grouped = build_sentence_indexes(graph)

    propositions = [
        node for node in graph.get("nodes", [])
        if isinstance(node, dict)
        and node.get("type") == "candidate_proposition"
    ]

    proposition_records = []
    proposition_sentence_ids = set()

    for proposition in propositions:
        sentence_id = proposition.get("sentence_id")
        proposition_sentence_ids.add(sentence_id)
        proposition_records.append(
            decompose_proposition(
                proposition,
                sentences.get(sentence_id),
                grouped.get(sentence_id, []),
            )
        )

    context_only = []
    for sentence_id, sentence in sorted(sentences.items()):
        if sentence.get("extraction_status") == "UNSUPPORTED":
            context_only.append({
                "sentence_id": sentence_id,
                "source_sentence": sentence.get("text"),
                "status": "UNSUPPORTED_CONTEXT_ONLY_NOT_A_PROPOSITION",
                "promoted_to_proposition": False,
            })
        elif sentence_id not in proposition_sentence_ids:
            context_only.append({
                "sentence_id": sentence_id,
                "source_sentence": sentence.get("text"),
                "status": "NO_CANDIDATE_PROPOSITION_NODE",
                "promoted_to_proposition": False,
            })

    context_references = [
        node for node in graph.get("nodes", [])
        if isinstance(node, dict) and node.get("type") == "context_reference"
    ]
    derived_checks = [
        node for node in graph.get("nodes", [])
        if isinstance(node, dict)
        and node.get("type") == "derived_consistency_check"
    ]

    review_items = graph.get("review_items", [])
    if not isinstance(review_items, list):
        review_items = []

    role_counts = Counter()
    landmark_count = 0
    path_count = 0
    incomplete_path_count = 0

    for record in proposition_records:
        role_counts.update(
            component["role_class"] for component in record["components"]
        )
        landmark_count += len(record["candidate_landmarks"])
        if record["candidate_path"]:
            if record["candidate_path"]["status"] == "CANDIDATE_DIRECTED_PATH":
                path_count += 1
            else:
                incomplete_path_count += 1

    result = {
        "phase": PHASE,
        "implementation": IMPLEMENTATION,
        "schema_version": SCHEMA_VERSION,
        "source_corpus_sha256": graph.get("source_corpus_sha256"),
        "input_graph_sha256": graph.get("graph_sha256"),
        "input_graph_phase": graph.get("phase"),
        "input_graph_schema_version": graph.get("schema_version"),
        "input_validation_result": "STRUCTURAL_VALIDATION_PASS",
        "propositions": proposition_records,
        "context_only_sentences": context_only,
        "context_references_preserved": context_references,
        "derived_checks_preserved": derived_checks,
        "review_items_preserved": review_items,
        "summary": {
            "source_sentences": len(sentences),
            "candidate_propositions": len(proposition_records),
            "context_only_sentences": len(context_only),
            "components": sum(len(p["components"]) for p in proposition_records),
            "candidate_landmarks": landmark_count,
            "candidate_directed_paths": path_count,
            "incomplete_paths": incomplete_path_count,
            "qualifier_links": sum(len(p["qualifiers"]) for p in proposition_records),
            "evidence_span_links": sum(len(p["evidence_span_ids"]) for p in proposition_records),
            "context_reference_nodes": len(context_references),
            "derived_check_nodes": len(derived_checks),
            "review_items": len(review_items),
            "component_role_counts": dict(sorted(role_counts.items())),
        },
        "interpretation_limits": [
            "Slot classification uses explicit slot keys, not semantic inference from values.",
            "Candidate landmarks are structural role candidates, not verified real-world entities.",
            "Candidate paths are emitted only when explicit origin and destination slots exist.",
            "Missing path endpoints are never inferred.",
            "Evidence links preserve provenance; they do not prove factual truth.",
            "Unsupported sentences remain context-only and are not promoted to propositions.",
            "This phase does not detect natural-image patterns or encode text into images.",
            "No compression ratio or generalization performance is claimed.",
        ],
        "natural_image_connection": (
            "This decomposition creates explicit abstract components and "
            "candidate relations that a later phase may investigate as "
            "possible counterparts to landmarks and paths in natural images. "
            "No image correspondence is established in this phase."
        ),
    }

    result["decomposition_sha256"] = canonical_hash(result)
    return result


def make_markdown(result: dict[str, Any]) -> str:
    summary = result["summary"]
    lines = [
        "# Phase 0.3L — Semantic Graph Decomposition",
        "",
        f"- Schema: `{result['schema_version']}`",
        f"- Source corpus SHA-256: `{result['source_corpus_sha256']}`",
        f"- Input graph SHA-256: `{result['input_graph_sha256']}`",
        f"- Decomposition SHA-256: `{result['decomposition_sha256']}`",
        "",
        "## Summary",
        "",
        "| Measure | Count |",
        "|---|---:|",
    ]

    for key in (
        "source_sentences", "candidate_propositions", "context_only_sentences",
        "components", "candidate_landmarks", "candidate_directed_paths",
        "incomplete_paths", "qualifier_links", "evidence_span_links",
        "context_reference_nodes", "derived_check_nodes", "review_items",
    ):
        lines.append(f"| {key.replace('_', ' ')} | {summary[key]} |")

    lines.extend(["", "## Component role counts", ""])
    for role, count in summary["component_role_counts"].items():
        lines.append(f"- {role}: {count}")

    lines.extend(["", "## Candidate paths", ""])
    for proposition in result["propositions"]:
        path = proposition["candidate_path"]
        if path is not None:
            lines.append(
                f"- {proposition['sentence_id']}: "
                f"{path['status']} — "
                f"origins={path['origin_values']!r}; "
                f"destinations={path['destination_values']!r}"
            )

    lines.extend([
        "",
        "## Limitations",
        "",
    ])
    lines.extend(f"- {item}" for item in result["interpretation_limits"])
    lines.extend([
        "",
        "## Natural-image connection",
        "",
        result["natural_image_connection"],
        "",
    ])
    return "\n".join(lines)


def run(
    graph_path: str | Path,
    validation_path: str | Path,
    output_dir: str | Path,
) -> int:
    graph = load_json(graph_path)
    validation = load_json(validation_path)

    errors = validate_inputs(graph, validation)
    if errors:
        print("PHASE 0.3L BLOCKED: input gate failed.", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 2

    result = build_decomposition(graph)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    json_path = output / "phase03l_decomposition.json"
    report_path = output / "phase03l_report.md"

    json_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    report_path.write_text(make_markdown(result), encoding="utf-8")

    print("PHASE 0.3L COMPLETED")
    print(f"JSON: {json_path}")
    print(f"Report: {report_path}")
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Decompose a validated Phase 0.3J candidate graph."
    )
    parser.add_argument(
        "--graph",
        default=str(Path(__file__).resolve().parents[1] / "Phase_0_3J" / "output" / "phase03j_candidate_graph.json"),
    )
    parser.add_argument(
        "--validation",
        default=str(Path(__file__).resolve().parents[1] / "Phase_0_3K" / "output" / "phase03k_validation.json"),
    )
    parser.add_argument("--output-dir", default="output")
    args = parser.parse_args()

    try:
        return run(args.graph, args.validation, args.output_dir)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"PHASE 0.3L ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
