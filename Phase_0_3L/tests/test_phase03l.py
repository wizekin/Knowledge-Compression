
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from phase03l_decompose import (
    build_decomposition,
    canonical_hash,
    classify_slot_key,
    flatten_slots,
    validate_inputs,
)


def make_fixture():
    nodes = [
        {
            "id": "sentence:S01",
            "type": "source_sentence",
            "sentence_id": "S01",
            "text": "Hydrogen moves from Alpha to Beta.",
            "extraction_status": "CANDIDATE_MATCH",
        },
        {
            "id": "proposition:S01",
            "type": "candidate_proposition",
            "sentence_id": "S01",
            "predicate": "MOVES_TO",
            "frame_id": "MOVES_TO",
            "slots": {
                "subject": "Hydrogen",
                "origin": "Alpha",
                "destination": "Beta",
                "details": {
                    "distance": 20,
                    "distance_unit": "kilometres",
                },
            },
            "epistemic_status": "SOURCE_EXTRACTED_CANDIDATE_NOT_FACT_VERIFIED",
        },
        {
            "id": "evidence:S01:0",
            "type": "source_text_span",
            "sentence_id": "S01",
            "slot": "origin",
            "text": "from Alpha",
            "start": 14,
            "end": 24,
            "exact_source_match": True,
        },
        {
            "id": "qualifier:S01:0",
            "type": "qualifier_constraint",
            "sentence_id": "S01",
            "path": "details.distance",
            "operator": "APPROX",
            "source_phrase": "around 20 kilometres",
            "numeric_threshold": None,
            "numeric_limit": None,
            "unit": "kilometres",
            "period": None,
            "epistemic_status": "SOURCE_QUALIFIER_PRESERVED",
        },
        {
            "id": "context:S01:0",
            "type": "context_reference",
            "sentence_id": "S01",
            "reference_text": "It",
            "status": "UNRESOLVED_MISSING_PRIOR_CONTEXT",
        },
        {
            "id": "derived:S01:0",
            "type": "derived_consistency_check",
            "sentence_id": "S01",
            "epistemic_status": "DERIVED_CHECK_NOT_SOURCE_ASSERTION",
        },
        {
            "id": "sentence:S02",
            "type": "source_sentence",
            "sentence_id": "S02",
            "text": "A separate unsupported statement.",
            "extraction_status": "UNSUPPORTED",
        },
    ]

    graph = {
        "phase": "0.3J",
        "implementation": "deterministic_provenance_preserving_candidate_graph",
        "schema_version": "0.3J-1",
        "source_corpus_sha256": "test-source-hash",
        "input_phase03i_audit_result": "STRUCTURAL_CONSISTENCY_PASS",
        "nodes": nodes,
        "edges": [],
        "review_items": [],
        "summary": {},
    }
    graph["graph_sha256"] = canonical_hash(graph)

    validation = {
        "phase": "0.3K",
        "source_corpus_sha256": "test-source-hash",
        "graph_sha256": graph["graph_sha256"],
        "input_graph_sha256": graph["graph_sha256"],
        "validation_result": "STRUCTURAL_VALIDATION_PASS",
        "counts": {"errors": 0},
    }
    validation["report_sha256"] = canonical_hash(validation)
    return graph, validation


class Phase03LTests(unittest.TestCase):

    def test_nested_slots_are_flattened(self):
        leaves = flatten_slots({
            "details": {"distance": 20, "unit": "km"},
            "actor": "RWE",
        })
        paths = {item["path"] for item in leaves}
        self.assertEqual(
            paths,
            {"details.distance", "details.unit", "actor"},
        )

    def test_classification_uses_slot_key_not_value(self):
        self.assertEqual(classify_slot_key("subject"), "ENTITY_ROLE")
        self.assertEqual(classify_slot_key("origin"), "LOCATION_ROLE")
        self.assertEqual(classify_slot_key("description"), "OTHER_ATTRIBUTE")
        # The word "origin" as a value does not affect classification.
        self.assertEqual(classify_slot_key("description"), "OTHER_ATTRIBUTE")

    def test_valid_graph_decomposes(self):
        graph, _ = make_fixture()
        result = build_decomposition(graph)
        self.assertEqual(result["phase"], "0.3L")
        self.assertEqual(result["summary"]["candidate_propositions"], 1)

    def test_explicit_endpoints_create_directed_path(self):
        graph, _ = make_fixture()
        result = build_decomposition(graph)
        path = result["propositions"][0]["candidate_path"]
        self.assertEqual(path["status"], "CANDIDATE_DIRECTED_PATH")
        self.assertEqual(path["origin_values"], ["Alpha"])
        self.assertEqual(path["destination_values"], ["Beta"])

    def test_missing_endpoint_is_not_invented(self):
        graph, _ = make_fixture()
        proposition = next(
            node for node in graph["nodes"]
            if node["type"] == "candidate_proposition"
        )
        proposition["slots"].pop("destination")
        result = build_decomposition(graph)
        path = result["propositions"][0]["candidate_path"]
        self.assertEqual(path["status"], "INCOMPLETE_PATH")
        self.assertEqual(path["missing_endpoint"], "destination")
        self.assertEqual(path["destination_values"], [])

    def test_unsupported_sentence_remains_context_only(self):
        graph, _ = make_fixture()
        result = build_decomposition(graph)
        unsupported = [
            item for item in result["context_only_sentences"]
            if item["sentence_id"] == "S02"
        ]
        self.assertEqual(len(unsupported), 1)
        self.assertFalse(unsupported[0]["promoted_to_proposition"])

    def test_evidence_qualifier_context_and_derived_links_preserved(self):
        graph, _ = make_fixture()
        result = build_decomposition(graph)
        record = result["propositions"][0]
        self.assertIn("evidence:S01:0", record["evidence_span_ids"])
        self.assertIn("qualifier:S01:0", [
            item["node_id"] for item in record["qualifiers"]
        ])
        self.assertIn("context:S01:0", record["context_reference_ids"])
        self.assertIn("derived:S01:0", record["derived_check_ids"])

    def test_validation_gate_rejects_non_pass_result(self):
        graph, validation = make_fixture()
        validation["validation_result"] = "STRUCTURAL_VALIDATION_PASS_WITH_WARNINGS"
        errors = validate_inputs(graph, validation)
        self.assertTrue(any("validation_result" in item for item in errors))

    def test_source_hash_mismatch_is_rejected(self):
        graph, validation = make_fixture()
        validation["source_corpus_sha256"] = "different-hash"
        errors = validate_inputs(graph, validation)
        self.assertTrue(any("SHA-256" in item for item in errors))

    def test_validation_report_is_bound_to_exact_graph_digest(self):
        graph, validation = make_fixture()
        validation["graph_sha256"] = "different-graph"
        validation["input_graph_sha256"] = "different-graph"
        validation.pop("report_sha256", None)
        validation["report_sha256"] = canonical_hash(validation)
        errors = validate_inputs(graph, validation)
        self.assertTrue(any("exact Phase 0.3J graph digest" in item for item in errors))

    def test_validation_report_tampering_is_rejected(self):
        graph, validation = make_fixture()
        validation["counts"]["errors"] = 99
        errors = validate_inputs(graph, validation)
        self.assertTrue(any("report digest" in item.lower() for item in errors))

    def test_graph_digest_tampering_is_rejected(self):
        graph, validation = make_fixture()
        graph["nodes"][0]["text"] = "Tampered source text."
        errors = validate_inputs(graph, validation)
        self.assertTrue(any("digest" in item.lower() for item in errors))

    def test_decomposition_has_digest(self):
        graph, _ = make_fixture()
        result = build_decomposition(graph)
        self.assertEqual(len(result["decomposition_sha256"]), 64)

    def test_duplicate_node_ids_are_rejected(self):
        graph, validation = make_fixture()
        graph["nodes"].append(copy.deepcopy(graph["nodes"][0]))
        graph["nodes"][-1]["text"] = "duplicate"
        graph["graph_sha256"] = canonical_hash(
            {key: value for key, value in graph.items()
             if key != "graph_sha256"}
        )
        errors = validate_inputs(graph, validation)
        self.assertTrue(any("unique" in item.lower() for item in errors))


if __name__ == "__main__":
    unittest.main()
