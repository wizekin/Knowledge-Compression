from __future__ import annotations
import sys
import unittest
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from phase03x_decision import assess_phase0, evaluate_fixed_queries


def evidence():
    schema = {
        "status": "PASS", "canonical_repeatability": True,
        "migration_vectors": [
            {"validation": {"valid": True}}, {"validation": {"valid": True}}
        ],
    }
    provenance = {
        "status": "PASS",
        "results": [
            {"verification": {"status": "PASS", "snapshots_verified": 3, "locators_verified": 13,
                              "evidence_spans_verified": 11, "full_publisher_document_hashes": 0}},
            {"verification": {"status": "PASS", "snapshots_verified": 4, "locators_verified": 16,
                              "evidence_spans_verified": 25, "full_publisher_document_hashes": 0}},
        ],
    }
    patterns = {
        "training": {"claims": 27, "patterns": 3},
        "held_out": {"claims": 13, "pattern_encoded": 0, "coverage_percent": 0.0, "exact_reconstruction": True},
        "cost": {"total_bytes": 15015, "baselines": {
            "raw_bytes": 11076, "xz_bytes": 1388, "zstandard_bytes": 1336, "repair_bytes": 5034
        }},
        "integrity": {"exact_hash_match": True},
    }
    decoder = {
        "status": "PASS",
        "canonical_capsules": {"canonical_roundtrip_equal": True},
        "pattern_stream": {"exact_object_reconstruction": True, "decoded_sha256": "a", "expected_sha256": "a"},
        "geometry": {"exact_specification_reconstruction": True,
                     "semantic_pixel_to_vector_reconstruction": "NOT_IMPLEMENTED"},
        "pbm_p4": {"status": "PASS", "width": 2608, "height": 3214},
    }
    return schema, provenance, patterns, decoder


class Phase03XDecisionTests(unittest.TestCase):
    def test_legacy_fixed_queries_pass_on_both_capsules(self):
        root = HERE.parent
        for relative in ("Phase_0/capsule.json", "Phase_0_2/capsule_phase02.json"):
            capsule = __import__("json").loads((root / relative).read_text(encoding="utf-8"))
            result = evaluate_fixed_queries(capsule)
            self.assertEqual(result["passed"], 10, relative)
            self.assertEqual(result["total"], 10, relative)

    def test_structural_gates_allow_limited_phase_one(self):
        result = assess_phase0(*evidence())
        self.assertEqual(result["status"], "PASS")
        self.assertEqual(result["decisions"]["main_phase_1_knowledge_architecture"], "PROCEED_WITH_LIMITS")

    def test_source_fidelity_is_not_inferred_from_schema_pass(self):
        result = assess_phase0(*evidence())
        self.assertEqual(result["scorecards"]["knowledge_field_fidelity"]["status"], "NOT_ESTABLISHED")

    def test_zero_heldout_reuse_is_negative_not_pass(self):
        result = assess_phase0(*evidence())
        self.assertEqual(result["scorecards"]["automatic_pattern_reuse"]["status"], "NEGATIVE_ON_TESTED_CORPUS")

    def test_exact_decode_does_not_imply_reuse(self):
        result = assess_phase0(*evidence())
        self.assertTrue(result["scorecards"]["automatic_pattern_reuse"]["exact_reconstruction"])
        self.assertEqual(result["scorecards"]["automatic_pattern_reuse"]["held_out_pattern_matches"], 0)

    def test_all_measured_storage_baselines_beat_codec(self):
        result = assess_phase0(*evidence())
        self.assertEqual(result["scorecards"]["storage_efficiency"]["status"], "NEGATIVE_ON_TESTED_CORPUS")
        self.assertFalse(any(result["scorecards"]["storage_efficiency"]["codec_smaller_than_baseline"].values()))

    def test_visual_usefulness_remains_unmeasured(self):
        result = assess_phase0(*evidence())
        self.assertEqual(result["scorecards"]["visual_usefulness"]["status"], "UNMEASURED")

    def test_provenance_totals_are_summed(self):
        result = assess_phase0(*evidence())
        totals = result["structural_gates"]["provenance_totals"]
        self.assertEqual(totals, {
            "snapshots_verified": 7, "locators_verified": 29,
            "evidence_spans_verified": 36, "full_publisher_document_hashes": 0,
        })

    def test_missing_schema_gate_holds_architecture(self):
        schema, provenance, patterns, decoder = evidence()
        schema["status"] = "FAIL"
        result = assess_phase0(schema, provenance, patterns, decoder)
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(result["decisions"]["main_phase_1_knowledge_architecture"], "HOLD")

    def test_bad_provenance_gate_holds_architecture(self):
        schema, provenance, patterns, decoder = evidence()
        provenance["results"][0]["verification"]["status"] = "FAIL"
        result = assess_phase0(schema, provenance, patterns, decoder)
        self.assertEqual(result["status"], "FAIL")

    def test_bad_independent_decoder_holds_architecture(self):
        schema, provenance, patterns, decoder = evidence()
        decoder["pbm_p4"]["status"] = "FAIL"
        result = assess_phase0(schema, provenance, patterns, decoder)
        self.assertEqual(result["status"], "FAIL")

    def test_visual_carrier_decision_does_not_follow_structural_pass(self):
        result = assess_phase0(*evidence())
        self.assertTrue(result["decisions"]["new_visual_language_or_natural_image_work"].startswith("HOLD"))
        self.assertIn("synthetic raster", result["visual_carrier_connection"])


if __name__ == "__main__":
    unittest.main()
