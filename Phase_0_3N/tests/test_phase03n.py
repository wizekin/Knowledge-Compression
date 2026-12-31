import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from phase03n_refine import (
    build_model,
    digest,
    validate_inputs,
)


def fixtures():
    l_model = {
        "phase": "0.3L",
        "schema_version": "0.3L-1",
        "source_corpus_sha256": "source-hash",
        "input_graph_sha256": "graph-hash",
        "propositions": [
            {
                "sentence_id": "D01",
                "proposition_node_id": "proposition:D01",
                "components": [
                    {
                        "component_id": "c1",
                        "slot_path": "distance",
                        "slot_key": "distance",
                        "role_class": "QUANTITY_ATTRIBUTE",
                        "value": 120,
                    },
                    {
                        "component_id": "c2",
                        "slot_path": "distance_unit",
                        "slot_key": "distance_unit",
                        "role_class": "UNIT_ATTRIBUTE",
                        "value": "kilometres",
                    },
                    {
                        "component_id": "c3",
                        "slot_path": "destination",
                        "slot_key": "destination",
                        "role_class": "LOCATION_ROLE",
                        "value": "Place where hydrogen is available",
                    },
                ],
                "qualifiers": [
                    {
                        "node_id": "q1",
                        "path": "distance",
                        "operator": "APPROX",
                        "source_phrase": "around 120 kilometres",
                    }
                ],
            },
            {
                "sentence_id": "D24",
                "proposition_node_id": "proposition:D24",
                "components": [
                    {"component_id": "c10", "slot_path": "route_distance", "slot_key": "route_distance", "role_class": "QUANTITY_ATTRIBUTE", "value": 130},
                    {"component_id": "c11", "slot_path": "distance_unit", "slot_key": "distance_unit", "role_class": "UNIT_ATTRIBUTE", "value": "kilometre"},
                    {"component_id": "c12", "slot_path": "unit2", "slot_key": "unit2", "role_class": "UNIT_ATTRIBUTE", "value": "kilometres"},
                ],
                "qualifiers": [
                    {"node_id": "q3", "path": "route_distance", "operator": "APPROX", "source_phrase": "approximately 130-kilometre"}
                ],
            },
            {
                "sentence_id": "D21",
                "proposition_node_id": "proposition:D21",
                "components": [
                    {
                        "component_id": "c4",
                        "slot_path": "total_route_distance",
                        "slot_key": "total_route_distance",
                        "role_class": "QUANTITY_ATTRIBUTE",
                        "value": 50,
                    },
                    {
                        "component_id": "c5",
                        "slot_path": "distance_unit",
                        "slot_key": "distance_unit",
                        "role_class": "UNIT_ATTRIBUTE",
                        "value": "kilometers",
                    },
                    {
                        "component_id": "c6",
                        "slot_path": "converted_distance",
                        "slot_key": "converted_distance",
                        "role_class": "QUANTITY_ATTRIBUTE",
                        "value": 41,
                    },
                    {
                        "component_id": "c7",
                        "slot_path": "unit2",
                        "slot_key": "unit2",
                        "role_class": "UNIT_ATTRIBUTE",
                        "value": "kilometers",
                    },
                    {
                        "component_id": "c8",
                        "slot_path": "newly_constructed_distance",
                        "slot_key": "newly_constructed_distance",
                        "role_class": "QUANTITY_ATTRIBUTE",
                        "value": 13,
                    },
                    {
                        "component_id": "c9",
                        "slot_path": "unit3",
                        "slot_key": "unit3",
                        "role_class": "UNIT_ATTRIBUTE",
                        "value": "kilometers",
                    },
                ],
                "qualifiers": [
                    {
                        "node_id": "q2",
                        "path": "total_route_distance",
                        "operator": "GT",
                        "source_phrase": "more than 50 kilometers",
                    }
                ],
            },
        ],
    }
    l_model["decomposition_sha256"] = digest(l_model)

    m_model = {
        "phase": "0.3M",
        "schema_version": "0.3M-1",
        "source_corpus_sha256": "source-hash",
        "input_decomposition_sha256": l_model["decomposition_sha256"],
        "input_graph_sha256": "graph-hash",
        "input_validation_result": "STRUCTURAL_VALIDATION_PASS",
        "measurements": [
            {
                "measurement_id": "m1",
                "sentence_id": "D01",
                "component_id": "c1",
                "slot_path": "distance",
                "proposition_node_id": "proposition:D01",
                "field": "distance",
                "value": 120,
                "unit_candidates": [],
                "qualifier_ids": ["q1"],
                "evidence_span_ids": ["e1"],
            },
            {
                "measurement_id": "m5",
                "sentence_id": "D24",
                "component_id": "c10",
                "slot_path": "route_distance",
                "proposition_node_id": "proposition:D24",
                "field": "route_distance",
                "value": 130,
                "unit_candidates": [],
                "qualifier_ids": ["q3"],
                "evidence_span_ids": ["e5"],
            },
            {
                "measurement_id": "m2",
                "sentence_id": "D21",
                "component_id": "c4",
                "slot_path": "total_route_distance",
                "proposition_node_id": "proposition:D21",
                "field": "total_route_distance",
                "value": 50,
                "unit_candidates": [],
                "qualifier_ids": ["q2"],
                "evidence_span_ids": ["e2"],
            },
            {
                "measurement_id": "m3",
                "sentence_id": "D21",
                "component_id": "c6",
                "slot_path": "converted_distance",
                "proposition_node_id": "proposition:D21",
                "field": "converted_distance",
                "value": 41,
                "unit_candidates": [],
                "qualifier_ids": ["q2"],
                "evidence_span_ids": ["e3"],
            },
            {
                "measurement_id": "m4",
                "sentence_id": "D21",
                "component_id": "c8",
                "slot_path": "newly_constructed_distance",
                "proposition_node_id": "proposition:D21",
                "field": "newly_constructed_distance",
                "value": 13,
                "unit_candidates": [],
                "qualifier_ids": ["q2"],
                "evidence_span_ids": ["e4"],
            },
        ],
        "locations": [
            {
                "location_id": "loc1",
                "label": "Place where hydrogen is available",
                "coordinates": None,
            },
            {
                "location_id": "loc2",
                "label": "Place",
                "coordinates": None,
            },
        ],
        "directed_edges": [],
        "incomplete_relationships": [],
        "qualifier_constraints": [],
        "derived_checks_preserved": [
            {
                "id": "derived:D21",
                "sentence_id": "D21",
                "fields": {
                    "converted_component_km": 41,
                    "newly_constructed_component_km": 13,
                    "component_sum_km": 54,
                    "reported_total_operator": "GT",
                    "reported_total_threshold_km": 50,
                },
            }
        ],
        "context_references_preserved": [],
        "context_only_sentences": [],
        "review_items_preserved": [],
    }
    m_model["model_sha256"] = digest(m_model)
    return l_model, m_model


class Phase03NTests(unittest.TestCase):

    def test_valid_inputs_pass(self):
        l_model, m_model = fixtures()
        self.assertEqual(validate_inputs(l_model, m_model), [])

    def test_wrong_l_phase_rejected(self):
        l_model, m_model = fixtures()
        l_model["phase"] = "0.3J"
        self.assertTrue(validate_inputs(l_model, m_model))

    def test_tampered_l_digest_rejected(self):
        l_model, m_model = fixtures()
        l_model["propositions"][0]["predicate"] = "TAMPERED"
        self.assertTrue(
            any("digest" in x.lower()
                for x in validate_inputs(l_model, m_model))
        )

    def test_tampered_m_digest_rejected(self):
        l_model, m_model = fixtures()
        m_model["locations"][0]["label"] = "TAMPERED"
        self.assertTrue(
            any("digest" in x.lower()
                for x in validate_inputs(l_model, m_model))
        )

    
    def test_cross_phase_decomposition_hash_checked(self):
        l_model, m_model = fixtures()

        # Remove the old digest before modifying the model.
        m_model.pop("model_sha256", None)

        # Deliberately break the cross-phase reference.
        m_model["input_decomposition_sha256"] = "wrong"

        # Recalculate the digest using the modified contents.
        m_model["model_sha256"] = digest(m_model)

        errors = validate_inputs(l_model, m_model)

        self.assertTrue(
        any("does not reference this Phase 0.3L file" in error for error in errors),
        errors,
        )


    def test_duplicate_measurement_ids_rejected(self):
        l_model, m_model = fixtures()
        m_model["measurements"][1]["measurement_id"] = "m1"
        m_model.pop("model_sha256", None)
        m_model["model_sha256"] = digest(m_model)
        self.assertTrue(any("Duplicate measurement ID" in e for e in validate_inputs(l_model, m_model)))

    def test_measurement_must_bind_exact_component_and_value(self):
        l_model, m_model = fixtures()
        m_model["measurements"][0]["component_id"] = "c2"
        m_model.pop("model_sha256", None)
        m_model["model_sha256"] = digest(m_model)
        self.assertTrue(any("field/path" in e or "value differs" in e for e in validate_inputs(l_model, m_model)))

    def test_upper_bound_qualifier_is_not_an_exact_value(self):
        l_model, m_model = fixtures()
        l_model["propositions"][2]["qualifiers"][0]["operator"] = "LT"
        l_model.pop("decomposition_sha256", None)
        l_model["decomposition_sha256"] = digest(l_model)
        m_model["input_decomposition_sha256"] = l_model["decomposition_sha256"]
        m_model.pop("model_sha256", None)
        m_model["model_sha256"] = digest(m_model)
        model = build_model(l_model, m_model)
        total = next(x for x in model["measurements"] if x["measurement_id"] == "m2")
        self.assertEqual(total["numeric_interpretation"]["role"], "UPPER_BOUND_THRESHOLD_REFERENCE")
        self.assertFalse(total["numeric_interpretation"]["exact_value_asserted"])

    def test_single_unit_candidate_binds(self):
        l_model, m_model = fixtures()
        model = build_model(l_model, m_model)
        d01 = next(x for x in model["measurements"]
                   if x["sentence_id"] == "D01")
        self.assertEqual(
            d01["unit_binding"]["status"],
            "BOUND_SINGLE_EXPLICIT_UNIT_CANDIDATE",
        )
        self.assertEqual(
            d01["unit_binding"]["normalized_unit"], "km"
        )

    def test_multiple_units_remain_ambiguous(self):
        l_model, m_model = fixtures()
        model = build_model(l_model, m_model)
        d21 = next(x for x in model["measurements"]
                   if x["measurement_id"] == "m2")
        self.assertEqual(
            d21["unit_binding"]["status"],
            "AMBIGUOUS_UNIT_TO_MEASUREMENT_ASSOCIATION",
        )

    def test_approximate_d01_measurement_is_not_exact(self):
        l_model, m_model = fixtures()
        model = build_model(l_model, m_model)
        item = next(x for x in model["measurements"]
                    if x["measurement_id"] == "m1")
        interpretation = item["numeric_interpretation"]
        self.assertEqual(interpretation["role"], "APPROXIMATE_SOURCE_VALUE")
        self.assertFalse(interpretation["exact_value_asserted"])
        self.assertEqual(interpretation["approximation_qualifier_ids"], ["q1"])

    def test_approximate_d24_measurement_is_not_exact(self):
        l_model, m_model = fixtures()
        model = build_model(l_model, m_model)
        item = next(x for x in model["measurements"]
                    if x["measurement_id"] == "m5")
        interpretation = item["numeric_interpretation"]
        self.assertEqual(interpretation["role"], "APPROXIMATE_SOURCE_VALUE")
        self.assertFalse(interpretation["exact_value_asserted"])
        self.assertEqual(interpretation["approximation_qualifier_ids"], ["q3"])

    def test_gt_threshold_not_exact_measurement(self):
        l_model, m_model = fixtures()
        model = build_model(l_model, m_model)
        total = next(x for x in model["measurements"]
                     if x["measurement_id"] == "m2")
        self.assertEqual(
            total["numeric_interpretation"]["role"],
            "LOWER_BOUND_THRESHOLD_REFERENCE",
        )
        self.assertFalse(
            total["numeric_interpretation"]["exact_value_asserted"]
        )

    def test_qualifier_binds_by_exact_path(self):
        l_model, m_model = fixtures()
        model = build_model(l_model, m_model)
        q = next(x for x in model["qualifier_constraints"]
                 if x["node_id"] == "q1")
        self.assertEqual(q["measurement_ids"], ["m1"])
        self.assertEqual(q["binding_status"], "BOUND_EXACT_PATH")

    def test_location_description_split_preserves_text(self):
        l_model, m_model = fixtures()
        model = build_model(l_model, m_model)
        loc = next(x for x in model["locations"]
                   if x["source_location_id"] == "loc1")
        self.assertEqual(loc["entity_label_candidate"], "Place")
        self.assertEqual(
            loc["descriptive_context"],
            "where hydrogen is available",
        )

    def test_similar_location_labels_not_merged(self):
        l_model, m_model = fixtures()
        model = build_model(l_model, m_model)
        self.assertEqual(len(model["locations"]), 2)
        self.assertEqual(model["summary"]["location_identity_merges"], 0)

    def test_derived_check_links_measurements(self):
        l_model, m_model = fixtures()
        model = build_model(l_model, m_model)
        check = model["derived_checks"][0]
        statuses = [x["status"] for x in check["measurement_bindings"]]
        self.assertEqual(
            statuses,
            [
                "BOUND_BY_SENTENCE_FIELD_AND_VALUE",
                "BOUND_BY_SENTENCE_FIELD_AND_VALUE",
                "BOUND_BY_SENTENCE_FIELD_AND_VALUE",
            ],
        )


if __name__ == "__main__":
    unittest.main()
