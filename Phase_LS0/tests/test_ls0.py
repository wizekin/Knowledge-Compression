import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from audit import run_audit


class LS0BaselineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = run_audit()

    def test_all_diagnostic_probes_are_run(self):
        self.assertEqual(self.report["summary"]["probe_count"], 12)
        self.assertEqual(len(self.report["probe_results"]), 12)

    def test_exact_configured_controls_match(self):
        matches = [r for r in self.report["probe_results"] if r["outcome"] == "matched_declared_rule"]
        self.assertEqual({r["id"] for r in matches}, {"P01", "P02"})

    def test_variations_remain_explicit_residuals(self):
        residuals = [r for r in self.report["probe_results"] if r["outcome"] == "preserved_as_residual"]
        self.assertEqual(len(residuals), 10)
        self.assertTrue(all(r["residual_count"] == 1 for r in residuals))

    def test_probe_ids_are_unique_and_ordered(self):
        ids = [r["id"] for r in self.report["probe_results"]]
        self.assertEqual(ids, [f"P{i:02d}" for i in range(1, 13)])

    def test_report_deterministic(self):
        self.assertEqual(run_audit(), self.report)

    def test_report_does_not_claim_semantic_accuracy(self):
        self.assertIn("do not establish semantic equivalence", self.report["summary"]["interpretation"])
        self.assertIn("no lexical or semantic subsystem is implemented by LS-0", self.report["limitations"])

    def test_word_sense_probe_is_not_misreported_as_resolved(self):
        row = next(r for r in self.report["probe_results"] if r["id"] == "P12")
        self.assertEqual(row["outcome"], "preserved_as_residual")
        self.assertEqual(row["matched_claim_count"], 0)

    def test_negation_and_modality_are_not_inferred(self):
        for probe_id in ("P07", "P08"):
            row = next(r for r in self.report["probe_results"] if r["id"] == probe_id)
            self.assertEqual(row["matched_claim_count"], 0)

    def test_inventory_distinguishes_representation_from_interpretation(self):
        inventory = {r["capability"]: r["status"] for r in self.report["capability_inventory"]}
        self.assertEqual(inventory["canonical semantic record representation"], "representation_only")
        self.assertEqual(inventory["paraphrase and semantic-equivalence recognition"], "not_implemented_in_audited_text_path")

    def test_report_records_input_hashes(self):
        self.assertEqual(len(self.report["inputs"]["probe_fixture_sha256"]), 64)
        self.assertEqual(len(self.report["inputs"]["phase3_acquisition_source_sha256"]), 64)


if __name__ == "__main__":
    unittest.main()
