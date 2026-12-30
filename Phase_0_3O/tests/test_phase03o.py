import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from phase03o_visual_spec import build_visual_spec, digest, validate_input, valid_digest


def fixture():
    model = {
        "phase": "0.3N", "schema_version": "0.3N-1",
        "source_corpus_sha256": "source-hash",
        "input_decomposition_sha256": "decomposition-hash",
        "locations": [
            {"location_id": "loc-a", "label": "A full label", "entity_label_candidate": "A", "descriptive_context": None, "entity_identity_status": "NOT_CROSS_MERGED", "epistemic_status": "LEXICAL_DECOMPOSITION_NOT_ENTITY_RESOLUTION"},
            {"location_id": "loc-b", "label": "B", "entity_label_candidate": "B", "descriptive_context": None, "entity_identity_status": "NOT_CROSS_MERGED", "epistemic_status": "LEXICAL_DECOMPOSITION_NOT_ENTITY_RESOLUTION"},
            {"location_id": "loc-c", "label": "C", "entity_label_candidate": "C", "descriptive_context": None, "entity_identity_status": "NOT_CROSS_MERGED", "epistemic_status": "LEXICAL_DECOMPOSITION_NOT_ENTITY_RESOLUTION"},
        ],
        "directed_edges_preserved": [
            {"edge_id": "edge-ab", "sentence_id": "S1", "proposition_node_id": "P1", "from_location_id": "loc-a", "to_location_id": "loc-b", "relation_predicate": "PIPELINE", "evidence_span_ids": ["ev1"], "epistemic_status": "CANDIDATE_SPATIAL_EDGE_NOT_FACT_VERIFIED"},
            {"edge_id": "edge-bc", "sentence_id": "S2", "proposition_node_id": "P2", "from_location_id": "loc-b", "to_location_id": "loc-c", "relation_predicate": "PLANNED", "evidence_span_ids": ["ev2"], "epistemic_status": "CANDIDATE_SPATIAL_EDGE_NOT_FACT_VERIFIED"},
        ],
        "measurements": [
            {"measurement_id": "m-approx", "sentence_id": "S3", "field": "distance", "value": 120, "numeric_interpretation": {"role": "APPROXIMATE_SOURCE_VALUE", "exact_value_asserted": False}, "unit_binding": {"status": "BOUND_SINGLE_EXPLICIT_UNIT_CANDIDATE", "normalized_unit": "km"}, "qualifier_bindings": [{"qualifier_id": "q-approx"}], "evidence_span_ids": ["ev3"]},
            {"measurement_id": "m-gt", "sentence_id": "S4", "field": "total", "value": 50, "numeric_interpretation": {"role": "LOWER_BOUND_THRESHOLD_REFERENCE", "exact_value_asserted": False}, "unit_binding": {"status": "AMBIGUOUS_UNIT_TO_MEASUREMENT_ASSOCIATION", "common_normalized_unit": "km"}, "qualifier_bindings": [{"qualifier_id": "q-gt"}], "evidence_span_ids": ["ev4"]},
        ],
        "qualifier_constraints": [
            {"node_id": "q-approx", "operator": "APPROX", "source_phrase": "around 120 km", "measurement_ids": ["m-approx"], "binding_status": "BOUND_EXACT_PATH", "epistemic_status": "SOURCE_QUALIFIER_PRESERVED"},
            {"node_id": "q-gt", "operator": "GT", "source_phrase": "more than 50 km", "measurement_ids": ["m-gt"], "binding_status": "BOUND_EXACT_PATH", "epistemic_status": "SOURCE_QUALIFIER_PRESERVED"},
            {"node_id": "q-unresolved", "operator": "CONDITION", "source_phrase": "at full capacity", "measurement_ids": [], "binding_status": "UNRESOLVED_NO_UNIQUE_MEASUREMENT", "epistemic_status": "SOURCE_QUALIFIER_PRESERVED"},
        ],
        "incomplete_relationships_preserved": [
            {"sentence_id": "S5", "status": "INCOMPLETE_PATH", "missing_endpoint": "origin", "destination_values": ["A"], "no_edge_created": True, "evidence_span_ids": ["ev5"]}
        ],
        "context_references_preserved": [
            {"id": "ctx1", "sentence_id": "S6", "reference_text": "This", "status": "CONTEXTUAL_EVENT_CANDIDATE_REQUIRES_REVIEW", "candidate_antecedent_text": "candidate event", "candidate_antecedents": None, "epistemic_status": "CONTEXT_LINK_NOT_GENERAL_COREFERENCE_RESOLUTION"}
        ],
        "context_only_sentences": [
            {"sentence_id": "S7", "source_sentence": "Unpromoted context.", "status": "UNSUPPORTED_CONTEXT_ONLY_NOT_A_PROPOSITION", "promoted_to_proposition": False}
        ],
        "review_items_preserved": [{"code": "REVIEW", "sentence_id": "S6"}],
        "derived_checks": [{"id": "derived1", "epistemic_status": "DERIVED_CHECK_NOT_SOURCE_ASSERTION"}],
    }
    model["model_sha256"] = digest(model)
    return model


class Phase03OTests(unittest.TestCase):
    def test_valid_phase_n_input_passes(self):
        self.assertEqual(validate_input(fixture()), [])

    def test_wrong_phase_rejected(self):
        model = fixture()
        model["phase"] = "0.3M"
        model["model_sha256"] = digest({k: v for k, v in model.items() if k != "model_sha256"})
        self.assertTrue(any("phase" in x.lower() for x in validate_input(model)))

    def test_tampered_digest_rejected(self):
        model = fixture()
        model["locations"][0]["label"] = "tampered"
        self.assertTrue(any("digest" in x.lower() for x in validate_input(model)))

    def test_duplicate_location_id_rejected(self):
        model = fixture()
        model["locations"][1]["location_id"] = "loc-a"
        model["model_sha256"] = digest({k: v for k, v in model.items() if k != "model_sha256"})
        self.assertTrue(any("Duplicate location" in x for x in validate_input(model)))

    def test_unknown_edge_endpoint_rejected(self):
        model = fixture()
        model["directed_edges_preserved"][0]["to_location_id"] = "missing"
        model["model_sha256"] = digest({k: v for k, v in model.items() if k != "model_sha256"})
        self.assertTrue(any("unknown destination" in x for x in validate_input(model)))

    def test_missing_evidence_rejected(self):
        model = fixture()
        model["measurements"][0]["evidence_span_ids"] = []
        model["model_sha256"] = digest({k: v for k, v in model.items() if k != "model_sha256"})
        self.assertTrue(any("no evidence references" in x for x in validate_input(model)))

    def test_layout_is_deterministic(self):
        first, second = build_visual_spec(fixture()), build_visual_spec(fixture())
        self.assertEqual(first["location_primitives"], second["location_primitives"])
        self.assertEqual(first["specification_sha256"], second["specification_sha256"])

    def test_coordinates_are_not_geographic(self):
        spec = build_visual_spec(fixture())
        self.assertEqual(spec["coordinate_space"], "ABSTRACT_CANVAS_PIXELS_NOT_GEOGRAPHIC_COORDINATES")

    def test_edges_keep_direction_and_evidence(self):
        spec = build_visual_spec(fixture())
        edge = next(x for x in spec["edge_primitives"] if x["primitive_id"].endswith("edge-ab"))
        self.assertEqual(edge["arrow_direction"], "FROM_TO")
        self.assertEqual((edge["from_location_id"], edge["to_location_id"]), ("loc-a", "loc-b"))
        self.assertEqual(edge["evidence_span_ids"], ["ev1"])

    def test_approximate_value_has_approximation_mark(self):
        spec = build_visual_spec(fixture())
        item = next(x for x in spec["measurement_primitives"] if x["measurement_id"] == "m-approx")
        self.assertEqual(item["glyph"], "APPROXIMATE_VALUE")
        self.assertEqual(item["display_value"], "~120 km")
        self.assertFalse(item["exact_value_asserted"])

    def test_lower_bound_and_ambiguous_unit_stay_distinct(self):
        spec = build_visual_spec(fixture())
        item = next(x for x in spec["measurement_primitives"] if x["measurement_id"] == "m-gt")
        self.assertEqual(item["glyph"], "LOWER_BOUND_THRESHOLD")
        self.assertTrue(item["display_value"].startswith(">50"))
        self.assertIn("ambiguous", item["display_value"])
        self.assertFalse(item["exact_value_asserted"])

    def test_unresolved_qualifier_is_not_attached(self):
        spec = build_visual_spec(fixture())
        item = next(x for x in spec["qualifier_primitives"] if x["qualifier_id"] == "q-unresolved")
        self.assertEqual(item["visual_binding"], "UNRESOLVED_OR_NON_UNIQUE")
        self.assertEqual(item["shape"], "DASHED_REVIEW_CALLOUT")

    def test_incomplete_path_remains_open(self):
        spec = build_visual_spec(fixture())
        self.assertEqual(len(spec["incomplete_relationship_primitives"]), 1)
        self.assertTrue(spec["incomplete_relationship_primitives"][0]["no_edge_created"])
        self.assertEqual(len(spec["edge_primitives"]), 2)

    def test_context_and_unsupported_sentence_not_promoted(self):
        spec = build_visual_spec(fixture())
        self.assertEqual(len(spec["context_reference_primitives"]), 1)
        self.assertEqual(spec["provenance_ledger"]["context_only_sentence_ids"], ["S7"])
        self.assertFalse(spec["provenance_ledger"]["context_only_sentences_preserved"][0]["promoted_to_proposition"])

    def test_registry_preserves_source_ids(self):
        model, spec = fixture(), build_visual_spec(fixture())
        registry = spec["round_trip_registry"]
        self.assertEqual(registry["location_ids"], [x["location_id"] for x in model["locations"]])
        self.assertEqual(registry["edge_ids"], [x["edge_id"] for x in model["directed_edges_preserved"]])
        self.assertEqual(registry["measurement_ids"], [x["measurement_id"] for x in model["measurements"]])
        self.assertEqual(registry["qualifier_ids"], [x["node_id"] for x in model["qualifier_constraints"]])

    def test_specification_digest_recomputes(self):
        self.assertTrue(valid_digest(build_visual_spec(fixture()), "specification_sha256"))

    def test_complete_source_model_snapshot_is_preserved(self):
        model = fixture()
        spec = build_visual_spec(model)
        self.assertEqual(spec["source_model_snapshot"], model)
        self.assertEqual(spec["source_model_snapshot"]["model_sha256"], spec["input_spatial_model_sha256"])

    def test_cycle_uses_deterministic_fallback(self):
        model = fixture()
        model["directed_edges_preserved"].append({
            "edge_id": "edge-ca", "sentence_id": "S8", "proposition_node_id": "P8",
            "from_location_id": "loc-c", "to_location_id": "loc-a",
            "relation_predicate": "CYCLE", "evidence_span_ids": ["ev8"]
        })
        model["model_sha256"] = digest({k: v for k, v in model.items() if k != "model_sha256"})
        spec = build_visual_spec(model)
        self.assertIn("DETERMINISTIC_CYCLE_FALLBACK", spec["layout"]["component_layout_methods"])


if __name__ == "__main__":
    unittest.main()
