
#!/usr/bin/env python3
"""Phase 0.3M: Provenance-preserving spatial relationship model.

Builds a coordinate-free directed graph from explicit Phase 0.3L
location endpoints. Keeps measurements separate unless their endpoint
and unit relationships are explicitly established.

Python 3.10+, standard library only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict, deque
from pathlib import Path
from typing import Any


PHASE = "0.3M"
SCHEMA_VERSION = "0.3M-1"
IMPLEMENTATION = "provenance_preserving_coordinate_free_spatial_model"

DISTANCE_KEYS = {
    "distance",
    "total_route_distance",
    "converted_distance",
    "newly_constructed_distance",
    "route_distance",
    "existing_pipeline_distance",
}

UNIT_KEYS = {
    "distance_unit",
    "unit",
    "unit2",
    "unit3",
}

SPATIAL_ROLE = "LOCATION_ROLE"


def canonical_json(value: Any) -> str:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )


def sha256_json(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()


def verify_digest(document: dict[str, Any], field: str) -> bool:
    stored = document.get(field)
    if not isinstance(stored, str):
        return False
    payload = dict(document)
    payload.pop(field, None)
    return sha256_json(payload) == stored


def load_json(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return data


def validate_decomposition(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    if data.get("phase") != "0.3L":
        errors.append("Input phase must be 0.3L.")

    if data.get("schema_version") != "0.3L-1":
        errors.append("Input schema_version must be 0.3L-1.")

    if data.get("input_validation_result") != "STRUCTURAL_VALIDATION_PASS":
        errors.append("Phase 0.3L must record a passing Phase 0.3K gate.")

    if data.get("input_graph_phase") != "0.3J":
        errors.append("Phase 0.3L must identify its Phase 0.3J input.")

    if not isinstance(data.get("source_corpus_sha256"), str):
        errors.append("Missing source corpus SHA-256.")

    if not isinstance(data.get("input_graph_sha256"), str):
        errors.append("Missing input graph SHA-256.")

    if not verify_digest(data, "decomposition_sha256"):
        errors.append("Phase 0.3L decomposition digest is invalid.")

    propositions = data.get("propositions")
    if not isinstance(propositions, list):
        errors.append("propositions must be a list.")
        return errors

    seen = set()
    for index, proposition in enumerate(propositions):
        if not isinstance(proposition, dict):
            errors.append(f"Proposition at index {index} is not an object.")
            continue

        sentence_id = proposition.get("sentence_id")
        proposition_id = proposition.get("proposition_node_id")

        if not isinstance(sentence_id, str) or not sentence_id:
            errors.append(f"Proposition {index} has no sentence ID.")

        if not isinstance(proposition_id, str) or not proposition_id:
            errors.append(f"Proposition {index} has no proposition node ID.")
        elif proposition_id in seen:
            errors.append(f"Duplicate proposition node ID: {proposition_id}")
        else:
            seen.add(proposition_id)

        components = proposition.get("components")
        if not isinstance(components, list):
            errors.append(f"Proposition {sentence_id} has no components list.")
        else:
            component_ids = []
            for component_index, component in enumerate(components):
                if not isinstance(component, dict):
                    errors.append(f"Proposition {sentence_id} component {component_index} is not an object.")
                    continue
                component_id = component.get("component_id")
                if not isinstance(component_id, str) or not component_id:
                    errors.append(f"Proposition {sentence_id} component {component_index} has no component ID.")
                else:
                    component_ids.append(component_id)
                if not isinstance(component.get("slot_key"), str) or not component.get("slot_key"):
                    errors.append(f"Proposition {sentence_id} component {component_index} has no slot key.")
                if not isinstance(component.get("slot_path"), str) or not component.get("slot_path"):
                    errors.append(f"Proposition {sentence_id} component {component_index} has no slot path.")
            if len(component_ids) != len(set(component_ids)):
                errors.append(f"Proposition {sentence_id} has duplicate component IDs.")

        if not isinstance(proposition.get("evidence_span_ids"), list):
            errors.append(f"Proposition {sentence_id} has no evidence links.")

        if not isinstance(proposition.get("qualifiers"), list):
            errors.append(f"Proposition {sentence_id} has no qualifier list.")

    context_only = data.get("context_only_sentences")
    if not isinstance(context_only, list):
        errors.append("context_only_sentences must be a list.")
    else:
        for item in context_only:
            if not isinstance(item, dict):
                errors.append("A context-only record is not an object.")
            elif item.get("promoted_to_proposition") is not False:
                errors.append(
                    f"Context-only sentence {item.get('sentence_id')} "
                    "must not be promoted."
                )

    return errors


def component_map(proposition: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    result: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for component in proposition.get("components", []):
        if isinstance(component, dict):
            result[str(component.get("slot_key", ""))].append(component)
    return result


def scalar_measurements(proposition: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract explicit distance-like numeric values without guessing units."""
    components = proposition.get("components", [])
    units = [
        component for component in components
        if component.get("slot_key") in UNIT_KEYS
    ]

    measurements = []

    for component_index, component in enumerate(components):
        key = component.get("slot_key")
        value = component.get("value")

        if key not in DISTANCE_KEYS:
            continue

        if isinstance(value, bool) or not isinstance(value, (int, float)):
            continue

        if len(units) == 1:
            unit_status = "ONE_EXPLICIT_UNIT_CANDIDATE"
        elif len(units) == 0:
            unit_status = "UNIT_NOT_PRESENT"
        else:
            unit_status = "UNIT_ASSOCIATION_AMBIGUOUS"

        component_id = component.get("component_id")
        slot_path = component.get("slot_path")
        stable_component = component_id if isinstance(component_id, str) and component_id else str(component_index)
        measurements.append({
            "measurement_id": f"measurement:{proposition.get('sentence_id')}:{stable_component}",
            "sentence_id": proposition.get("sentence_id"),
            "proposition_node_id": proposition.get("proposition_node_id"),
            "component_id": component_id,
            "slot_path": slot_path,
            "field": key,
            "value": value,
            "unit_candidates": [
                {
                    "slot_key": unit.get("slot_key"),
                    "value": unit.get("value"),
                    "component_id": unit.get("component_id"),
                }
                for unit in units
            ],
            "unit_association_status": unit_status,
            "endpoint_binding_status": "NOT_BOUND_TO_ROUTE",
            "qualifier_ids": [
                qualifier.get("node_id")
                for qualifier in proposition.get("qualifiers", [])
                if isinstance(qualifier, dict)
            ],
            "evidence_span_ids": list(
                proposition.get("evidence_span_ids", [])
            ),
            "epistemic_status": "SOURCE_DERIVED_MEASUREMENT_NOT_GEOMETRY",
        })

    return measurements


def build_location_index(
    propositions: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """Use exact explicit LOCATION_ROLE values; do not normalize or merge."""
    values: list[str] = []
    for proposition in propositions:
        for component in proposition.get("components", []):
            if component.get("role_class") != SPATIAL_ROLE:
                continue
            value = component.get("value")
            if isinstance(value, str) and value.strip():
                if value not in values:
                    values.append(value)

    locations = []
    value_to_id = {}

    for index, value in enumerate(values):
        location_id = f"location:{index:04d}"
        value_to_id[value] = location_id
        locations.append({
            "location_id": location_id,
            "label": value,
            "identity_rule": "EXACT_STRING_MATCH_ONLY",
            "coordinates": None,
            "epistemic_status": "CANDIDATE_LOCATION_NOT_GEOCODED",
        })

    return locations, value_to_id


def build_topology(
    propositions: list[dict[str, Any]],
    value_to_id: dict[str, str],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    edges = []
    incomplete = []

    for proposition in propositions:
        path = proposition.get("candidate_path")
        if not isinstance(path, dict):
            continue

        sentence_id = proposition.get("sentence_id")
        status = path.get("status")

        origins = path.get("origin_values", [])
        destinations = path.get("destination_values", [])

        if status == "INCOMPLETE_PATH":
            incomplete.append({
                "sentence_id": sentence_id,
                "proposition_node_id": proposition.get("proposition_node_id"),
                "status": "INCOMPLETE_PATH",
                "origin_values": origins,
                "destination_values": destinations,
                "missing_endpoint": path.get("missing_endpoint"),
                "no_edge_created": True,
                "evidence_span_ids": proposition.get("evidence_span_ids", []),
            })
            continue

        if status != "CANDIDATE_DIRECTED_PATH":
            continue

        # Only exactly one explicit origin and destination can define
        # an unambiguous single directed edge in this phase.
        if len(origins) != 1 or len(destinations) != 1:
            incomplete.append({
                "sentence_id": sentence_id,
                "proposition_node_id": proposition.get("proposition_node_id"),
                "status": "AMBIGUOUS_ENDPOINT_CARDINALITY",
                "origin_values": origins,
                "destination_values": destinations,
                "no_edge_created": True,
                "evidence_span_ids": proposition.get("evidence_span_ids", []),
            })
            continue

        origin = origins[0]
        destination = destinations[0]

        if origin not in value_to_id or destination not in value_to_id:
            incomplete.append({
                "sentence_id": sentence_id,
                "status": "ENDPOINT_NOT_IN_LOCATION_INDEX",
                "origin_values": origins,
                "destination_values": destinations,
                "no_edge_created": True,
            })
            continue

        edges.append({
            "edge_id": f"spatial_edge:{sentence_id}",
            "sentence_id": sentence_id,
            "proposition_node_id": proposition.get("proposition_node_id"),
            "from_location_id": value_to_id[origin],
            "to_location_id": value_to_id[destination],
            "from_label": origin,
            "to_label": destination,
            "direction": "FROM_TO",
            "relation_predicate": proposition.get("predicate"),
            "relation_type": "SOURCE_EXPLICIT_ORIGIN_TO_DESTINATION",
            "distance_measurement_ids": [],
            "qualifier_ids": [
                item.get("node_id")
                for item in proposition.get("qualifiers", [])
                if isinstance(item, dict)
            ],
            "evidence_span_ids": list(
                proposition.get("evidence_span_ids", [])
            ),
            "epistemic_status": "CANDIDATE_SPATIAL_EDGE_NOT_FACT_VERIFIED",
        })

    return edges, incomplete


def calculate_topology(
    locations: list[dict[str, Any]],
    edges: list[dict[str, Any]],
) -> dict[str, Any]:
    """Calculate graph topology only; no geographic geometry is assumed."""
    ids = [location["location_id"] for location in locations]
    outgoing = {node_id: [] for node_id in ids}
    incoming = {node_id: [] for node_id in ids}
    undirected = {node_id: set() for node_id in ids}

    for edge in edges:
        source = edge["from_location_id"]
        target = edge["to_location_id"]
        outgoing[source].append(target)
        incoming[target].append(source)
        undirected[source].add(target)
        undirected[target].add(source)

    components = []
    visited = set()

    for node_id in ids:
        if node_id in visited:
            continue
        queue = deque([node_id])
        visited.add(node_id)
        group = []

        while queue:
            current = queue.popleft()
            group.append(current)
            for neighbor in sorted(undirected[current]):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)

        components.append(sorted(group))

    degree_records = []
    for node_id in ids:
        degree_records.append({
            "location_id": node_id,
            "in_degree": len(incoming[node_id]),
            "out_degree": len(outgoing[node_id]),
            "total_degree": len(incoming[node_id]) + len(outgoing[node_id]),
        })

    return {
        "directed_edge_count": len(edges),
        "location_node_count": len(locations),
        "weakly_connected_component_count": len(components),
        "weakly_connected_components": components,
        "degree_records": degree_records,
        "adjacency": {
            node_id: sorted(set(outgoing[node_id]))
            for node_id in ids
        },
        "mathematical_scope": (
            "Directed graph topology only. No coordinates, angles, "
            "Euclidean distances, or map geometry are inferred."
        ),
    }


def build_model(data: dict[str, Any]) -> dict[str, Any]:
    propositions = data["propositions"]

    locations, value_to_id = build_location_index(propositions)
    edges, incomplete = build_topology(propositions, value_to_id)

    measurements = []
    for proposition in propositions:
        measurements.extend(scalar_measurements(proposition))

    topology = calculate_topology(locations, edges)

    # Deliberately do not attach measurements to edges in this phase.
    # The input does not provide an explicit, reliable distance-to-edge
    # binding for every numeric field.
    model = {
        "phase": PHASE,
        "implementation": IMPLEMENTATION,
        "schema_version": SCHEMA_VERSION,
        "source_corpus_sha256": data["source_corpus_sha256"],
        "input_decomposition_sha256": data["decomposition_sha256"],
        "input_graph_sha256": data["input_graph_sha256"],
        "input_validation_result": data["input_validation_result"],
        "locations": locations,
        "directed_edges": edges,
        "incomplete_relationships": incomplete,
        "measurements": measurements,
        "qualifier_constraints": [
            {
                "sentence_id": proposition.get("sentence_id"),
                **qualifier,
            }
            for proposition in propositions
            for qualifier in proposition.get("qualifiers", [])
            if isinstance(qualifier, dict)
        ],
        "context_references_preserved": data.get(
            "context_references_preserved", []
        ),
        "derived_checks_preserved": data.get(
            "derived_checks_preserved", []
        ),
        "context_only_sentences": data.get("context_only_sentences", []),
        "review_items_preserved": data.get("review_items_preserved", []),
        "topology": topology,
        "summary": {
            "input_propositions": len(propositions),
            "location_nodes": len(locations),
            "directed_edges": len(edges),
            "incomplete_relationships": len(incomplete),
            "distance_measurements": len(measurements),
            "qualifier_constraints": sum(
                len(p.get("qualifiers", [])) for p in propositions
            ),
            "context_references": len(
                data.get("context_references_preserved", [])
            ),
            "derived_checks": len(data.get("derived_checks_preserved", [])),
            "context_only_sentences": len(
                data.get("context_only_sentences", [])
            ),
            "weakly_connected_components": topology[
                "weakly_connected_component_count"
            ],
        },
        "interpretation_limits": [
            "Location identity uses exact string equality only.",
            "No geocoding, coordinates, bearings, or geographic distances are generated.",
            "A directed edge requires exactly one explicit origin and destination.",
            "Incomplete or ambiguous endpoint records do not create edges.",
            "Measurements remain separate from edges unless endpoint binding is explicit.",
            "Multiple possible units are retained as ambiguous, not paired by order.",
            "Qualifiers and evidence links are preserved as provenance.",
            "Graph connectivity does not prove a physical pipeline connection.",
            "No natural-image feature detection or image encoding is performed.",
            "No compression ratio or semantic accuracy score is claimed.",
        ],
        "natural_image_connection": (
            "This phase creates a coordinate-free mathematical graph of "
            "explicit spatial relations, plus separate measurement and "
            "constraint records. A later phase can investigate whether "
            "natural-image structures can represent these graph elements. "
            "No image mapping is established here."
        ),
    }

    model["model_sha256"] = sha256_json(model)
    return model


def make_report(model: dict[str, Any]) -> str:
    summary = model["summary"]
    lines = [
        "# Phase 0.3M — Spatial Relationship Model",
        "",
        f"- Schema: `{model['schema_version']}`",
        f"- Source corpus SHA-256: `{model['source_corpus_sha256']}`",
        f"- Input decomposition SHA-256: `{model['input_decomposition_sha256']}`",
        f"- Model SHA-256: `{model['model_sha256']}`",
        "",
        "## Summary",
        "",
        "| Measure | Count |",
        "|---|---:|",
    ]

    for key, value in summary.items():
        lines.append(f"| {key.replace('_', ' ')} | {value} |")

    lines.extend(["", "## Directed relationships", ""])
    for edge in model["directed_edges"]:
        lines.append(
            f"- {edge['sentence_id']}: "
            f"`{edge['from_label']}` → `{edge['to_label']}` "
            f"({edge['relation_predicate']})"
        )

    lines.extend(["", "## Incomplete relationships", ""])
    for item in model["incomplete_relationships"]:
        lines.append(
            f"- {item['sentence_id']}: {item['status']}; "
            f"no edge created."
        )

    lines.extend(["", "## Distance measurements", ""])
    for measurement in model["measurements"]:
        lines.append(
            f"- {measurement['sentence_id']} / "
            f"{measurement['field']}: {measurement['value']}; "
            f"unit status: {measurement['unit_association_status']}; "
            f"endpoint status: {measurement['endpoint_binding_status']}."
        )

    lines.extend(["", "## Topology", ""])
    lines.append(
        f"- Weakly connected components: "
        f"{model['topology']['weakly_connected_component_count']}"
    )
    lines.append(
        "- This is graph connectivity, not a verified physical network."
    )

    lines.extend(["", "## Interpretation limits", ""])
    lines.extend(
        f"- {item}" for item in model["interpretation_limits"]
    )

    lines.extend([
        "",
        "## Natural-image connection",
        "",
        model["natural_image_connection"],
        "",
    ])
    return "\n".join(lines)


def run(
    input_path: str | Path,
    output_dir: str | Path,
) -> int:
    data = load_json(input_path)
    errors = validate_decomposition(data)

    if errors:
        print("PHASE 0.3M BLOCKED: input gate failed.", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 2

    model = build_model(data)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    json_path = output / "phase03m_spatial_model.json"
    report_path = output / "phase03m_report.md"

    json_path.write_text(
        json.dumps(model, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    report_path.write_text(make_report(model), encoding="utf-8")

    print("PHASE 0.3M COMPLETED")
    print(f"JSON: {json_path}")
    print(f"Report: {report_path}")
    print(json.dumps(model["summary"], indent=2))
    print(f"Model SHA-256: {model['model_sha256']}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build a coordinate-free spatial relationship model."
    )
    parser.add_argument(
        "--input",
        default=str(Path(__file__).resolve().parents[1] / "Phase_0_3L" / "output" / "phase03l_decomposition.json"),
    )
    parser.add_argument("--output-dir", default="output")
    args = parser.parse_args()

    try:
        return run(args.input, args.output_dir)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"PHASE 0.3M ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
