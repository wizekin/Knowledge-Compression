
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(
    0,
    str(Path(__file__).resolve().parents[1]),
)

from phase03k_validate import GraphValidator, canonical_hash


def make_graph():

    graph = {
        "phase": "0.3J",
        "implementation": "test_fixture",
        "schema_version": "0.3J-1",
        "source_corpus_sha256": "test-source-hash",

        "nodes": [
            {
                "id": "sentence:D01",
                "type": "source_sentence",
                "sentence_id": "D01",
                "text": "Hydrogen reached Marl.",
                "extraction_status": "CANDIDATE_MATCH",
            },
            {
                "id": "proposition:D01",
                "type": "candidate_proposition",
                "sentence_id": "D01",
                "predicate": "REACHED",
                "epistemic_status": (
                    "SOURCE_EXTRACTED_CANDIDATE_NOT_FACT_VERIFIED"
                ),
            },
            {
                "id": "evidence:D01:0",
                "type": "source_text_span",
                "sentence_id": "D01",
                "text": "reached Marl",
                "start": 9,
                "end": 21,
                "exact_source_match": True,
            },
            {
                "id": "qualifier:D01:0",
                "type": "qualifier_constraint",
                "sentence_id": "D01",
                "operator": "APPROX",
            },
        ],

        "edges": [
            {
                "from": "proposition:D01",
                "to": "sentence:D01",
                "type": "EXTRACTED_FROM_SENTENCE",
            },
            {
                "from": "proposition:D01",
                "to": "evidence:D01:0",
                "type": "TEXT_ANCHOR_FOR_SLOT",
            },
            {
                "from": "sentence:D01",
                "to": "evidence:D01:0",
                "type": "CONTAINS_EXACT_SPAN",
            },
            {
                "from": "qualifier:D01:0",
                "to": "proposition:D01",
                "type": "QUALIFIES_PROPOSITION",
            },
        ],

        "review_items": [],

        "summary": {
            "source_sentences": 1,
            "candidate_propositions": 1,
            "unsupported_sentences": 0,
            "exact_evidence_spans": 1,
            "qualifier_constraints": 1,
            "context_references": 0,
            "derived_checks": 0,
            "total_nodes": 4,
            "total_edges": 4,
            "total_review_items": 0,
        },
    }

    graph["graph_sha256"] = canonical_hash(graph)

    return graph


def refresh_digest(graph):
    graph.pop("graph_sha256", None)
    graph["graph_sha256"] = canonical_hash(graph)


class TestPhase03K(unittest.TestCase):

    def codes(self, graph):
        return {
            item["code"]
            for item in GraphValidator(graph).run()["errors"]
        }

    def test_valid_graph_passes(self):
        result = GraphValidator(make_graph()).run()
        self.assertEqual(
            result["validation_result"],
            "STRUCTURAL_VALIDATION_PASS",
        )

    def test_report_binds_exact_graph_digest_and_is_self_checksummed(self):
        graph = make_graph()
        report = GraphValidator(graph).run()
        self.assertEqual(report["graph_sha256"], graph["graph_sha256"])
        self.assertEqual(report["input_graph_sha256"], graph["graph_sha256"])
        body = dict(report)
        saved = body.pop("report_sha256")
        self.assertEqual(saved, canonical_hash(body))

    def test_duplicate_node_id_detected(self):
        graph = make_graph()
        graph["nodes"].append(copy.deepcopy(graph["nodes"][0]))
        graph["summary"]["total_nodes"] += 1
        refresh_digest(graph)

        self.assertIn("DUPLICATE_NODE_ID", self.codes(graph))

    def test_missing_edge_endpoint_detected(self):
        graph = make_graph()
        graph["edges"][0]["to"] = "missing-node"
        refresh_digest(graph)

        self.assertIn("MISSING_EDGE_ENDPOINT", self.codes(graph))

    def test_invalid_edge_endpoint_types_detected(self):
        graph = make_graph()
        graph["edges"][0]["from"] = "sentence:D01"
        refresh_digest(graph)

        self.assertIn(
            "INVALID_EDGE_ENDPOINT_TYPES",
            self.codes(graph),
        )

    def test_wrong_evidence_offsets_detected(self):
        graph = make_graph()
        graph["nodes"][2]["start"] = 0
        refresh_digest(graph)

        self.assertIn(
            "EVIDENCE_TEXT_MISMATCH",
            self.codes(graph),
        )

    def test_unsupported_sentence_cannot_be_promoted(self):
        graph = make_graph()
        graph["nodes"][0]["extraction_status"] = "UNSUPPORTED"
        graph["summary"]["candidate_propositions"] = 0
        graph["summary"]["unsupported_sentences"] = 1
        refresh_digest(graph)

        codes = self.codes(graph)

        self.assertIn(
            "PROPOSITION_FROM_NONCANDIDATE",
            codes,
        )

    def test_unknown_qualifier_detected(self):
        graph = make_graph()
        graph["nodes"][3]["operator"] = "UNKNOWN_OPERATOR"
        refresh_digest(graph)

        self.assertIn(
            "UNKNOWN_QUALIFIER_OPERATOR",
            self.codes(graph),
        )

    def test_missing_proposition_source_link_detected(self):
        graph = make_graph()
        graph["edges"] = [
            edge for edge in graph["edges"]
            if edge["type"] != "EXTRACTED_FROM_SENTENCE"
        ]
        graph["summary"]["total_edges"] -= 1
        refresh_digest(graph)

        self.assertIn(
            "PROPOSITION_SOURCE_LINK_COUNT",
            self.codes(graph),
        )

    def test_summary_mismatch_detected(self):
        graph = make_graph()
        graph["summary"]["total_nodes"] = 999
        refresh_digest(graph)

        self.assertIn(
            "SUMMARY_COUNT_MISMATCH",
            self.codes(graph),
        )

    def test_digest_tampering_detected(self):
        graph = make_graph()
        graph["nodes"][0]["text"] = "Changed source text."

        self.assertIn(
            "GRAPH_DIGEST_MISMATCH",
            self.codes(graph),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
