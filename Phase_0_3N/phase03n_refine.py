
#!/usr/bin/env python3
"""Phase 0.3N: Spatial model refinement and constraint binding.

Python 3.10+, standard library only.

Inputs:
  Phase 0.3L decomposition JSON
  Phase 0.3M spatial model JSON

Outputs:
  output/phase03n_refined_model.json
  output/phase03n_report.md
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path
from typing import Any


PHASE = "0.3N"
SCHEMA = "0.3N-1"

UNIT_NORMALIZATION = {
    "kilometre": "km",
    "kilometres": "km",
    "kilometer": "km",
    "kilometers": "km",
}

DISTANCE_FIELDS = {
    "distance",
    "total_route_distance",
    "converted_distance",
    "newly_constructed_distance",
    "route_distance",
    "existing_pipeline_distance",
}


def canonical_json(value: Any) -> str:
    return json.dumps(
        value, ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )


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
    with Path(path).open("r", encoding="utf-8") as handle:
        value = json.load(handle)
    if not isinstance(value, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return value


def validate_inputs(l_model: dict, m_model: dict) -> list[str]:
    errors = []

    if l_model.get("phase") != "0.3L":
        errors.append("Phase 0.3L input has an incorrect phase.")

    if l_model.get("schema_version") != "0.3L-1":
        errors.append("Unsupported Phase 0.3L schema.")

    if not valid_digest(l_model, "decomposition_sha256"):
        errors.append("Phase 0.3L digest does not match its contents.")

    if m_model.get("phase") != "0.3M":
        errors.append("Phase 0.3M input has an incorrect phase.")

    if m_model.get("schema_version") != "0.3M-1":
        errors.append("Unsupported Phase 0.3M schema.")

    if m_model.get("input_validation_result") != "STRUCTURAL_VALIDATION_PASS":
        errors.append("Phase 0.3M input gate did not pass.")

    if not valid_digest(m_model, "model_sha256"):
        errors.append("Phase 0.3M digest does not match its contents.")

    if (
        m_model.get("input_decomposition_sha256")
        != l_model.get("decomposition_sha256")
    ):
        errors.append("Phase 0.3M does not reference this Phase 0.3L file.")

    if (
        m_model.get("source_corpus_sha256")
        != l_model.get("source_corpus_sha256")
    ):
        errors.append("Source corpus hashes do not match.")

    if (
        m_model.get("input_graph_sha256")
        != l_model.get("input_graph_sha256")
    ):
        errors.append("Input graph hashes do not match.")

    if not isinstance(l_model.get("propositions"), list):
        errors.append("Phase 0.3L propositions must be a list.")

    if not isinstance(m_model.get("measurements"), list):
        errors.append("Phase 0.3M measurements must be a list.")

    if isinstance(l_model.get("propositions"), list) and isinstance(m_model.get("measurements"), list):
        props = proposition_index(l_model)
        seen_measurement_ids = set()
        for measurement in m_model["measurements"]:
            if not isinstance(measurement, dict):
                errors.append("Measurement entries must be objects.")
                continue
            measurement_id = measurement.get("measurement_id")
            if not isinstance(measurement_id, str) or not measurement_id:
                errors.append("Every measurement requires a non-empty measurement_id.")
            elif measurement_id in seen_measurement_ids:
                errors.append(f"Duplicate measurement ID: {measurement_id}")
            else:
                seen_measurement_ids.add(measurement_id)
            sid = measurement.get("sentence_id")
            proposition = props.get(sid)
            if proposition is None:
                errors.append(f"Measurement references unknown sentence {sid!r}.")
                continue
            components = proposition.get("components", [])
            if not isinstance(components, list):
                errors.append(f"Proposition {sid!r} components must be a list.")
                continue
            component_id = measurement.get("component_id")
            matches = [item for item in components if isinstance(item, dict) and item.get("component_id") == component_id]
            if len(matches) != 1:
                errors.append(f"Measurement {measurement_id!r} must bind to exactly one source component.")
                continue
            component = matches[0]
            if measurement.get("slot_path") != component.get("slot_path") or measurement.get("field") != component.get("slot_key"):
                errors.append(f"Measurement {measurement_id!r} field/path does not match its component.")
            value = component.get("value")
            if type(measurement.get("value")) is not type(value) or measurement.get("value") != value:
                errors.append(f"Measurement {measurement_id!r} value differs from its exact decomposition component.")
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                errors.append(f"Measurement {measurement_id!r} source component is not a numeric scalar.")
    return errors


def proposition_index(l_model: dict) -> dict[str, dict]:
    return {
        p["sentence_id"]: p
        for p in l_model.get("propositions", [])
        if isinstance(p, dict) and isinstance(p.get("sentence_id"), str)
    }


def component_index(proposition: dict) -> dict[str, dict]:
    return {
        component["component_id"]: component
        for component in proposition.get("components", [])
        if isinstance(component, dict)
        and isinstance(component.get("component_id"), str)
    }


def normalize_unit(value: Any) -> dict:
    if not isinstance(value, str):
        return {
            "original": value,
            "normalized": None,
            "status": "UNRECOGNIZED_UNIT",
        }

    normalized = UNIT_NORMALIZATION.get(value.strip().lower())

    if normalized:
        return {
            "original": value,
            "normalized": normalized,
            "status": "LEXICAL_NORMALIZATION_ONLY",
        }

    return {
        "original": value,
        "normalized": None,
        "status": "UNRECOGNIZED_UNIT",
    }


def refine_measurements(l_model: dict, m_model: dict) -> list[dict]:
    props = proposition_index(l_model)
    refined = []

    for measurement in m_model.get("measurements", []):
        sentence_id = measurement.get("sentence_id")
        field = measurement.get("field")
        slot_path = measurement.get("slot_path")
        proposition = props.get(sentence_id)

        if proposition is None:
            refined.append({
                **measurement,
                "binding_status": "SOURCE_PROPOSITION_NOT_FOUND",
            })
            continue

        components = component_index(proposition)
        unit_candidates = []

        for component in proposition.get("components", []):
            if component.get("role_class") != "UNIT_ATTRIBUTE":
                continue

            unit_candidates.append({
                "component_id": component.get("component_id"),
                "slot_path": component.get("slot_path"),
                **normalize_unit(component.get("value")),
            })

        if len(unit_candidates) == 1:
            unit_binding = {
                "status": "BOUND_SINGLE_EXPLICIT_UNIT_CANDIDATE",
                "component_id": unit_candidates[0]["component_id"],
                "normalized_unit": unit_candidates[0]["normalized"],
            }
        elif len(unit_candidates) > 1:
            normalized_values = {
                item["normalized"] for item in unit_candidates
                if item["normalized"] is not None
            }
            unit_binding = {
                "status": "AMBIGUOUS_UNIT_TO_MEASUREMENT_ASSOCIATION",
                "candidate_component_ids": [
                    item["component_id"] for item in unit_candidates
                ],
                "common_normalized_unit": (
                    next(iter(normalized_values))
                    if len(normalized_values) == 1
                    and len(normalized_values) > 0
                    else None
                ),
                "note": (
                    "A common unit label does not establish which unit "
                    "component belongs to this measurement."
                ),
            }
        else:
            unit_binding = {
                "status": "NO_EXPLICIT_UNIT_COMPONENT",
            }

        # Bind only qualifiers whose exact path equals this measurement field.
        qualifier_bindings = []
        for qualifier in proposition.get("qualifiers", []):
            if qualifier.get("path") == slot_path:
                qualifier_bindings.append({
                    "qualifier_id": qualifier.get("node_id"),
                    "operator": qualifier.get("operator"),
                    "source_phrase": qualifier.get("source_phrase"),
                    "binding_basis": "EXACT_COMPONENT_PATH_MATCH",
                })

        # A value equal to an explicit GT threshold is the threshold,
        # not an asserted exact measurement.
        measurement_role = "SOURCE_NUMERIC_VALUE"
        lower_bound_ids = [q["qualifier_id"] for q in qualifier_bindings if q.get("operator") in {"GT", "GTE"}]
        upper_bound_ids = [q["qualifier_id"] for q in qualifier_bindings if q.get("operator") in {"LT", "LTE"}]
        threshold_ids = lower_bound_ids + upper_bound_ids
        approximate_ids = [
            q["qualifier_id"]
            for q in qualifier_bindings
            if q.get("operator") == "APPROX"
        ]

        if lower_bound_ids and upper_bound_ids:
            measurement_role = "INTERVAL_BOUNDARY_REFERENCE"
        elif lower_bound_ids:
            measurement_role = "LOWER_BOUND_THRESHOLD_REFERENCE"
        elif upper_bound_ids:
            measurement_role = "UPPER_BOUND_THRESHOLD_REFERENCE"
        elif approximate_ids:
            measurement_role = "APPROXIMATE_SOURCE_VALUE"

        component = components.get(measurement.get("component_id"))

        refined.append({
            **measurement,
            "source_component_id": (
                component.get("component_id") if component else None
            ),
            "unit_binding": unit_binding,
            "qualifier_bindings": qualifier_bindings,
            "numeric_interpretation": {
                "role": measurement_role,
                "exact_value_asserted": not bool(threshold_ids or approximate_ids or any(q.get("operator") in {"GT", "GTE", "LT", "LTE", "APPROX", "STARTING_FROM", "END_OF_YEAR", "MID_YEAR"} for q in proposition.get("qualifiers", []) if q.get("path") == slot_path)),
                "threshold_qualifier_ids": threshold_ids,
                "lower_bound_qualifier_ids": lower_bound_ids,
                "upper_bound_qualifier_ids": upper_bound_ids,
                "approximation_qualifier_ids": approximate_ids,
            },
            "binding_status": (
                "PARTIALLY_BOUND"
                if unit_binding["status"].startswith("AMBIGUOUS")
                else "STRUCTURALLY_BOUND"
            ),
            "epistemic_status": "SOURCE_STRUCTURE_REFINED_NOT_FACT_VERIFIED",
        })

    return refined


def refine_derived_checks(
    l_model: dict,
    measurements: list[dict],
    m_model: dict,
) -> list[dict]:
    by_sentence = {}
    for item in measurements:
        by_sentence.setdefault(item.get("sentence_id"), []).append(item)

    results = []

    for check in m_model.get("derived_checks_preserved", []):
        sentence_id = check.get("sentence_id")
        fields = check.get("fields", {})
        candidates = by_sentence.get(sentence_id, [])

        links = []
        for key, expected_field in [
            ("converted_component_km", "converted_distance"),
            ("newly_constructed_component_km", "newly_constructed_distance"),
            ("reported_total_threshold_km", "total_route_distance"),
        ]:
            value = fields.get(key)
            matches = [
                item for item in candidates
                if item.get("field") == expected_field
                and type(item.get("value")) is type(value)
                and item.get("value") == value
            ]
            links.append({
                "derived_field": key,
                "measurement_ids": [
                    item["measurement_id"] for item in matches
                ],
                "status": (
                    "BOUND_BY_SENTENCE_FIELD_AND_VALUE"
                    if len(matches) == 1
                    else "UNRESOLVED"
                ),
            })

        results.append({
            **check,
            "measurement_bindings": links,
            "binding_scope": "DERIVED_CHECK_LINKS_NOT_SOURCE_ASSERTIONS",
        })

    return results


def refine_locations(m_model: dict) -> list[dict]:
    refined = []

    for location in m_model.get("locations", []):
        label = location.get("label")
        head = label
        description = None
        split_status = "NO_DESCRIPTION_SPLIT"

        # This exact delimiter is present in the D01 label.
        # Preserve both parts verbatim; do not merge entities.
        if isinstance(label, str) and " where " in label:
            head, tail = label.split(" where ", 1)
            description = "where " + tail
            split_status = "EXACT_WHERE_CLAUSE_SPLIT"

        refined.append({
            **location,
            "entity_label_candidate": head,
            "descriptive_context": description,
            "label_refinement_status": split_status,
            "entity_identity_status": "NOT_CROSS_MERGED",
            "source_location_id": location.get("location_id"),
            "epistemic_status": "LEXICAL_DECOMPOSITION_NOT_ENTITY_RESOLUTION",
        })

    return refined


def refine_qualifiers(
    l_model: dict,
    measurements: list[dict],
    m_model: dict,
) -> list[dict]:
    props = proposition_index(l_model)
    results = []

    for proposition in props.values():
        for qualifier in proposition.get("qualifiers", []):
            path = qualifier.get("path")
            matches = [
                measurement for measurement in measurements
                if measurement.get("sentence_id") == proposition["sentence_id"]
                and measurement.get("slot_path") == path
            ]

            results.append({
                **qualifier,
                "measurement_ids": [
                    item["measurement_id"] for item in matches
                ],
                "binding_status": (
                    "BOUND_EXACT_PATH"
                    if len(matches) == 1
                    else "UNRESOLVED_NO_UNIQUE_MEASUREMENT"
                ),
                "binding_basis": "EXACT_QUALIFIER_PATH_TO_COMPONENT_PATH",
            })

    return results


def build_model(l_model: dict, m_model: dict) -> dict:
    measurements = refine_measurements(l_model, m_model)
    derived = refine_derived_checks(l_model, measurements, m_model)
    locations = refine_locations(m_model)
    qualifiers = refine_qualifiers(l_model, measurements, m_model)

    summary = {
        "input_measurements": len(measurements),
        "single_unit_bindings": sum(
            item.get("unit_binding", {}).get("status")
            == "BOUND_SINGLE_EXPLICIT_UNIT_CANDIDATE"
            for item in measurements
        ),
        "ambiguous_unit_bindings": sum(
            item.get("unit_binding", {}).get("status")
            == "AMBIGUOUS_UNIT_TO_MEASUREMENT_ASSOCIATION"
            for item in measurements
        ),
        "qualifiers_bound": sum(
            item["binding_status"] == "BOUND_EXACT_PATH"
            for item in qualifiers
        ),
        "qualifiers_unresolved": sum(
            item["binding_status"] != "BOUND_EXACT_PATH"
            for item in qualifiers
        ),
        "location_labels_refined": sum(
            item["label_refinement_status"] != "NO_DESCRIPTION_SPLIT"
            for item in locations
        ),
        "location_identity_merges": 0,
        "derived_checks": len(derived),
        "context_references_preserved": len(
            m_model.get("context_references_preserved", [])
        ),
        "context_only_sentences": len(
            m_model.get("context_only_sentences", [])
        ),
        "review_items_preserved": len(
            m_model.get("review_items_preserved", [])
        ),
    }

    model = {
        "phase": PHASE,
        "implementation": "provenance_preserving_constraint_binding",
        "schema_version": SCHEMA,
        "source_corpus_sha256": m_model["source_corpus_sha256"],
        "input_decomposition_sha256": l_model["decomposition_sha256"],
        "input_spatial_model_sha256": m_model["model_sha256"],
        "locations": locations,
        "measurements": measurements,
        "qualifier_constraints": qualifiers,
        "derived_checks": derived,
        "directed_edges_preserved": m_model.get("directed_edges", []),
        "incomplete_relationships_preserved": m_model.get(
            "incomplete_relationships", []
        ),
        "context_references_preserved": m_model.get(
            "context_references_preserved", []
        ),
        "context_only_sentences": m_model.get(
            "context_only_sentences", []
        ),
        "review_items_preserved": m_model.get(
            "review_items_preserved", []
        ),
        "summary": summary,
        "interpretation_limits": [
            "Unit normalization is lexical normalization, not measurement conversion.",
            "Multiple unit candidates are not assigned by list order.",
            "A qualifier binds to a measurement only through an exact component-path match.",
            "A GT threshold is not represented as an exact measured value.",
            "Derived arithmetic links remain derived and are not source assertions.",
            "Location descriptions are split only at the exact literal delimiter ' where '.",
            "Location identity is not merged by substring, similarity, or shared wording.",
            "No external geocoding or factual verification is performed.",
            "No image features, pixels, or natural-image mappings are generated.",
            "No compression or semantic accuracy claim is made.",
        ],
        "natural_image_connection": (
            "Phase 0.3N refines the graph's measurements and constraints "
            "while preserving uncertainty and provenance. These structured "
            "relationships are prerequisites for later experiments that "
            "may map abstract spatial structures onto natural-image patterns. "
            "No such mapping is performed in this phase."
        ),
    }

    model["model_sha256"] = digest(model)
    return model


def make_report(model: dict) -> str:
    lines = [
        "# Phase 0.3N — Spatial Model Refinement",
        "",
        f"- Schema: `{model['schema_version']}`",
        f"- Source corpus SHA-256: `{model['source_corpus_sha256']}`",
        f"- Model SHA-256: `{model['model_sha256']}`",
        "",
        "## Summary",
        "",
        "| Measure | Count |",
        "|---|---:|",
    ]

    for key, value in model["summary"].items():
        lines.append(f"| {key.replace('_', ' ')} | {value} |")

    lines.extend(["", "## Measurement bindings", ""])
    for item in model["measurements"]:
        lines.append(
            f"- **{item['measurement_id']}**: "
            f"{item['value']} — "
            f"{item['unit_binding']['status']}; "
            f"{item['numeric_interpretation']['role']}."
        )

    lines.extend(["", "## Qualifier bindings", ""])
    for item in model["qualifier_constraints"]:
        lines.append(
            f"- {item['node_id']}: `{item['operator']}` "
            f"→ {', '.join(item['measurement_ids']) or 'unresolved'}."
        )

    lines.extend(["", "## Location label refinement", ""])
    for item in model["locations"]:
        if item["descriptive_context"]:
            lines.append(
                f"- {item['source_location_id']}: "
                f"`{item['entity_label_candidate']}`; "
                f"description retained separately: "
                f"`{item['descriptive_context']}`."
            )

    lines.extend(["", "## Interpretation limits", ""])
    lines.extend(f"- {x}" for x in model["interpretation_limits"])
    lines.extend([
        "",
        "## Natural-image connection",
        "",
        model["natural_image_connection"],
        "",
    ])
    return "\n".join(lines)


def run(l_path: str, m_path: str, output_dir: str) -> int:
    l_model = load_json(l_path)
    m_model = load_json(m_path)

    errors = validate_inputs(l_model, m_model)
    if errors:
        print("PHASE 0.3N BLOCKED: input validation failed.", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 2

    model = build_model(l_model, m_model)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    json_path = output / "phase03n_refined_model.json"
    report_path = output / "phase03n_report.md"

    json_path.write_text(
        json.dumps(model, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    report_path.write_text(make_report(model), encoding="utf-8")

    print("PHASE 0.3N COMPLETED")
    print(f"JSON: {json_path}")
    print(f"Report: {report_path}")
    print(json.dumps(model["summary"], indent=2))
    print(f"Model SHA-256: {model['model_sha256']}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Refine spatial measurements and bind constraints."
    )
    parser.add_argument(
        "--decomposition",
        default=r"..\Phase_0_3L\output\phase03l_decomposition.json",
    )
    parser.add_argument(
        "--spatial-model",
        default=r"..\Phase_0_3M\output\phase03m_spatial_model.json",
    )
    parser.add_argument("--output-dir", default="output")
    args = parser.parse_args()

    try:
        return run(
            args.decomposition,
            args.spatial_model,
            args.output_dir,
        )
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"PHASE 0.3N ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
