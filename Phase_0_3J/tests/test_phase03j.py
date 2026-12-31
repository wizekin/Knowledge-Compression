from __future__ import annotations
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import phase03j_graph as graph


class Phase03JGateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        h_root = ROOT / "Phase_0_3H"
        i_root = ROOT / "Phase_0_3I"
        sys.path.insert(0, str(h_root))
        sys.path.insert(0, str(i_root))
        import phase03h_refine
        import phase03i_audit
        source_dir = i_root / "inputs" / "Phase_0_3G" / "Phase_0_3E"
        cls.h = phase03h_refine.run(h_root / "inputs" / "Phase_0_3G" / "Phase_0_3E")
        source_path = source_dir / "development" / "development_sentences.json"
        cls.audit = phase03i_audit.run_audit(
            cls.h,
            json.loads(source_path.read_text(encoding="utf-8")),
            json.loads((source_dir / "output" / "predictions.json").read_text(encoding="utf-8")),
            json.loads((source_dir / "docs" / "source_manifest_for_development.json").read_text(encoding="utf-8")),
            source_path.read_bytes(),
        )

    def reseal(self, audit):
        body = dict(audit)
        body.pop("audit_content_sha256", None)
        audit["audit_content_sha256"] = graph.canonical_hash(body)

    def test_current_audit_and_refinements_pass_gate(self):
        graph.validate_inputs(copy.deepcopy(self.h), copy.deepcopy(self.audit))

    def test_audit_status_cannot_override_failed_check_rows(self):
        audit = copy.deepcopy(self.audit)
        audit["checks"][0]["severity"] = "ERROR"
        audit["checks"][0]["status"] = "FAIL"
        self.reseal(audit)
        with self.assertRaises(graph.InputError):
            graph.validate_inputs(copy.deepcopy(self.h), audit)

    def test_audit_summary_counts_are_recomputed(self):
        audit = copy.deepcopy(self.audit)
        audit["error_count"] = 0
        audit["severity_counts"]["ERROR"] = 1
        self.reseal(audit)
        with self.assertRaises(graph.InputError):
            graph.validate_inputs(copy.deepcopy(self.h), audit)

    def test_missing_check_array_fails_closed(self):
        audit = copy.deepcopy(self.audit)
        audit.pop("checks")
        self.reseal(audit)
        with self.assertRaises(graph.InputError):
            graph.validate_inputs(copy.deepcopy(self.h), audit)


if __name__ == "__main__":
    unittest.main()
