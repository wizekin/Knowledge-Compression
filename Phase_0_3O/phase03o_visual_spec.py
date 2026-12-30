#!/usr/bin/env python3
"""Phase 0.3O: deterministic visual-structure specification.
Abstract 2-D layout only: no geographic coordinates, image or raster is produced.
Python 3.10+, standard library only.
"""
from __future__ import annotations
import argparse, hashlib, json, sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

PHASE = "0.3O"
SCHEMA = "0.3O-1"

def canonical_json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

def digest(value: Any) -> str:
    return hashlib.sha256(canonical_json(value).encode("utf-8")).hexdigest()

def valid_digest(document: dict, field: str) -> bool:
    stored = document.get(field)
    if not isinstance(stored, str):
        return False
    payload = dict(document)
    payload.pop(field, None)
    return digest(payload) == stored

def load_json(path: str | Path) -> dict:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return value

def _unique_ids(records: list, key: str, label: str, errors: list[str]) -> set[str]:
    seen = set()
    for i, item in enumerate(records):
        if not isinstance(item, dict):
            errors.append(f"{label}[{i}] must be an object.")
            continue
        value = item.get(key)
        if not isinstance(value, str) or not value:
            errors.append(f"{label}[{i}] has no valid {key}.")
        elif value in seen:
            errors.append(f"Duplicate {label} identifier: {value}")
        else:
            seen.add(value)
    return seen

def validate_input(model: dict) -> list[str]:
    errors = []
    if model.get("phase") != "0.3N":
        errors.append("Input phase must be 0.3N.")
    if model.get("schema_version") != "0.3N-1":
        errors.append("Unsupported Phase 0.3N schema.")
    if not valid_digest(model, "model_sha256"):
        errors.append("Phase 0.3N model digest does not match its contents.")
    for field in ("source_corpus_sha256", "input_decomposition_sha256"):
        if not isinstance(model.get(field), str):
            errors.append(f"{field} is missing.")
    fields = ("locations", "measurements", "qualifier_constraints",
              "directed_edges_preserved", "incomplete_relationships_preserved",
              "context_references_preserved", "context_only_sentences",
              "review_items_preserved", "derived_checks")
    for field in fields:
        if not isinstance(model.get(field), list):
            errors.append(f"{field} must be a list.")
    if errors:
        return errors
    locs = _unique_ids(model["locations"], "location_id", "location", errors)
    measurements = _unique_ids(model["measurements"], "measurement_id", "measurement", errors)
    qualifiers = _unique_ids(model["qualifier_constraints"], "node_id", "qualifier", errors)
    _unique_ids(model["directed_edges_preserved"], "edge_id", "edge", errors)
    _unique_ids(model["context_references_preserved"], "id", "context reference", errors)
    for edge in model["directed_edges_preserved"]:
        if not isinstance(edge, dict):
            continue
        if edge.get("from_location_id") not in locs:
            errors.append(f"Edge {edge.get('edge_id')} has an unknown origin.")
        if edge.get("to_location_id") not in locs:
            errors.append(f"Edge {edge.get('edge_id')} has an unknown destination.")
        if not edge.get("evidence_span_ids"):
            errors.append(f"Edge {edge.get('edge_id')} has no evidence references.")
    for item in model["measurements"]:
        if not isinstance(item, dict):
            continue
        if not item.get("evidence_span_ids"):
            errors.append(f"Measurement {item.get('measurement_id')} has no evidence references.")
        for binding in item.get("qualifier_bindings", []):
            if binding.get("qualifier_id") not in qualifiers:
                errors.append(f"Measurement {item.get('measurement_id')} references an unknown qualifier.")
    for item in model["qualifier_constraints"]:
        if not isinstance(item, dict):
            continue
        for mid in item.get("measurement_ids", []):
            if mid not in measurements:
                errors.append(f"Qualifier {item.get('node_id')} references an unknown measurement.")
    for item in model["incomplete_relationships_preserved"]:
        if isinstance(item, dict) and item.get("no_edge_created") is not True:
            errors.append(f"Incomplete relationship {item.get('sentence_id')} must retain no_edge_created=true.")
    return errors

def _weak_components(locations: list[dict], edges: list[dict]) -> list[list[str]]:
    adjacency = {x["location_id"]: set() for x in locations}
    for edge in edges:
        a, b = edge["from_location_id"], edge["to_location_id"]
        adjacency[a].add(b)
        adjacency[b].add(a)
    remaining = set(adjacency)
    result = []
    while remaining:
        start = min(remaining)
        queue, visited = deque([start]), {start}
        remaining.remove(start)
        while queue:
            node = queue.popleft()
            for other in sorted(adjacency[node]):
                if other in remaining:
                    remaining.remove(other)
                    visited.add(other)
                    queue.append(other)
        result.append(sorted(visited))
    return sorted(result, key=lambda x: x[0])

def _layers(component: list[str], edges: list[dict]) -> tuple[dict[str, int], str]:
    members = set(component)
    outgoing = {x: set() for x in component}
    indegree = {x: 0 for x in component}
    for edge in edges:
        a, b = edge["from_location_id"], edge["to_location_id"]
        if a in members and b in members and b not in outgoing[a]:
            outgoing[a].add(b)
            indegree[b] += 1
    queue = deque(sorted(x for x in component if indegree[x] == 0))
    depth = {x: 0 for x in component}
    visited = 0
    while queue:
        node = queue.popleft()
        visited += 1
        for other in sorted(outgoing[node]):
            depth[other] = max(depth[other], depth[node] + 1)
            indegree[other] -= 1
            if indegree[other] == 0:
                queue.append(other)
    if visited != len(component):
        return {x: 0 for x in component}, "DETERMINISTIC_CYCLE_FALLBACK"
    return depth, "DETERMINISTIC_TOPOLOGICAL_LAYERS"

def _layout(model: dict) -> tuple[list[dict], dict[str, dict], dict]:
    locations, edges = model["locations"], model["directed_edges_preserved"]
    components = _weak_components(locations, edges)
    component_of = {node: i for i, members in enumerate(components) for node in members}
    depths, methods = {}, []
    for members in components:
        d, method = _layers(members, edges)
        depths.update(d)
        methods.append(method)
    groups = defaultdict(list)
    for node in sorted(depths):
        groups[(component_of[node], depths[node])].append(node)
    positions = {}
    for node in sorted(depths):
        comp, layer = component_of[node], depths[node]
        rank = groups[(comp, layer)].index(node)
        positions[node] = {"x": 120 + layer * 190,
                           "y": 110 + comp * 190 + rank * 68,
                           "component_index": comp, "layer": layer,
                           "rank_within_layer": rank}
    width = max((p["x"] for p in positions.values()), default=120) + 120
    height = max((p["y"] for p in positions.values()), default=110) + 100
    nodes = []
    for item in sorted(locations, key=lambda x: x["location_id"]):
        nodes.append({
            "primitive_id": "visual:location:" + item["location_id"],
            "kind": "LOCATION_NODE", "shape": "CIRCLE",
            **positions[item["location_id"]],
            "display_label": item.get("entity_label_candidate") or item.get("label"),
            "source_label_verbatim": item.get("label"),
            "descriptive_context_verbatim": item.get("descriptive_context"),
            "source_location_id": item["location_id"],
            "identity_status": item.get("entity_identity_status"),
            "epistemic_status": item.get("epistemic_status"),
            "evidence_span_ids": [],
        })
    layout = {
        "coordinate_space": "ABSTRACT_CANVAS_PIXELS_NOT_GEOGRAPHIC_COORDINATES",
        "algorithm": "WEAK_COMPONENTS_WITH_DETERMINISTIC_TOPOLOGICAL_LAYERS",
        "component_count": len(components),
        "components": [{"component_index": i, "location_ids": c} for i, c in enumerate(components)],
        "component_layout_methods": methods,
        "graph_panel": {"width": width, "height": height},
    }
    return nodes, positions, layout

GLYPHS = {"APPROX": "~", "GT": ">", "GTE": "≥", "LTE": "≤",
          "LT": "<", "STARTING_FROM": "FROM", "END_OF_YEAR": "YEAR_END",
          "MID_YEAR": "MID_YEAR", "CONDITION": "IF"}

def build_visual_spec(model: dict) -> dict:
    nodes, positions, layout = _layout(model)
    edges = []
    for item in sorted(model["directed_edges_preserved"], key=lambda x: x["edge_id"]):
        a, b = item["from_location_id"], item["to_location_id"]
        edges.append({
            "primitive_id": "visual:edge:" + item["edge_id"],
            "kind": "DIRECTED_RELATION", "shape": "ARROW",
            "from_location_id": a, "to_location_id": b,
            "from_xy": {"x": positions[a]["x"], "y": positions[a]["y"]},
            "to_xy": {"x": positions[b]["x"], "y": positions[b]["y"]},
            "relation_label_verbatim": item.get("relation_predicate"),
            "sentence_id": item.get("sentence_id"),
            "proposition_node_id": item.get("proposition_node_id"),
            "evidence_span_ids": list(item.get("evidence_span_ids", [])),
            "epistemic_status": item.get("epistemic_status"),
            "arrow_direction": "FROM_TO",
        })
    panel_x = layout["graph_panel"]["width"] + 100
    measurements = []
    for i, item in enumerate(sorted(model["measurements"], key=lambda x: x["measurement_id"])):
        interp, unit = item.get("numeric_interpretation", {}), item.get("unit_binding", {})
        role, unit_status = interp.get("role", "UNSPECIFIED_NUMERIC_ROLE"), unit.get("status")
        if role == "APPROXIMATE_SOURCE_VALUE":
            glyph, prefix = "APPROXIMATE_VALUE", "~"
        elif role == "LOWER_BOUND_THRESHOLD_REFERENCE":
            glyph, prefix = "LOWER_BOUND_THRESHOLD", ">"
        else:
            glyph, prefix = "SOURCE_NUMERIC_VALUE", ""
        bound_unit = unit.get("normalized_unit") if unit_status == "BOUND_SINGLE_EXPLICIT_UNIT_CANDIDATE" else None
        display = f"{prefix}{item.get('value')}"
        if bound_unit:
            display += " " + bound_unit
        elif unit_status == "AMBIGUOUS_UNIT_TO_MEASUREMENT_ASSOCIATION":
            display += " [unit association ambiguous]"
        else:
            display += " [unit unresolved]"
        measurements.append({
            "primitive_id": "visual:measurement:" + item["measurement_id"],
            "kind": "MEASUREMENT_ANNOTATION", "shape": "TEXT_CALLOUT",
            "x": panel_x, "y": 110 + i * 66, "glyph": glyph,
            "display_value": display, "source_value": item.get("value"),
            "source_field": item.get("field"), "sentence_id": item.get("sentence_id"),
            "measurement_id": item["measurement_id"], "numeric_role": role,
            "exact_value_asserted": interp.get("exact_value_asserted"),
            "unit_binding_status": unit_status,
            "qualifier_ids": [q.get("qualifier_id") for q in item.get("qualifier_bindings", [])],
            "evidence_span_ids": list(item.get("evidence_span_ids", [])),
            "epistemic_status": "SOURCE_VALUE_DISPLAY_ONLY_NOT_FACT_VERIFIED",
        })
    qualifiers = []
    q_y = 110 + len(measurements) * 66 + 45
    for i, item in enumerate(sorted(model["qualifier_constraints"], key=lambda x: x["node_id"])):
        mids = list(item.get("measurement_ids", []))
        bound = item.get("binding_status") == "BOUND_EXACT_PATH" and len(mids) == 1
        qualifiers.append({
            "primitive_id": "visual:qualifier:" + item["node_id"],
            "kind": "QUALIFIER_CONSTRAINT",
            "shape": "SOLID_MARK" if bound else "DASHED_REVIEW_CALLOUT",
            "x": panel_x, "y": q_y + i * 58,
            "glyph": GLYPHS.get(item.get("operator"), "QUALIFIER"),
            "operator": item.get("operator"),
            "source_phrase_verbatim": item.get("source_phrase"),
            "qualifier_id": item["node_id"], "measurement_ids": mids,
            "binding_status": item.get("binding_status"),
            "visual_binding": "ATTACHED_TO_UNIQUE_MEASUREMENT" if bound else "UNRESOLVED_OR_NON_UNIQUE",
            "epistemic_status": item.get("epistemic_status"),
        })
    incomplete = [{
        "primitive_id": "visual:incomplete:" + str(x.get("sentence_id")),
        "kind": "INCOMPLETE_RELATIONSHIP", "shape": "OPEN_ENDPOINT_CALLOUT",
        "sentence_id": x.get("sentence_id"), "missing_endpoint": x.get("missing_endpoint"),
        "known_origin_values": x.get("origin_values", []),
        "known_destination_values": x.get("destination_values", []),
        "no_edge_created": x.get("no_edge_created"),
        "evidence_span_ids": list(x.get("evidence_span_ids", [])),
        "epistemic_status": "INCOMPLETE_SOURCE_RELATION_NOT_COMPLETED_BY_LAYOUT",
    } for x in sorted(model["incomplete_relationships_preserved"], key=lambda x: x.get("sentence_id", ""))]
    contexts = [{
        "primitive_id": "visual:context:" + x["id"],
        "kind": "CONTEXT_REFERENCE_CALLOUT", "shape": "DASHED_CALLOUT",
        "context_reference_id": x["id"], "sentence_id": x.get("sentence_id"),
        "reference_text_verbatim": x.get("reference_text"), "status": x.get("status"),
        "candidate_antecedent_text_verbatim": x.get("candidate_antecedent_text"),
        "candidate_antecedents_verbatim": x.get("candidate_antecedents"),
        "epistemic_status": x.get("epistemic_status"),
    } for x in sorted(model["context_references_preserved"], key=lambda x: x["id"])]
    ledger = {
        "context_only_sentence_ids": [x.get("sentence_id") for x in model["context_only_sentences"]],
        "context_only_sentences_preserved": model["context_only_sentences"],
        "review_items_preserved": model["review_items_preserved"],
        "derived_checks_preserved": model["derived_checks"],
        "incomplete_relationships_preserved": model["incomplete_relationships_preserved"],
    }
    result = {
        "phase": PHASE, "implementation": "deterministic_provenance_preserving_visual_structure_specification",
        "schema_version": SCHEMA, "source_corpus_sha256": model["source_corpus_sha256"],
        "input_spatial_model_sha256": model["model_sha256"],
        "input_decomposition_sha256": model["input_decomposition_sha256"],
        "source_model_snapshot": model,
        "coordinate_space": layout["coordinate_space"], "layout": layout,
        "visual_grammar": {
            "LOCATION_NODE": "circle marker; verbatim source label retained",
            "DIRECTED_RELATION": "directed arrow; source predicate and evidence retained",
            "MEASUREMENT_ANNOTATION": "numeric callout; role-sensitive prefix and explicit unit ambiguity",
            "QUALIFIER_CONSTRAINT": "operator glyph; unresolved bindings use dashed review callout",
            "INCOMPLETE_RELATIONSHIP": "open endpoint callout; no edge is created",
            "CONTEXT_REFERENCE_CALLOUT": "dashed callout preserving resolution status",
        },
        "location_primitives": nodes, "edge_primitives": edges,
        "measurement_primitives": measurements, "qualifier_primitives": qualifiers,
        "incomplete_relationship_primitives": incomplete,
        "context_reference_primitives": contexts, "provenance_ledger": ledger,
        "round_trip_registry": {
            "location_ids": [x["location_id"] for x in model["locations"]],
            "edge_ids": [x["edge_id"] for x in model["directed_edges_preserved"]],
            "measurement_ids": [x["measurement_id"] for x in model["measurements"]],
            "qualifier_ids": [x["node_id"] for x in model["qualifier_constraints"]],
            "context_reference_ids": [x["id"] for x in model["context_references_preserved"]],
            "context_only_sentence_ids": ledger["context_only_sentence_ids"],
        },
        "summary": {
            "locations": len(nodes), "directed_relations": len(edges),
            "measurements": len(measurements), "qualifier_constraints": len(qualifiers),
            "incomplete_relationships": len(incomplete), "context_references": len(contexts),
            "context_only_sentences_not_promoted": len(model["context_only_sentences"]),
            "review_items_preserved": len(model["review_items_preserved"]),
            "weak_components": layout["component_count"],
        },
        "interpretation_limits": [
            "Canvas coordinates are abstract layout coordinates, not geographic coordinates.",
            "Node placement is topology-driven and does not assert real-world distance, bearing, or scale.",
            "Arrow direction and relation labels preserve source structure; they do not verify infrastructure facts.",
            "Measurements are annotations and are not attached to routes without explicit source binding.",
            "Ambiguous units remain ambiguous; no assignment is inferred from order or common wording.",
            "Approximate values and lower-bound thresholds retain distinct marks.",
            "Incomplete relationships remain incomplete; context-only sentences are not promoted to graph facts.",
            "This is a structured scene specification, not an image, raster, photograph, or compressed bitstream.",
            "No natural-image feature detection, image correspondence, decoding, lossless recovery, compression ratio, or semantic accuracy is demonstrated.",
        ],
        "natural_image_connection": (
            "Phase 0.3O defines a deterministic abstract visual grammar for the "
            "refined spatial structures. This traceable reference representation "
            "can support a later experiment rendering it and comparing its patterns "
            "with natural-image content. This phase itself performs no image mapping or encoding."
        ),
    }
    result["specification_sha256"] = digest(result)
    return result

def make_report(spec: dict) -> str:
    lines = [
        "# Phase 0.3O — Visual Structure Specification", "",
        f"- Schema: {spec['schema_version']}",
        f"- Input Phase 0.3N model SHA-256: {spec['input_spatial_model_sha256']}",
        f"- Specification SHA-256: {spec['specification_sha256']}",
        f"- Coordinate space: {spec['coordinate_space']}", "",
        "## Summary", "", "| Primitive group | Count |", "|---|---:|",
    ]
    for key, value in spec["summary"].items():
        lines.append(f"| {key.replace('_', ' ')} | {value} |")
    lines.extend(["", "## Measurement representation", ""])
    for item in spec["measurement_primitives"]:
        lines.append(f"- {item['measurement_id']}: {item['display_value']} ({item['numeric_role']}; exact asserted: {item['exact_value_asserted']}).")
    lines.extend(["", "## Qualifier representation", ""])
    for item in spec["qualifier_primitives"]:
        lines.append(f"- {item['qualifier_id']}: {item['glyph']} — {item['binding_status']}.")
    lines.extend(["", "## Interpretation limits", ""])
    lines.extend("- " + x for x in spec["interpretation_limits"])
    lines.extend(["", "## Natural-image connection", "", spec["natural_image_connection"], ""])
    return "\n".join(lines)

def run(input_path: str, output_dir: str) -> int:
    model = load_json(input_path)
    errors = validate_input(model)
    if errors:
        print("PHASE 0.3O BLOCKED: input validation failed.", file=sys.stderr)
        for error in errors:
            print("- " + error, file=sys.stderr)
        return 2
    spec = build_visual_spec(model)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    (output / "phase03o_visual_spec.json").write_text(
        json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (output / "phase03o_report.md").write_text(make_report(spec), encoding="utf-8")
    print("PHASE 0.3O COMPLETED")
    print(json.dumps(spec["summary"], indent=2))
    print(f"Specification SHA-256: {spec['specification_sha256']}")
    return 0

def main() -> int:
    parser = argparse.ArgumentParser(description="Create an abstract visual structure specification.")
    parser.add_argument("--input", default="Phase_0_3N/output/phase03n_refined_model.json")
    parser.add_argument("--output-dir", default="Phase_0_3O/output")
    args = parser.parse_args()
    try:
        return run(args.input, args.output_dir)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"PHASE 0.3O ERROR: {exc}", file=sys.stderr)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
