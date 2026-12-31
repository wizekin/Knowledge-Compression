
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from phase03m_spatial_model import (
    build_model,
    sha256_json,
    validate_decomposition,
)


def fixture():
    propositions = [
        {
            "sentence_id": "S01",
            "proposition_node_id": "proposition:S01",
            "predicate": "PIPELINE_ROUTE",
            "components": [
                {
                    "component_id": "c1",
                    "slot_key": "origin",
                    "role_class": "LOCATION_ROLE",
                    "value": "Alpha",
                },
                {
                    "component_id": "c2",
                    "slot_key": "destination",
                    "role_class": "LOCATION_ROLE",
                    "value": "Beta",
                },
                {
                    "component_id": "c3",
                    "slot_key": "distance",
                    "role_class": "QUANTITY_ATTRIBUTE",
                    "value": 20,
                },
                {
                    "component_id": "c4",
                    "slot_key": "distance_unit",
                    "role_class": "UNIT_ATTRIBUTE",
                    "value": "km",
                },
            ],
            "candidate_path": {
                "status": "CANDIDATE_DIRECTED_PATH",
                "origin_values": ["Alpha"],
                "destination_values": ["Beta"],
            },
            "qualifiers": [
                {
                    "node_id": "q1",
                    "operator": "APPROX",
                    "source_phrase": "around 20 km",
                }
            ],
            "evidence_span_ids": ["e1", "e2"],
        },
        {
            "sentence_id": "S02",
            "proposition_node_id": "proposition:S02",
            "predicate": "DISTANCE_ONLY",
            "components": [
                {
                    "component_id": "c5",
                    "slot_key": "route_distance",
                    "role_class": "OTHER_ATTRIBUTE",
                    "value": 130,
                },
                {
                    "component_id": "c6",
                    "slot_key": "distance_unit",
                    "role_class": "UNIT_ATTRIBUTE",
                    "value": "km",
                },
            ],
            "candidate_path": None,
            "qualifiers": [],
            "evidence_span_ids": ["e3"],
        },
        {
            "sentence_id": "S03",
            "proposition_node_id": "proposition:S03",
            "predicate": "INCOMPLETE_ROUTE",
            "components": [
                {
                    "component_id": "c7",
                    "slot_key": "origin",
                    "role_class": "LOCATION_ROLE",
                    "value": "Gamma",
                }
            ],
            "candidate_path": {
                "status": "INCOMPLETE_PATH",
                "origin_values": ["Gamma"],
                "destination_values": [],
                "missing_endpoint": "destination",
            },
            "qualifiers": [],
            "evidence_span_ids": ["e4"],
        },
    ]

    for proposition in propositions:
        for component in proposition.get("components", []):
            component.setdefault("slot_path", component["slot_key"])

    data = {
        "phase": "0.3L",
        "implementation": "test",
        "schema_version": "0.3L-1",
        "source_corpus_sha256": "source-test-hash",
        "input_graph_sha256": "graph-test-hash",
        "input_graph_phase": "0.3J",
        "input_graph_schema_version": "0.3J-1",
        "input_validation_result": "STRUCTURAL_VALIDATION_PASS",
        "propositions": propositions,
        "context_only_sentences": [
            {
                "sentence_id": "S04",
                "status": "UNSUPPORTED_CONTEXT_ONLY_NOT_A_PROPOSITION",
                "promoted_to_proposition": False,
            }
        ],
        "context_references_preserved": [],
        "derived_checks_preserved": [],
        "review_items_preserved": [],
        "summary": {},
    }
    data["decomposition_sha256"] = sha256_json(data)
    return data


class Phase03MTests(unittest.TestCase):

    def test_valid_decomposition_passes_gate(self):
        data = fixture()
        self.assertEqual(validate_decomposition(data), [])

    def test_wrong_phase_rejected(self):
        data = fixture()
        data["phase"] = "0.3J"
        errors = validate_decomposition(data)
        self.assertTrue(any("phase" in e.lower() for e in errors))

    def test_digest_tampering_rejected(self):
        data = fixture()
        data["propositions"][0]["predicate"] = "TAMPERED"
        errors = validate_decomposition(data)
        self.assertTrue(any("digest" in e.lower() for e in errors))

    def test_explicit_endpoints_create_one_directed_edge(self):
        model = build_model(fixture())
        self.assertEqual(len(model["directed_edges"]), 1)
        edge = model["directed_edges"][0]
        self.assertEqual(edge["from_label"], "Alpha")
        self.assertEqual(edge["to_label"], "Beta")

    def test_incomplete_path_does_not_create_edge(self):
        model = build_model(fixture())
        self.assertEqual(len(model["directed_edges"]), 1)
        self.assertEqual(len(model["incomplete_relationships"]), 1)
        self.assertTrue(
            model["incomplete_relationships"][0]["no_edge_created"]
        )

    def test_measurement_without_endpoints_stays_unbound(self):
        model = build_model(fixture())
        measurement = next(
            item for item in model["measurements"]
            if item["sentence_id"] == "S02"
        )
        self.assertEqual(
            measurement["endpoint_binding_status"],
            "NOT_BOUND_TO_ROUTE",
        )

    def test_one_explicit_unit_candidate_is_preserved(self):
        model = build_model(fixture())
        measurement = next(
            item for item in model["measurements"]
            if item["sentence_id"] == "S01"
        )
        self.assertEqual(
            measurement["unit_association_status"],
            "ONE_EXPLICIT_UNIT_CANDIDATE",
        )
        self.assertEqual(measurement["unit_candidates"][0]["value"], "km")

    def test_exact_location_strings_are_indexed(self):
        model = build_model(fixture())
        labels = {item["label"] for item in model["locations"]}
        self.assertEqual(labels, {"Alpha", "Beta", "Gamma"})

    def test_graph_topology_is_coordinate_free(self):
        model = build_model(fixture())
        self.assertIsNone(model["locations"][0]["coordinates"])
        self.assertIn(
            "no coordinates",
            model["topology"]["mathematical_scope"].lower(),
        )

    def test_context_only_sentence_not_promoted(self):
        model = build_model(fixture())
        self.assertEqual(len(model["context_only_sentences"]), 1)
        self.assertFalse(
            model["context_only_sentences"][0]["promoted_to_proposition"]
        )

    def test_ambiguous_unit_association_is_not_guessed(self):
        data = fixture()
        proposition = data["propositions"][1]
        proposition["components"].append({
            "component_id": "c8",
            "slot_key": "unit2",
            "role_class": "UNIT_ATTRIBUTE",
            "value": "miles",
        })
        data["decomposition_sha256"] = sha256_json({
            key: value for key, value in data.items()
            if key != "decomposition_sha256"
        })
        model = build_model(data)
        measurement = next(
            item for item in model["measurements"]
            if item["sentence_id"] == "S02"
        )
        self.assertEqual(
            measurement["unit_association_status"],
            "UNIT_ASSOCIATION_AMBIGUOUS",
        )

    def test_repeated_measurement_fields_receive_distinct_ids(self):
        data = fixture()
        data["propositions"][0]["components"].append({
            "component_id": "c9",
            "slot_path": "distance",
            "slot_key": "distance",
            "role_class": "QUANTITY_ATTRIBUTE",
            "value": 21,
        })
        data["decomposition_sha256"] = sha256_json({
            key: value for key, value in data.items()
            if key != "decomposition_sha256"
        })
        model = build_model(data)
        measurements = [item for item in model["measurements"] if item["sentence_id"] == "S01"]
        self.assertEqual(len(measurements), 2)
        self.assertEqual(len({item["measurement_id"] for item in measurements}), 2)
        self.assertEqual({item["component_id"] for item in measurements}, {"c3", "c9"})

    def test_model_digest_is_created(self):
        model = build_model(fixture())
        self.assertEqual(len(model["model_sha256"]), 64)
        self.assertTrue(
            model["model_sha256"].isalnum()
        )


if __name__ == "__main__":
    unittest.main()
