import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import phase03i_audit as audit


class Phase03ITests(unittest.TestCase):
    def test_exact_span_accepts_valid_offsets(self):
        self.assertTrue(audit.exact_span("The hydrogen arrived in Marl.", {"text": "arrived in Marl", "start": 13, "end": 28}))

    def test_exact_span_rejects_wrong_offsets(self):
        self.assertFalse(audit.exact_span("The hydrogen arrived in Marl.", {"text": "arrived in Marl", "start": 12, "end": 27}))

    def test_exact_span_rejects_missing_offsets(self):
        self.assertFalse(audit.exact_span("abc", {"text": "abc"}))

    def test_approximate_operator_detection(self):
        self.assertEqual(audit.expected_operator("around 120 kilometres"), "APPROX")

    def test_strict_lower_bound_detection(self):
        self.assertEqual(audit.expected_operator("more than 50 kilometers"), "GT")

    def test_upper_bound_detection(self):
        self.assertEqual(audit.expected_operator("up to 50,000 tons per year"), "LTE")

    def test_starting_from_detection(self):
        self.assertEqual(audit.expected_operator("From 2027"), "STARTING_FROM")

    def test_nested_qualifier_fields_are_discovered(self):
        values = {"time": {"source_phrase": "mid-2027", "operator": "MID_YEAR"}}
        found = list(audit.walk_qualifiers(values))
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0][1]["operator"], "MID_YEAR")

    def test_qualifier_mismatch_is_error(self):
        checks = []
        row = {"id": "D99", "source_sentence": "The route is more than 50 km."}
        audit.audit_qualifier(row, "distance", {"source_phrase": "more than 50", "operator": "LTE"},
                              [{"text": "more than 50", "start": 14, "end": 26}], checks)
        self.assertEqual(checks[0]["severity"], "ERROR")
        self.assertEqual(checks[0]["code"], "QUALIFIER_OPERATOR_MISMATCH")

    def test_qualifier_phrase_must_be_anchored(self):
        checks = []
        row = {"id": "D99", "source_sentence": "The route is 50 km."}
        audit.audit_qualifier(row, "distance", {"source_phrase": "more than 50", "operator": "GT"}, [], checks)
        self.assertEqual(checks[0]["code"], "QUALIFIER_SOURCE_ANCHOR")
        self.assertEqual(checks[0]["severity"], "ERROR")

    def test_route_sum_and_lower_bound_are_compatible(self):
        checks = []
        row = {"id": "D21", "refinements": [{"type": "ROUTE_COMPONENT_RELATION", "fields": {
            "converted_component_km": 41, "newly_constructed_component_km": 13,
            "component_sum_km": 54, "reported_total_operator": "GT", "reported_total_threshold_km": 50
        }}]}
        audit.audit_route_arithmetic(row, checks)
        self.assertEqual(checks[0]["code"], "ROUTE_LOWER_BOUND_COMPATIBILITY")
        self.assertEqual(checks[0]["status"], "PASS")

    def test_route_sum_mismatch_is_error(self):
        checks = []
        row = {"id": "D21", "refinements": [{"type": "ROUTE_COMPONENT_RELATION", "fields": {
            "converted_component_km": 41, "newly_constructed_component_km": 13,
            "component_sum_km": 53, "reported_total_operator": "GT", "reported_total_threshold_km": 50
        }}]}
        audit.audit_route_arithmetic(row, checks)
        self.assertEqual(checks[0]["code"], "ROUTE_COMPONENT_SUM")
        self.assertEqual(checks[0]["severity"], "ERROR")

    def test_unsupported_status_is_not_promoted(self):
        sentence = {"id": "D02", "text": "The pipelines are among the first sections."}
        prediction = {"id": "D02", "sentence": sentence["text"], "status": "UNSUPPORTED", "frame_id": None}
        hrow = {"id": "D02", "source_sentence": sentence["text"], "phase03e_status": "UNSUPPORTED",
                "original_prediction_preserved": prediction, "refinements": [], "context_references": [], "review_flags": [],
                "trace_check": {"checked_spans": 0, "exact_spans": 0, "missing_spans": 0}}
        import hashlib
        source_bytes = b'{"id":"D02"}'
        report = {"phase": "0.3H", "input_sha256": hashlib.sha256(source_bytes).hexdigest(),
                  "new_evidence_spans": 0, "new_evidence_spans_exact": 0,
                  "new_evidence_spans_not_found": 0, "refined_sentence_count": 0,
                  "context_reference_status_counts": {}, "records": [hrow]}
        result = audit.run_audit(report, [sentence], [prediction], [{"id": "D02", "source": "S", "locator": "L"}], source_bytes)
        match = [x for x in result["checks"] if x["code"] == "UNSUPPORTED_NOT_PROMOTED"]
        self.assertEqual(len(match), 1)
        self.assertEqual(match[0]["status"], "PASS")

    def test_context_candidate_requires_same_source_locator(self):
        checks = []
        sources = {"D07": {"id": "D07", "text": "first commercial cavern storage facility"}}
        manifest = {
            "D08": {"source": "S", "locator": "paragraph 1"},
            "D07": {"source": "S", "locator": "paragraph 1"},
        }
        row = {"id": "D08", "source_sentence": "The facility starts in mid-2027.", "context_references": [{
            "reference": "The facility", "status": "RESOLVED_CONTEXTUAL_CANDIDATE",
            "candidate_antecedent": "first commercial cavern storage facility",
            "antecedent_sentence_id": "D07",
            "antecedent_evidence": {"text": "first commercial cavern storage facility", "start": 0, "end": 40}
        }]}
        audit.audit_context(row, sources, manifest, {"D07": 0, "D08": 1}, checks)
        codes = {x["code"] for x in checks}
        self.assertIn("CONTEXT_ANTECEDENT_SPAN", codes)
        self.assertIn("CONTEXT_SOURCE_LOCATOR", codes)
        self.assertNotIn("CONTEXT_EVENT_UNCERTAINTY", codes)


if __name__ == "__main__":
    unittest.main(verbosity=2)
